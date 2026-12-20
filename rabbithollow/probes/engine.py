from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProbeKind(StrEnum):
    DNS = "dns"
    TLS = "tls"
    HTTP = "http"
    API = "api"
    TECHNOLOGY = "technology"
    CERTIFICATE_TRANSPARENCY = "certificate_transparency"


class ProbeObservation(BaseModel):
    """Evidence collected by an authorized adapter; this model performs no I/O."""
    model_config = ConfigDict(extra="forbid")
    kind: ProbeKind
    target: str = Field(min_length=1, max_length=253)
    observed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: dict[str, Any] = Field(default_factory=dict)
    source: str = Field(default="adapter", min_length=1, max_length=128)

    @field_validator("observed_at")
    @classmethod
    def timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at musí obsahovat časovou zónu")
        return value


class ProbeFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")
    probe_id: str
    target: str
    title: str
    severity: str
    confidence: float = Field(ge=0, le=1)
    description: str
    evidence: dict[str, Any]
    observed_at: datetime
    status: str = "candidate"


class ProbeEngine:
    """Deterministic analysis of supplied observations; never contacts targets."""
    VERSION = "0.1.0"

    def analyze(self, observation: ProbeObservation) -> list[ProbeFinding]:
        dispatch = {
            ProbeKind.DNS: self._dns,
            ProbeKind.TLS: self._tls,
            ProbeKind.HTTP: self._http,
            ProbeKind.API: self._api,
            ProbeKind.TECHNOLOGY: self._technology,
            ProbeKind.CERTIFICATE_TRANSPARENCY: self._ct,
        }
        return dispatch[observation.kind](observation)

    @staticmethod
    def _finding(o: ProbeObservation, probe_id: str, title: str, severity: str,
                 description: str, evidence: dict[str, Any], confidence: float = .9) -> ProbeFinding:
        return ProbeFinding(probe_id=probe_id, target=o.target, title=title, severity=severity,
                            confidence=confidence, description=description, evidence=evidence,
                            observed_at=o.observed_at)

    def _dns(self, o: ProbeObservation) -> list[ProbeFinding]:
        d, out = o.data, []
        records = d.get("records", {})
        if not isinstance(records, dict):
            return out
        if d.get("dnssec_validated") is False:
            out.append(self._finding(o, "dns.dnssec-unvalidated", "DNSSEC nebyl validován", "info",
                                     "Resolver nepotvrdil DNSSEC validaci; samo o sobě to nedokazuje zranitelnost.",
                                     {"dnssec_validated": False}, .7))
        if d.get("dangling_cname") is True:
            out.append(self._finding(o, "dns.dangling-cname", "Podezření na osiřelý CNAME", "medium",
                                     "Zdrojová observace označila CNAME cíl jako nedostupný nebo neregistrovaný. Vyžaduje ruční ověření takeover rizika.",
                                     {"cname": records.get("CNAME"), "dangling_cname": True}, .65))
        return out

    def _tls(self, o: ProbeObservation) -> list[ProbeFinding]:
        d, out = o.data, []
        if d.get("hostname_valid") is False:
            out.append(self._finding(o, "tls.hostname-mismatch", "Neshoda TLS hostname", "high",
                                     "Certifikát neodpovídá ověřovanému hostname.", {"hostname_valid": False}))
        if d.get("chain_valid") is False:
            out.append(self._finding(o, "tls.invalid-chain", "Neplatný řetězec certifikátu", "high",
                                     "TLS certifikační řetězec nebyl validován.", {"chain_valid": False}))
        if d.get("expires_at") and d.get("expired") is True:
            out.append(self._finding(o, "tls.expired", "Expirovaný TLS certifikát", "medium",
                                     "Certifikát je podle zdrojové observace po expiraci.",
                                     {"expires_at": d["expires_at"]}))
        if d.get("protocol") in {"TLSv1", "TLSv1.0", "TLSv1.1", "SSLv3"}:
            out.append(self._finding(o, "tls.legacy-protocol", "Zastaralý TLS protokol", "medium",
                                     "Server podporuje zastaralý kryptografický protokol.", {"protocol": d["protocol"]}))
        return out

    def _http(self, o: ProbeObservation) -> list[ProbeFinding]:
        d, out = o.data, []
        headers = d.get("headers", {})
        if not isinstance(headers, dict):
            return out
        normalized = {str(k).lower(): str(v) for k, v in headers.items()}
        checks = (("strict-transport-security", "http.missing-hsts", "Chybí HSTS", "medium"),
                  ("content-security-policy", "http.missing-csp", "Chybí CSP", "low"),
                  ("x-content-type-options", "http.missing-nosniff", "Chybí X-Content-Type-Options", "low"))
        for header, probe_id, title, severity in checks:
            if header not in normalized:
                out.append(self._finding(o, probe_id, title, severity,
                                         f"HTTP odpověď neobsahuje hlavičku {header}.", {"missing_header": header}, .95))
        server = normalized.get("server")
        if server:
            out.append(self._finding(o, "http.server-disclosure", "Server banner disclosure", "info",
                                     "HTTP odpověď zveřejňuje serverový banner.", {"server": server}, .98))
        return out

    def _api(self, o: ProbeObservation) -> list[ProbeFinding]:
        d, out = o.data, []
        if d.get("openapi_valid") is False:
            out.append(self._finding(o, "api.invalid-openapi", "Nevalidní OpenAPI dokument", "low",
                                     "Specifikace neprošla validací; může jít o chybu dokumentace, nikoliv zranitelnost.",
                                     {"openapi_valid": False}, .95))
        for item in d.get("operations_without_security", []) if isinstance(d.get("operations_without_security", []), list) else []:
            if isinstance(item, str):
                out.append(self._finding(o, "api.missing-security", "API operace bez deklarovaného zabezpečení", "medium",
                                         "OpenAPI operace neobsahuje security požadavek. Je nutné ověřit, zda endpoint skutečně vyžaduje autentizaci.",
                                         {"operation": item}, .7))
        return out

    def _technology(self, o: ProbeObservation) -> list[ProbeFinding]:
        d = o.data
        items = d.get("outdated_components", [])
        if not isinstance(items, list):
            return []
        return [self._finding(o, "technology.outdated-component", "Podezření na zastaralou komponentu", "info",
                              "Komponenta byla označena jako zastaralá externím intelligence zdrojem; verzi a dopad je nutné ověřit.",
                              {"component": item}, .6) for item in items if isinstance(item, dict)]

    def _ct(self, o: ProbeObservation) -> list[ProbeFinding]:
        names = o.data.get("unexpected_names", [])
        if not isinstance(names, list) or not names:
            return []
        return [self._finding(o, "ct.unexpected-hostname", "Neočekávaný hostname v CT", "info",
                              "Certifikát obsahuje hostname mimo známý inventář. Samotný CT záznam neznamená, že je hostitel aktivní nebo v scope.",
                              {"hostname": name}, .8) for name in names if isinstance(name, str)]
