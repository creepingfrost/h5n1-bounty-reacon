import ipaddress
import socket
from datetime import datetime, timezone
from urllib.parse import urlsplit
from .contracts import ScopeGrant, ToolRequest

class ScopeDenied(PermissionError):
    pass

class ScopeGuardian:
    """Fail-closed target pre-check. Egress enforcement remains mandatory."""
    def __init__(self, resolver=None):
        self.resolver = resolver or socket.getaddrinfo

    @staticmethod
    def _normalize_domain(value: str) -> str:
        value = value.strip().rstrip(".")
        try:
            normalized = value.encode("idna").decode("ascii").lower()
        except UnicodeError as exc:
            raise ScopeDenied("Doménu nelze bezpečně normalizovat.") from exc
        if not normalized or len(normalized) > 253 or any(
            not label or len(label) > 63 or label.startswith("-") or label.endswith("-")
            for label in normalized.split(".")
        ):
            raise ScopeDenied("Neplatný název domény.")
        if any(char not in "abcdefghijklmnopqrstuvwxyz0123456789-." for char in normalized):
            raise ScopeDenied("Doména obsahuje nepovolené znaky.")
        return normalized

    def _scope_sets(self, grant: ScopeGrant) -> tuple[set[str], set[str]]:
        exact: set[str] = set()
        wildcard: set[str] = set()
        for item in grant.exact_domains:
            if "*" in item:
                raise ScopeDenied("Exact scope nesmí obsahovat wildcard.")
            exact.add(self._normalize_domain(item))
        for item in grant.wildcard_domains:
            if not item.startswith("*.") or item.count("*") != 1:
                raise ScopeDenied("Wildcard musí mít přesný tvar *.example.com.")
            wildcard.add(self._normalize_domain(item[2:]))
        return exact, wildcard

    def authorize(self, request: ToolRequest, grant: ScopeGrant) -> str:
        now = datetime.now(timezone.utc)
        expiry = grant.expires_at
        if expiry.tzinfo is None or expiry.utcoffset() is None:
            raise ScopeDenied("Expirace autorizace nemá platnou časovou zónu.")
        if expiry <= now:
            raise ScopeDenied("Autorizace session vypršela.")
        if request.tool_id not in grant.allowed_tools:
            raise ScopeDenied("Nástroj není povolený v tomto scope.")
        try:
            parsed = urlsplit(request.target if "://" in request.target else f"https://{request.target}")
            port = parsed.port
        except ValueError as exc:
            raise ScopeDenied("URL nebo port není validní.") from exc
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ScopeDenied("Cíl musí být HTTP(S) host.")
        if parsed.username or parsed.password or parsed.fragment:
            raise ScopeDenied("URL obsahuje nepovolenou část.")
        if parsed.path not in ("", "/") or parsed.query:
            raise ScopeDenied("Tento adapter přijímá pouze origin bez cesty a query.")
        if port not in (None, 80, 443):
            raise ScopeDenied("Nestandardní port není v tomto adapteru povolen.")
        host = self._normalize_domain(parsed.hostname)
        exact, wildcard = self._scope_sets(grant)
        if not (host in exact or any(host.endswith("." + suffix) for suffix in wildcard)):
            raise ScopeDenied("Cíl není součástí výslovně autorizovaného scope.")
        try:
            records = self.resolver(host, port or (443 if parsed.scheme == "https" else 80),
                                    type=socket.SOCK_STREAM)
            addresses = {record[4][0] for record in records}
            if not addresses:
                raise ScopeDenied("DNS nevrátilo žádnou adresu.")
            for raw in addresses:
                address = ipaddress.ip_address(raw.split("%", 1)[0])
                if not address.is_global:
                    raise ScopeDenied("Cíl se překládá na ne-veřejnou IP adresu.")
        except ScopeDenied:
            raise
        except Exception as exc:
            raise ScopeDenied("DNS cíl se nepodařilo bezpečně ověřit.") from exc
        return host
