import ipaddress
import socket
from datetime import datetime, timezone
from urllib.parse import urlsplit
from .contracts import ScopeGrant, ToolRequest

class ScopeDenied(PermissionError):
    pass

class ScopeGuardian:
    """Fail-closed target authorization. Network egress enforcement remains mandatory."""
    def __init__(self, resolver=None):
        self.resolver = resolver or socket.getaddrinfo

    @staticmethod
    def _normalize_domain(value: str) -> str:
        value = value.strip().rstrip(".").encode("idna").decode("ascii").lower()
        if not value or "/" in value or ":" in value or "@" in value:
            raise ScopeDenied("Neplatný název domény.")
        return value

    def authorize(self, request: ToolRequest, grant: ScopeGrant) -> str:
        now = datetime.now(timezone.utc)
        expiry = grant.expires_at
        if expiry.tzinfo is None:
            raise ScopeDenied("Expirace autorizace nemá časovou zónu.")
        if expiry <= now:
            raise ScopeDenied("Autorizace session vypršela.")
        if request.tool_id not in grant.allowed_tools:
            raise ScopeDenied("Nástroj není povolený v tomto scope.")
        parsed = urlsplit(request.target if "://" in request.target else f"https://{request.target}")
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ScopeDenied("Cíl musí být HTTP(S) host.")
        if parsed.username or parsed.password or parsed.fragment:
            raise ScopeDenied("URL obsahuje nepovolenou část.")
        if parsed.path not in ("", "/") or parsed.query:
            raise ScopeDenied("Tento adapter přijímá pouze origin bez cesty a query.")
        if parsed.port not in (None, 80, 443):
            raise ScopeDenied("Nestandardní port není v tomto adapteru povolen.")
        host = self._normalize_domain(parsed.hostname)
        exact = {self._normalize_domain(x) for x in grant.exact_domains}
        wildcard = {self._normalize_domain(x.lstrip("*.")) for x in grant.wildcard_domains}
        in_scope = host in exact or any(host.endswith("." + suffix) for suffix in wildcard)
        if not in_scope:
            raise ScopeDenied("Cíl není součástí výslovně autorizovaného scope.")
        try:
            records = self.resolver(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
            addresses = {record[4][0] for record in records}
        except Exception as exc:
            raise ScopeDenied("DNS cíl se nepodařilo bezpečně ověřit.") from exc
        if not addresses:
            raise ScopeDenied("DNS nevrátilo žádnou adresu.")
        for raw in addresses:
            address = ipaddress.ip_address(raw.split("%", 1)[0])
            if not address.is_global:
                raise ScopeDenied("Cíl se překládá na ne-veřejnou IP adresu.")
        return host
