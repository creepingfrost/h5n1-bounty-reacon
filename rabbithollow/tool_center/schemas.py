from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field

class ToolInstallStatus(StrEnum):
    AVAILABLE = "available"
    DOWNLOADING = "downloading"
    VERIFYING = "verifying"
    INSTALLED = "installed"
    FAILED = "failed"

class ToolArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    asset_by_platform: dict[str, str]
    artifact_path_by_platform: dict[str, str]
    max_bytes: int = Field(default=250_000_000, ge=1, le=2_000_000_000)

class ToolManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{1,63}$")
    name: str
    category: str
    provider: str = "github"
    repository: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    version: str = Field(pattern=r"^v?[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$")
    asset: ToolArtifact
    license: str
    license_url: str
    description: str
    use_profile: str = "local_static_analysis"
    installable: bool = False

class ToolInstallRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool_id: str
    accept_license: bool = False

class ToolInstallResult(BaseModel):
    tool_id: str
    status: ToolInstallStatus
    version: str | None = None
    path: str | None = None
    artifact_path: str | None = None
    sha256: str | None = None
    message: str

class ToolStatus(BaseModel):
    tool_id: str
    name: str
    version: str
    installed: bool
    enabled: bool
    path: str | None = None
    message: str
