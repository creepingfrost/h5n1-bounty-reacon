import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any, Protocol

from pydantic import ValidationError

from rabbithollow.tooling.contracts import ScopeGrant, ToolRequest, ToolResult
from rabbithollow.tooling.gateway import ToolGateway
from .schemas import AgentPlan, AgentRunStatus, AgentStep, ModelTurn


class ModelAdapter(Protocol):
    """Adapter returns validated structured data; it receives no tool handles."""
    async def propose(self, *, objective: str, context: list[dict[str, Any]]) -> ModelTurn: ...


@dataclass
class AgentRun:
    run_id: str
    session_id: str
    objective: str
    status: AgentRunStatus = AgentRunStatus.CREATED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    events: list[dict[str, Any]] = field(default_factory=list)
    results: list[ToolResult] = field(default_factory=list)
    stop_requested: bool = False
    active_task: asyncio.Task | None = field(default=None, repr=False)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)


class AgentRuntime:
    """Bounded plan/execute loop. The model proposes; deterministic code disposes."""
    def __init__(self, model: ModelAdapter, gateway: ToolGateway, grants: dict[str, ScopeGrant],
                 *, max_steps: int = 12, max_runs: int = 100, model_timeout_seconds: float = 120):
        if not 1 <= max_steps <= 12:
            raise ValueError("max_steps musí být v rozsahu 1 až 12.")
        if not 1 <= model_timeout_seconds <= 600:
            raise ValueError("model_timeout_seconds musí být v rozsahu 1 až 600.")
        self.model, self.gateway, self.grants = model, gateway, grants
        self.max_steps, self.max_runs = max_steps, max_runs
        self.model_timeout_seconds = model_timeout_seconds
        self._runs: dict[str, AgentRun] = {}
        self._lock = asyncio.Lock()

    async def _event(self, run: AgentRun, kind: str, **data: Any) -> None:
        record = {"run_id": run.run_id, "sequence": len(run.events) + 1,
                  "event_type": kind, "timestamp": datetime.now(timezone.utc).isoformat(),
                  "data": data}
        # Persist before exposing the event. Audit failure aborts the run.
        self.gateway.audit.append({"phase": "agent.event", **record})
        run.events.append(record)
        run.updated_at = datetime.now(timezone.utc)

    async def start(self, *, session_id: str, objective: str) -> AgentRun:
        objective = objective.strip()
        if not objective or len(objective) > 2000:
            raise ValueError("Cíl musí mít 1 až 2000 znaků.")
        if session_id not in self.grants:
            raise PermissionError("Session nemá scope autorizaci.")
        async with self._lock:
            if len(self._runs) >= self.max_runs:
                raise RuntimeError("Kapacita agent runtime je vyčerpaná.")
            run = AgentRun(run_id=str(uuid.uuid4()), session_id=session_id, objective=objective)
            self._runs[run.run_id] = run
        await self._event(run, "run.created", objective=objective)
        return run

    def get(self, run_id: str) -> AgentRun:
        try:
            return self._runs[run_id]
        except KeyError as exc:
            raise KeyError("Agent run nebyl nalezen.") from exc

    async def stop(self, run_id: str) -> AgentRun:
        run = self.get(run_id)
        async with run._lock:
            run.stop_requested = True
            if run.status in (AgentRunStatus.CREATED, AgentRunStatus.RUNNING):
                run.status = AgentRunStatus.STOPPED
            active = run.active_task
            if active is not None and not active.done() and active is not asyncio.current_task():
                active.cancel()
            await self._event(run, "run.stop_requested")
        return run

    async def execute(self, run_id: str) -> AgentRun:
        run = self.get(run_id)
        async with run._lock:
            if run.status is not AgentRunStatus.CREATED:
                raise RuntimeError("Run lze spustit pouze jednou.")
            run.status = AgentRunStatus.RUNNING
            await self._event(run, "run.started")
        try:
            run.active_task = asyncio.create_task(
                self.model.propose(objective=run.objective, context=[])
            )
            try:
                turn = await asyncio.wait_for(run.active_task, timeout=self.model_timeout_seconds)
            finally:
                run.active_task = None
            if not isinstance(turn, ModelTurn):
                turn = ModelTurn.model_validate(turn)
            plan = turn.plan
            if len(plan.steps) > self.max_steps:
                raise ValueError("Model navrhl více kroků, než dovoluje limit runtime.")
            await self._event(run, "plan.accepted", summary=turn.summary,
                              step_count=len(plan.steps), objective=plan.objective)
            for index, step in enumerate(plan.steps, start=1):
                if run.stop_requested:
                    run.status = AgentRunStatus.STOPPED
                    await self._event(run, "run.stopped", completed_steps=len(run.results))
                    return run
                # A fresh request is built from a strict schema. No model-supplied
                # shell, executable, environment, cwd, or arbitrary command exists.
                request = ToolRequest(session_id=run.session_id, tool_id=step.tool_id,
                                      target=step.target, operation=step.operation,
                                      parameters=step.parameters)
                await self._event(run, "tool.requested", step=index, tool_id=step.tool_id,
                                  operation=step.operation, target=step.target,
                                  rationale=step.rationale)
                run.active_task = asyncio.create_task(self.gateway.execute(request))
                try:
                    result = await run.active_task
                finally:
                    run.active_task = None
                run.results.append(result)
                await self._event(run, "tool.result", step=index, request_id=result.request_id,
                                  status=result.status, exit_code=result.exit_code,
                                  audit_event_id=result.audit_event_id)
                if result.status != "completed":
                    run.status = AgentRunStatus.FAILED
                    await self._event(run, "run.failed", reason="tool_execution_failed",
                                      failed_step=index)
                    return run
            run.status = AgentRunStatus.COMPLETED
            await self._event(run, "run.completed", completed_steps=len(run.results))
            return run
        except asyncio.CancelledError:
            run.status = AgentRunStatus.STOPPED
            await self._event(run, "run.cancelled")
            if run.stop_requested:
                return run
            raise
        except (ValidationError, ValueError, PermissionError, RuntimeError) as exc:
            run.status = AgentRunStatus.FAILED
            await self._event(run, "run.failed", reason=type(exc).__name__, detail=str(exc)[:500])
            return run
        except Exception as exc:
            run.status = AgentRunStatus.FAILED
            await self._event(run, "run.failed", reason="internal_error",
                              detail=type(exc).__name__)
            return run
