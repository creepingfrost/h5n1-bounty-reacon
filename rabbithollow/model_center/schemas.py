from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

class ModelStatus(StrEnum):
    AVAILABLE = "available"
    NOT_INSTALLED = "not_installed"
    DOWNLOADING = "downloading"
    VERIFYING = "verifying"
    CONFIGURING = "configuring"
    TESTING = "testing"
    DOWNLOADED = "downloaded"
    READY = "ready"
    DEGRADED = "degraded"
    FAILED = "failed"

class ModelArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    filename: str = Field(min_length=1, max_length=255)
    sha256: str | None = Field(default=None, pattern=r"^[a-fA-F0-9]{64}$")

class ModelManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{1,63}$")
    name: str
    provider: str = "huggingface"
    repository: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    revision: str = Field(min_length=1, max_length=64)
    license: str
    specialization: list[str]
    description: str
    base_model: str | None = None
    artifacts: list[ModelArtifact] = Field(default_factory=list)
    status: ModelStatus = ModelStatus.AVAILABLE
    evidence_url: HttpUrl | None = None
    experimental: bool = True

class InstallRequest(BaseModel):
    model_id: str
    accept_license: bool = False

class InstallResult(BaseModel):
    model_id: str
    status: ModelStatus
    path: str | None = None
    message: str
    repair_attempted: bool = False

class HardwareProfile(BaseModel):
    os: str
    python: str
    ram_bytes: int | None = None
    gpu_name: str | None = None
    vram_bytes: int | None = None
    free_disk_bytes: int
    detected_backends: list[str] = Field(default_factory=list)

class Diagnostic(BaseModel):
    code: str
    severity: str
    message: str
    repairable: bool = False
