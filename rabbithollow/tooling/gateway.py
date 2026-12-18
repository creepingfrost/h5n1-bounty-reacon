import asyncio
import os
import shutil
import signal
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from .audit import HashChainAudit
from .contracts import ScopeGrant, ToolRequest, ToolResult
from .registry import ToolRegistry
from .scope_guardian import ScopeGuardian

class ToolGateway:
    """Linux-worker executor: fixed adapters, no shell and bounded process output."""
    OUTPUT_LIMIT = 256 * 1024

    def __init__(self, registry: ToolRegistry, guardian: ScopeGuardian, audit: HashChainAudit,
                 grants: dict[str, ScopeGrant],
                 executable_roots: tuple[Path, ...] = (Path("/usr/bin"), Path("/usr/local/bin"))):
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

    @classmethod
    async def _read_bounded(cls, stream: asyncio.StreamReader) -> bytes:
        chunks: list[bytes] = []
        total = 0
        while chunk := await stream.read(16 * 1024):
            remaining = cls.OUTPUT_LIMIT - total
            if remaining > 0:
                kept = chunk[:remaining]
                chunks.append(kept)
                total += len(kept)
        data = b"".join(chunks)
        return data + (b"\n[OUTPUT TRUNCATED]" if total >= cls.OUTPUT_LIMIT else b"")

    @staticmethod
    async def _terminate_group(process: asyncio.subprocess.Process) -> None:
        # Kill the process group even if its leader already exited: descendants may
        # still hold inherited stdout/stderr pipes open.
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            elif process.returncode is None:
                process.kill()
        except ProcessLookupError:
            pass
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except asyncio.TimeoutError:
            pass

    async def execute(self, request: ToolRequest) -> ToolResult:
        request_id = str(uuid.uuid4())
        started = datetime.now(timezone.utc)
        event_id = None
        process = None
        try:
            if os.name != "posix":
                raise RuntimeError("Tool worker musí běžet v izolovaném Linux prostředí.")
            grant = self.grants.get(request.session_id)
            if grant is None:
                raise PermissionError("Session nemá platnou scope autorizaci.")
            host = self.guardian.authorize(request, grant)
            parsed = urlsplit(request.target if "://" in request.target else f"https://{request.target}")
            if parsed.scheme != "https":
                raise PermissionError("HTTP probe adapter povoluje pouze HTTPS.")
            definition = self.registry.get(request.tool_id)
            if not definition.enabled:
                raise PermissionError("Nástroj je v katalogu vypnutý.")
            if definition.id != "httpx-probe" or request.operation != "metadata-probe":
                raise PermissionError("Pro tento nástroj/operaci není implementován bezpečný adapter.")
            executable = self._resolve_executable(definition.executable)
            flag_map = {"title": "-title", "status_code": "-status-code", "tech_detect": "-tech-detect"}
            if set(request.parameters) - set(flag_map):
                raise ValueError("Požadovány nepovolené parametry.")
            argv = [executable, "-silent", "-json", "-u", f"https://{host}"]
            for key, value in request.parameters.items():
                if type(value) is not bool:
                    raise ValueError(f"Parametr {key} musí být boolean.")
                if value:
                    argv.append(flag_map[key])

            event_id = self.audit.append({"phase": "tool.start", "request_id": request_id,
                "session_id": request.session_id, "authorization_id": grant.authorization_id,
                "scope_snapshot": grant.snapshot_sha256, "tool_id": definition.id,
                "target": host, "operation": request.operation, "argv": argv[1:]})

            with tempfile.TemporaryDirectory(prefix="rh-worker-") as workdir:
                env = {"PATH": "/usr/bin:/usr/local/bin", "HOME": workdir, "LANG": "C.UTF-8"}
                process = await asyncio.create_subprocess_exec(
                    *argv, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                    cwd=workdir, env=env, start_new_session=True,
                )
                stdout_task = asyncio.create_task(self._read_bounded(process.stdout))
                stderr_task = asyncio.create_task(self._read_bounded(process.stderr))
                wait_task = asyncio.create_task(process.wait())
                try:
                    await asyncio.wait_for(
                        asyncio.gather(wait_task, stdout_task, stderr_task),
                        timeout=request.timeout_seconds,
                    )
                    stdout, stderr = stdout_task.result(), stderr_task.result()
                except (asyncio.TimeoutError, asyncio.CancelledError):
                    await self._terminate_group(process)
                    for task in (wait_task, stdout_task, stderr_task):
                        if not task.done():
                            task.cancel()
                    await asyncio.gather(wait_task, stdout_task, stderr_task, return_exceptions=True)
                    raise
            result = ToolResult(request_id=request_id, status="completed" if process.returncode == 0 else "failed",
                                exit_code=process.returncode, stdout=stdout.decode(errors="replace"),
                                stderr=stderr.decode(errors="replace"), started_at=started,
                                finished_at=datetime.now(timezone.utc), audit_event_id=event_id)
            self.audit.append({"phase": "tool.finish", "request_id": request_id,
                               "status": result.status, "exit_code": result.exit_code})
            return result
        except asyncio.CancelledError:
            if process is not None:
                await self._terminate_group(process)
            try:
                self.audit.append({"phase": "tool.cancelled", "request_id": request_id,
                                   "session_id": request.session_id, "tool_id": request.tool_id})
            finally:
                raise
        except Exception as exc:
            result = ToolResult(request_id=request_id,
                status="denied" if isinstance(exc, PermissionError) else "failed",
                stderr=f"{type(exc).__name__}: {exc}", started_at=started,
                finished_at=datetime.now(timezone.utc), audit_event_id=event_id)
            self.audit.append({"phase": "tool.reject_or_error", "request_id": request_id,
                               "session_id": request.session_id, "tool_id": request.tool_id,
                               "target": request.target, "status": result.status,
                               "error": result.stderr[:1000]})
            return result
