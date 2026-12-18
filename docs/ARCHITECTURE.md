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

### Authorization Plane
- Bounty Intelligence.
- Scope Guardian.
- Podepsaná session autorizace.
- Policy engine a egress controller.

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
1. Uživatel zadá program a požadavek.
2. Bounty Intelligence načte pravidla.
3. Scope Guardian vytvoří scope snapshot.
4. Nejasnosti se ručně vyřeší.
5. Systém vydá krátkodobou session autorizaci.
6. Planner navrhne plán z registrovaných schopností.
7. Tool Gateway ověří každou operaci.
8. Izolovaný worker provede povolenou činnost.
9. Evidence Plane zaznamená události a důkazy.
10. Correlator a Validator vyhodnotí kandidátní nálezy.
11. Report Generator vytvoří report.
12. Session Manager uzavře session a auditní souhrn.

## Síť
- API defaultně pouze na 127.0.0.1.
- LAN režim musí být explicitní a autentizovaný.
- Vzdálený přístup přes Tailscale nebo WireGuard.
- Žádné veřejně otevřené API porty.
- Workeři mají default-deny egress.
- DNS, redirecty a cílové IP se znovu validují.
- Loopback, private, link-local a metadata adresy jsou blokovány mimo výslovně povolenou laboratoř.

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
Nedostupný Scope Guardian, egress policy nebo audit store znamená stop aktivní práce. Expirace session odmítne nové úlohy a bezpečně přeruší běžící operace. Worker bez heartbeat se izoluje a ukončí podle watchdog policy.