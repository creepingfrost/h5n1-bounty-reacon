import base64
import binascii
from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_DOCUMENT_BYTES = 10 * 1024 * 1024
ALLOWED_MEDIA_TYPES = {
    "text/html",
    "text/plain",
    "application/pdf",
    "application/json",
}


class DocumentIngestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    program_id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{1,63}$")
    source_url: str | None = Field(default=None, max_length=2048)
    media_type: str
    content_base64: str = Field(min_length=4, max_length=((MAX_DOCUMENT_BYTES + 2) // 3) * 4)

    @field_validator("source_url")
    @classmethod
    def validate_source_url(cls, value: str | None) -> str | None:
        if value is None:
            return value
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("source_url musí být HTTPS URL bez přihlašovacích údajů")
        if parsed.fragment:
            raise ValueError("source_url nesmí obsahovat fragment")
        return value

    @field_validator("media_type")
    @classmethod
    def validate_media_type(cls, value: str) -> str:
        normalized = value.split(";", 1)[0].strip().lower()
        if normalized not in ALLOWED_MEDIA_TYPES:
            raise ValueError("Nepodporovaný typ dokumentu")
        return normalized

    def decoded_content(self) -> bytes:
        try:
            content = base64.b64decode(self.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("content_base64 není platné Base64") from exc
        if not content:
            raise ValueError("Prázdné dokumenty nejsou povoleny")
        if len(content) > MAX_DOCUMENT_BYTES:
            raise ValueError("Dokument překračuje limit 10 MiB")
        return content


class DocumentRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str
    program_id: str
    source_url: str | None
    retrieved_at: datetime
    media_type: str
    byte_size: int
    sha256: str
    storage_uri: str
