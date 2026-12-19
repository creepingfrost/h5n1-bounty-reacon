from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class CryptoToolManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{1,63}$")
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    repository: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    license: str = Field(min_length=1, max_length=80)
    license_url: str = Field(pattern=r"^https://")
    description: str = Field(min_length=1, max_length=500)
    capabilities: list[str] = Field(min_length=1, max_length=30)
    execution_mode: Literal["container_required"]
    availability: Literal["catalog_only", "approved"]
    target_policy: Literal[
        "local_source_only",
        "local_source_or_local_fork",
        "local_bytecode_or_local_fork",
        "explicit_authorized_scope",
    ]


class CryptoToolCatalog(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tools: list[CryptoToolManifest]
