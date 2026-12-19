import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from rabbithollow.agent_runtime.runtime import AgentRuntime
from rabbithollow.agent_runtime.schemas import AgentPlan, AgentStep, ModelTurn, AgentRunStatus
from rabbithollow.tooling.contracts import ScopeGrant, ToolResult


class Audit:
    def __init__(self):
        self.events = []
    def append(self, event):
        self.events.append(event)
        return str(len(self.events))


class Gateway:
    def __init__(self, status="completed"):
        self.audit = Audit()
        self.status = status
        self.requests = []
    async def execute(self, request):
        self.requests.append(request)
        return ToolResult(request_id="r1", status=self.status, exit_code=0 if self.status == "completed" else 1)


class Model:
    def __init__(self, turn):
        self.turn = turn
        self.calls = 0
    async def propose(self, *, objective, context):
        self.calls += 1
        return self.turn


def grant():
    return ScopeGrant(program_id="demo", snapshot_sha256="a" * 64, exact_domains=["example.com"],
                      allowed_tools=["httpx-probe"], expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
                      authorization_id="auth-demo")


def turn(steps=None):
    return ModelTurn(plan=AgentPlan(objective="metadata check", steps=steps or [
        AgentStep(tool_id="httpx-probe", operation="metadata-probe", target="example.com",
                  parameters={"title": True}, rationale="Read page title")
    ]), summary="safe metadata plan")


@pytest.mark.asyncio
async def test_runtime_executes_only_gateway_requests_and_audits():
    gateway, model = Gateway(), Model(turn())
    runtime = AgentRuntime(model, gateway, {"s1": grant()})
    run = await runtime.start(session_id="s1", objective="Check example.com metadata")
    result = await runtime.execute(run.run_id)
    assert result.status is AgentRunStatus.COMPLETED
    assert len(gateway.requests) == 1
    assert gateway.requests[0].target == "example.com"
    assert [event["phase"] for event in gateway.audit.events].count("agent.event") >= 4


@pytest.mark.asyncio
async def test_runtime_fails_closed_when_tool_fails():
    gateway = Gateway(status="denied")
    runtime = AgentRuntime(Model(turn()), gateway, {"s1": grant()})
    run = await runtime.start(session_id="s1", objective="Check target")
    result = await runtime.execute(run.run_id)
    assert result.status is AgentRunStatus.FAILED
    assert len(result.results) == 1


@pytest.mark.asyncio
async def test_runtime_rejects_unknown_session_before_model_call():
    model = Model(turn())
    runtime = AgentRuntime(model, Gateway(), {"s1": grant()})
    with pytest.raises(PermissionError):
        await runtime.start(session_id="missing", objective="Check target")
    assert model.calls == 0


@pytest.mark.asyncio
async def test_runtime_enforces_plan_step_limit():
    steps = [AgentStep(tool_id="httpx-probe", operation="metadata-probe", target="example.com")
             for _ in range(2)]
    runtime = AgentRuntime(Model(turn(steps)), Gateway(), {"s1": grant()}, max_steps=1)
    run = await runtime.start(session_id="s1", objective="Check target")
    result = await runtime.execute(run.run_id)
    assert result.status is AgentRunStatus.FAILED
    assert not result.results


@pytest.mark.asyncio
async def test_run_can_only_be_executed_once():
    runtime = AgentRuntime(Model(turn()), Gateway(), {"s1": grant()})
    run = await runtime.start(session_id="s1", objective="Check target")
    await runtime.execute(run.run_id)
    with pytest.raises(RuntimeError):
        await runtime.execute(run.run_id)


@pytest.mark.asyncio
async def test_audit_failure_prevents_model_execution():
    class BrokenAudit:
        def append(self, event):
            raise OSError("audit unavailable")
    gateway = Gateway()
    gateway.audit = BrokenAudit()
    model = Model(turn())
    runtime = AgentRuntime(model, gateway, {"s1": grant()})
    with pytest.raises(OSError):
        await runtime.start(session_id="s1", objective="Check target")
    assert model.calls == 0


@pytest.mark.asyncio
async def test_stop_cancels_active_tool_execution():
    class SlowGateway(Gateway):
        async def execute(self, request):
            self.requests.append(request)
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

    gateway = SlowGateway()
    runtime = AgentRuntime(Model(turn()), gateway, {"s1": grant()})
    run = await runtime.start(session_id="s1", objective="Check target")
    task = asyncio.create_task(runtime.execute(run.run_id))
    for _ in range(20):
        if run.active_task is not None:
            break
        await asyncio.sleep(0)
    await runtime.stop(run.run_id)
    result = await task
    assert result.status is AgentRunStatus.STOPPED
    assert run.active_task is None


@pytest.mark.asyncio
async def test_model_timeout_fails_run():
    class HangingModel:
        async def propose(self, *, objective, context):
            await asyncio.Event().wait()

    runtime = AgentRuntime(HangingModel(), Gateway(), {"s1": grant()}, model_timeout_seconds=0.01)
    run = await runtime.start(session_id="s1", objective="Check target")
    result = await runtime.execute(run.run_id)
    assert result.status is AgentRunStatus.FAILED
    assert any(event["event_type"] == "run.failed" for event in result.events)


@pytest.mark.asyncio
async def test_stop_cancels_model_inference():
    class HangingModel:
        async def propose(self, *, objective, context):
            await asyncio.Event().wait()

    runtime = AgentRuntime(HangingModel(), Gateway(), {"s1": grant()}, model_timeout_seconds=10)
    run = await runtime.start(session_id="s1", objective="Check target")
    task = asyncio.create_task(runtime.execute(run.run_id))
    for _ in range(20):
        if run.active_task is not None:
            break
        await asyncio.sleep(0)
    await runtime.stop(run.run_id)
    result = await task
    assert result.status is AgentRunStatus.STOPPED
    assert run.active_task is None
