from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentRunStatus(StrEnum):
    CREATED = "created"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    STOPPED = "stopped"
    FAILED = "failed"


class AgentStep(BaseModel):
    """A model-proposed action. It is data, never executable code."""
    model_config = ConfigDict(extra="forbid")
    tool_id: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9][a-z0-9._-]+$")
    operation: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9][a-z0-9._-]+$")
    target: str = Field(min_length=1, max_length=2048)
    parameters: dict[str, Any] = Field(default_factory=dict)
    rationale: str = Field(default="", max_length=1000)


class AgentPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    objective: str = Field(min_length=1, max_length=2000)
    steps: list[AgentStep] = Field(min_length=1, max_length=12)


class ModelTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    plan: AgentPlan
    summary: str = Field(default="", max_length=4000)


class AgentEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    run_id: str
    sequence: int = Field(ge=1)
    event_type: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: dict[str, Any] = Field(default_factory=dict)

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, value: str) -> str:
        if not value or len(value) > 64:
            raise ValueError("Neplatný typ události.")
        return value
