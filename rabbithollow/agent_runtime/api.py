import asyncio
import json
from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from .runtime import AgentRuntime


class StartRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: str = Field(min_length=1, max_length=128)
    objective: str = Field(min_length=1, max_length=2000)


def create_router(runtime: AgentRuntime) -> APIRouter:
    router = APIRouter(prefix="/api/agent", tags=["agent-runtime"])

    @router.post("/runs")
    async def start_run(request: StartRunRequest, background_tasks: BackgroundTasks):
        try:
            run = await runtime.start(session_id=request.session_id, objective=request.objective)
            background_tasks.add_task(runtime.execute, run.run_id)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except (ValueError, RuntimeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _serialize(run)

    @router.get("/runs/{run_id}")
    def get_run(run_id: str):
        try:
            return _serialize(runtime.get(run_id))
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @router.get("/runs/{run_id}/events")
    async def stream_events(run_id: str):
        try:
            run = runtime.get(run_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        async def event_stream():
            cursor = 0
            while True:
                while cursor < len(run.events):
                    event = run.events[cursor]
                    cursor += 1
                    yield f"id: {event['sequence']}\\nevent: {event['event_type']}\\ndata: {json.dumps(event, ensure_ascii=False)}\\n\\n"
                if run.status.value in {"completed", "stopped", "failed"} and cursor >= len(run.events):
                    break
                await asyncio.sleep(0.25)

        return StreamingResponse(event_stream(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @router.post("/runs/{run_id}/stop")
    async def stop_run(run_id: str):
        try:
            return _serialize(await runtime.stop(run_id))
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return router


def _serialize(run):
    return {"run_id": run.run_id, "session_id": run.session_id, "objective": run.objective,
            "status": run.status.value, "created_at": run.created_at.isoformat(),
            "updated_at": run.updated_at.isoformat(), "events": run.events,
            "results": [item.model_dump(mode="json") for item in run.results]}
