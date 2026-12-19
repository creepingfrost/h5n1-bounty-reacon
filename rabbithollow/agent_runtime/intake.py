import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import urlsplit


_URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
_DOMAIN_RE = re.compile(r"(?<![@\w.-])(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}(?![\w.-])")
_IPV4_RE = re.compile(r"(?<![\w:])(?:\d{1,3}\.){3}\d{1,3}(?![\w:])")
_PATH_RE = re.compile(r"""(?<!\w)(?:[A-Za-z]:\\[^\s\"']+|/(?:[^\s\"']+/)*[^\s\"']+|\.{1,2}/[^\s\"']+)""")


@dataclass(frozen=True)
class IntakeTarget:
    kind: str
    value: str
    handling: str
    authorization: str


def classify_target(value: str) -> IntakeTarget:
    raw = value.strip().rstrip(".,);]")
    if not raw:
        raise ValueError("Cíl je prázdný.")

    if "://" in raw:
        parsed = urlsplit(raw)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Podporované URL musí používat HTTP nebo HTTPS.")
        if parsed.username or parsed.password:
            raise ValueError("URL nesmí obsahovat přihlašovací údaje.")
        return IntakeTarget("url", raw, "web_assessment", "explicit_authorized_scope")

    try:
        address = ipaddress.ip_address(raw)
        return IntakeTarget("ip", str(address), "network_assessment", "explicit_ip_scope_and_egress_policy")
    except ValueError:
        pass

    if raw.startswith(("/", "./", "../")) or re.match(r"^[A-Za-z]:\\", raw):
        return IntakeTarget("local_path", raw, "local_file_analysis", "user_selected_local_file_or_folder")

    if re.fullmatch(r"[A-Za-z0-9.-]+", raw) and "." in raw:
        return IntakeTarget("domain", raw.lower().rstrip("."), "web_assessment", "explicit_authorized_scope")

    raise ValueError("Cíl nelze bezpečně klasifikovat. Pošli URL, doménu, IP nebo cestu k lokálním datům.")


def parse_chat_intake(message: str) -> list[IntakeTarget]:
    if not message.strip() or len(message) > 8000:
        raise ValueError("Zpráva musí mít 1 až 8000 znaků.")

    candidates: list[str] = []
    url_matches = list(_URL_RE.finditer(message))
    ip_matches = list(_IPV4_RE.finditer(message))
    url_spans = [match.span() for match in url_matches]
    ip_spans = [match.span() for match in ip_matches]
    candidates.extend(match.group(0) for match in url_matches)
    candidates.extend(
        match.group(0) for match in _PATH_RE.finditer(message)
        if not any(start <= match.start() < end for start, end in url_spans)
    )
    candidates.extend(match.group(0) for match in ip_matches)
    for match in _DOMAIN_RE.finditer(message):
        inside_url = any(start <= match.start() < end for start, end in url_spans)
        inside_ip = any(start <= match.start() and match.end() <= end for start, end in ip_spans)
        if not inside_url and not inside_ip:
            candidates.append(match.group(0))

    results: list[IntakeTarget] = []
    seen: set[tuple[str, str]] = set()
    for candidate in candidates:
        try:
            target = classify_target(candidate)
        except ValueError:
            continue
        key = (target.kind, target.value)
        if key not in seen:
            seen.add(key)
            results.append(target)
    return results
