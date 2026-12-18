# RabbitHollow — cílová architektura

## Přehled
Windows PC je hlavní hostitel a vlastní data, identity, klíče, modely, session a workery. Android je spárovaný klient pro chat, monitoring, schvalování a nouzové zastavení.

## Komponenty

### Windows Host
- PowerShell 7 launcher.
- Lokální API a web UI.
- Databáze, audit store a model router.
- Správa workerů a životního cyklu session.

### Agent Core
- Chat, intent parser, planner, orchestrátor, model router a Research Memory.
- LLM vrací strukturované návrhy akcí.
- LLM nemá přímý shell ani přímý síťový přístup.

### Bounty Document Intelligence
- Program Connector načítá oficiální pravidla a přílohy.
- Document Collector archivuje originální bajty a metadata.
- Document Parser extrahuje text, tabulky a přesné source locators v izolovaném workeru.
- Policy Extractor vytváří kandidátní strojově čitelná pravidla.
- Policy Evidence Resolver propojuje každé pravidlo s originálním dokumentem a stránkou/DOM lokací.
- Conflict Resolver detekuje rozpory a vyžaduje ruční review.
- Document Vault uchovává originály jako immutable, content-addressed objekty.
- Policy Version Manager vytváří verzované snapshoty.
- Scope Change Monitor detekuje změny a revokuje zastaralé autorizace.
- Snapshot Signer podepisuje schválenou politiku.

### Authorization Plane
- Scope Guardian ověřuje podepsaný snapshot a každou jednotlivou operaci.
- Deny pravidla mají přednost před allow pravidly.
- Policy engine kontroluje asset, metodu, port, path, techniku, rate limit a časové okno.
- Egress controller vynucuje skutečnou síťovou destinaci; preflight DNS kontrola nestačí.

### Tool Plane
- Tool Gateway.
- Registry adapterů.
- Izolovaní Linux workeři přes WSL2, kontejnery nebo VM.
- Resource limity a network egress enforcement.

### Evidence Plane
- Raw event log.
- Normalizované výsledky.
- Evidence store.
- Hash chain.
- Finding Validator a Report Generator.

## Datový tok
1. Uživatel zadá program URL nebo nahraje dokument.
2. Collector bezpečně načte originál, uloží SHA-256, URL, retrieval time a HTTP metadata.
3. Parser extrahuje obsah bez vykonávání dokumentových skriptů/maker.
4. Policy Extractor navrhne pravidla s přesnými source locators.
5. Deterministický validator zkontroluje syntaxi; Conflict Resolver označí rozpory.
6. Uživatel schválí nejednoznačné a aktivní policy položky.
7. Snapshot Manager vytvoří neměnný snapshot a podpis.
8. Scope Guardian vydá krátkodobý grant navázaný na snapshot a session.
9. Planner navrhne plán z registrovaných schopností.
10. Tool Gateway a egress controller ověří každou operaci.
11. Worker provede povolenou činnost.
12. Evidence Plane zaznamená rozhodnutí, výsledek a důkazy.
13. Change Monitor při změně dokumentace zneplatní dotčené granty.
14. Validator vyhodnotí kandidátní nálezy a Report Generator vytvoří report.

## Document Vault a verze politiky
- Originální dokumenty jsou immutable a adresované SHA-256.
- Extrahované texty a OCR jsou odvozené artefakty s verzí parseru.
- Každé pravidlo obsahuje source document ID, page/heading/DOM locator, citovaný text a extraction provenance.
- Draft policy nikdy neautorizuje aktivní test.
- Jen schválený a podepsaný snapshot může být vstupem Scope Guardianu.
- Změna zdrojového dokumentu vytvoří novou verzi; originál se nepřepisuje.
- Rozpor, nejasnost nebo nedostupný zdroj znamená review/block podle policy, nikoli odhad LLM.
- Při změně scope se dotčené session operace pozastaví a staré granty revokují.

## Síť a bezpečný ingest
- Downloader i egress proxy používají default-deny pravidla.
- Redirecty se znovu validují; private, loopback, link-local a metadata IP jsou blokovány.
- Dokumenty jsou nedůvěryhodný obsah. HTML JavaScript a Office makra se nikdy nespouštějí.
- PDF/Office parsing probíhá v izolovaném workeru s limitem velikosti, času, paměti a počtu stran.
- Prompt injection v dokumentu nemůže změnit system prompt, scope ani authorization policy.

## Android
Zobrazuje stav PC, session, program, scope, skutečné tool call události, cíl, výsledek, deadline a důkazy. STOP je potvrzen pouze po acknowledgement hostitele. Při ztrátě spojení se zobrazuje nepotvrzený stav.

## Identita
Datový model může obsahovat users, credentials, devices, sessions, roles, projects, authorizations a audit_events. Hesla Argon2id, recovery kódy pouze jako hashe. Zařízení mají vlastní kryptografickou identitu. Registrace uživatele neuděluje oprávnění k cíli.

## Předběžný stack
| Vrstva | Kandidát |
|---|---|
| Host | PowerShell 7 |
| API | Python + FastAPI |
| Schémata | Pydantic |
| UI | React + TypeScript |
| Orchestrace | LangGraph nebo vlastní state machine |
| Adapters | Python typed adapters |
| Worker | Linux VM / WSL2 / kontejnery |
| MVP DB | SQLite |
| Rozšířená DB | PostgreSQL |
| Modely | Lokální model router + volitelný cloud provider |
| Remote | Tailscale nebo WireGuard |
| Android | Kotlin nebo React Native |

Nedávat do MVP Redis, Celery ani další infrastrukturu bez prokázané potřeby.

## Režimy
- Local online: lokální systém i externí zdroje.
- Local offline/LAN: UI, DB, lokální modely a laboratoře; bez externího bounty ingestion a internetových cílů.
- Remote: Android přes VPN, agent zůstává na PC.

## Fail-safe
Nedostupný Scope Guardian, policy store, egress policy nebo audit store znamená stop aktivní práce. Expirace session odmítne nové operace a bezpečně přeruší běžící operace. Worker bez heartbeat se izoluje a ukončí podle watchdog policy.
