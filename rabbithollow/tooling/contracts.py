from datetime import datetime, timezone
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field

class ToolCategory(StrEnum):
    RECON = "recon"
    WEB = "web"
    CODE = "code"
    MOBILE = "mobile"

class ToolDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{1,63}$")
    name: str
    category: ToolCategory
    executable: str
    version: str
    description: str
    capabilities: list[str]
    requires_network: bool = True
    enabled: bool = False

class ScopeGrant(BaseModel):
    model_config = ConfigDict(extra="forbid")
    program_id: str
    snapshot_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    exact_domains: list[str] = Field(default_factory=list)
    wildcard_domains: list[str] = Field(default_factory=list)
    allowed_tools: list[str] = Field(default_factory=list)
    expires_at: datetime
    authorization_id: str

class ToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: str
    tool_id: str
    target: str
    operation: str
    parameters: dict = Field(default_factory=dict)
    timeout_seconds: int = Field(default=30, ge=1, le=300)

class ToolResult(BaseModel):
    request_id: str
    status: str
    exit_code: int | None = None
    stdout: str = ""
    stderr: str = ""
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    finished_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    audit_event_id: str | None = None
