# H5N1 Probe Engine

**Verze kontraktu:** 0.1.0  
**Stav:** implementovaný deterministický analyzátor dodaných observací; aktivní síťové adaptéry nejsou součástí této změny.

## Účel
Probe Engine sjednocuje výstupy sond do normalizovaných kandidátních nálezů. Sondy jsou oddělené od orchestrace a nikdy samy nerozhodují o autorizaci. Každá aktivní síťová operace musí projít Scope Guardianem a Tool Gateway; DNS pre-check není egress enforcement.

## Implementované analytické sondy
| ID | Sonda | Vstupní observace | Výstupy |
|---|---|---|---|
| DNS | DNS Probe | DNS records, DNSSEC status, CNAME stav | DNSSEC bez validace, podezření na dangling CNAME |
| TLS | TLS Probe | certifikát, hostname validation, chain, protocol | hostname mismatch, invalid chain, expiry, legacy TLS |
| HTTP | HTTP Probe | response headers | missing HSTS/CSP/nosniff, server banner |
| API | API Probe | validace OpenAPI a security deklarace | nevalidní spec, operace bez deklarovaného security |
| Technology | Technology Probe | normalizovaný technology inventory a intelligence | kandidátní zastaralé komponenty |
| CT | Certificate Transparency Probe | normalizované CT hostname výsledky | neočekávané hostname k ručnímu scope review |

## Kontrakt
ProbeObservation obsahuje typ, target, UTC timestamp, zdroj a typovaná data. ProbeFinding obsahuje stabilní probe ID, severity, confidence, evidence, timestamp a výchozí stav candidate.

Vstupní data jsou nedůvěryhodná. Engine je pouze analyzuje; nespouští shell, nevytváří síťová spojení, neprovádí exploitaci a nepovyšuje hypotézu na potvrzenou zranitelnost.

## Bezpečnostní pravidla
- Žádný aktivní test bez platného Scope Guardian grantu.
- Sondy nesmí obcházet Tool Gateway ani používat vlastní HTTP klienty mimo schválené adaptéry.
- Každá síťová observace musí nést source/provenance a vazbu na auditní event.
- CT hostname ani DNS záznam automaticky nerozšiřuje autorizovaný scope.
- Chybějící OpenAPI security deklarace sama o sobě nedokazuje veřejný přístup.
- Zastaralá komponenta bez ověřené verze/CVE zůstává informační hypotézou.
- Citlivé hodnoty (cookies, tokens, credentials, API keys) musí být redigovány před uložením evidence.

## Další integrační krok
Připojit Probe Engine k centrálnímu API/session orchestrátoru, přidat adapter-specific schema validation a provenance references, následně implementovat síťové adaptéry až po dokončení egress enforcementu a izolace workerů. Do té doby se sondy používají nad bezpečně získanými nebo laboratorními observacemi.

## Testování
Tests/test_probes.py ověřuje klasifikaci observací, výchozí candidate status, confidence a odmítnutí nevalidních vstupů. Testy musí běžet v CI; samotné přidání testů není důkazem úspěšného CI běhu.
