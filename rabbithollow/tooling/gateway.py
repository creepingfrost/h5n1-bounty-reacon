import asyncio
import os
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from .audit import HashChainAudit
from .contracts import ScopeGrant, ToolRequest, ToolResult
from .registry import ToolRegistry
from .scope_guardian import ScopeGuardian

class ToolGateway:
    """Minimal controlled executor. No shell, no user-supplied executable, no arbitrary argv."""
    def __init__(self, registry: ToolRegistry, guardian: ScopeGuardian, audit: HashChainAudit,
                 grants: dict[str, ScopeGrant], executable_roots: tuple[Path, ...] = (Path("/usr/bin"), Path("/usr/local/bin"))):
        self.registry, self.guardian, self.audit, self.grants = registry, guardian, audit, grants
        self.executable_roots = tuple(p.resolve() for p in executable_roots)

    def _resolve_executable(self, name: str) -> str:
        found = shutil.which(name)
        if not found:
            raise FileNotFoundError(f"Nástroj '{name}' není nainstalovaný.")
        path = Path(found).resolve()
        if not any(path == root / name or root in path.parents for root in self.executable_roots):
            raise PermissionError("Binární soubor neleží v povoleném adresáři.")
        if not os.access(path, os.X_OK):
            raise PermissionError("Binární soubor není spustitelný.")
        return str(path)

    async def execute(self, request: ToolRequest) -> ToolResult:
        request_id = str(uuid.uuid4())
        started = datetime.now(timezone.utc)
        grant = self.grants.get(request.session_id)
        try:
            if grant is None:
                raise PermissionError("Session nemá platnou scope autorizaci.")
            host = self.guardian.authorize(request, grant)
            definition = self.registry.get(request.tool_id)
            if not definition.enabled:
                raise PermissionError("Nástroj je v katalogu vypnutý.")
            executable = self._resolve_executable(definition.executable)
            # This first gateway slice intentionally exposes only a narrow HTTP probe adapter.
            if definition.id != "httpx-probe":
                raise PermissionError("Tento adapter zatím nemá implementovaný bezpečný argument builder.")
            allowed = {"title", "status_code", "tech-detect", "follow-host-redirects"}
            if set(request.parameters) - allowed:
                raise ValueError("Požadovány nepovolené parametry.")
            argv = [executable, "-silent", "-json", "-u", f"https://{host}"]
            for key, value in request.parameters.items():
                if value is True and key in allowed:
                    argv.append(f"-{key}")
                elif value not in (False, None):
                    raise ValueError(f"Neplatná hodnota parametru: {key}")
            process = await asyncio.create_subprocess_exec(*argv, stdout=asyncio.subprocess.PIPE,
                                                            stderr=asyncio.subprocess.PIPE)
            try:
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=request.timeout_seconds)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                raise TimeoutError("Nástroj překročil časový limit.")
            result = ToolResult(request_id=request_id, status="completed" if process.returncode == 0 else "failed",
                                exit_code=process.returncode, stdout=stdout.decode(errors="replace")[-20000:],
                                stderr=stderr.decode(errors="replace")[-8000:], started_at=started,
                                finished_at=datetime.now(timezone.utc))
        except Exception as exc:
            result = ToolResult(request_id=request_id, status="denied" if isinstance(exc, PermissionError) else "failed",
                                stderr=f"{type(exc).__name__}: {exc}", started_at=started,
                                finished_at=datetime.now(timezone.utc))
        event_id = self.audit.append({"request_id": request_id, "session_id": request.session_id,
                                      "tool_id": request.tool_id, "target": request.target,
                                      "operation": request.operation, "status": result.status,
                                      "exit_code": result.exit_code, "error": result.stderr[:1000]})
        return result.model_copy(update={"audit_event_id": event_id})
