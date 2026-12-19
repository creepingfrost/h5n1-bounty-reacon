# H5N1 Bounty Recon — cílová architektura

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
- Model může vybírat jen registrované capabilities; názvy executable a argumenty sestavuje adapter.

### Model Center
- Lokální, verzovaný a kontrolovaný katalog specializovaných modelů.
- Model Installer stahuje pouze pevně definované artefakty z katalogu.
- Integrity Checker ověřuje kontrolní součty.
- Runtime Manager zajišťuje backend a načtení základního modelu/adapteru.
- Model Doctor diagnostikuje problémy a smí opravovat pouze allowlistované stavy.
- Inference Tester a Benchmark Suite určují, zda model může být označen jako READY.
- Model Router vybírá model podle úlohy, hardwaru a výsledků benchmarků.
- Model nemá oprávnění měnit bezpečnostní policy ani přímo spouštět nástroje.

### Authorization Plane
- Bounty Intelligence načítá pravidla a vytváří versioned scope snapshot.
- Scope Guardian validuje doménu, nástroj, operaci, expiraci a session.
- Krátkodobý grant je svázán s programem, snapshot hashem, povolenými nástroji a expirací.
- Egress controller je konečná síťová bezpečnostní hranice.
- DNS pre-check není náhradou egress firewallu/proxy.

### Tool Plane
- Tool Registry obsahuje validované manifesty schopností.
- Tool Gateway přijímá typované požadavky a kontroluje scope.
- Adapter sestavuje argv z pevného executable a allowlistovaných parametrů.
- Proces se spouští bez shellu.
- Linux workeři běží v izolované VM/kontejneru s resource limity.
- Výstup se normalizuje a vrací jako strukturovaná data.

### Evidence Plane
- Write-ahead audit před spuštěním nástroje.
- Výsledek, exit code, čas a vazba na autorizaci.
- Hash-chain JSONL v prototypu; produkčně append-only storage a podpisy.
- Raw event log, evidence store, Finding Validator a Report Generator.

## Datový tok
1. Uživatel zadá program a požadavek.
2. Bounty Intelligence načte pravidla.
3. Scope Guardian vytvoří scope snapshot; nejasnosti vyžadují ruční vyřešení.
4. Authorization Service vydá krátkodobý grant.
5. Planner navrhne plán z registrovaných capabilities.
6. Tool Gateway ověří každý požadavek a zapíše write-ahead audit.
7. Adapter spustí konkrétní executable v izolovaném workeru.
8. Egress proxy ověří skutečnou síťovou destinaci včetně DNS, redirectů a IP.
9. Evidence Plane zaznamená výsledek a provenance.
10. Correlator a Validator vyhodnotí kandidátní nálezy.
11. Report Generator vytvoří report.
12. Session Manager uzavře session a auditní souhrn.

## Tool Gateway — implementační kontrakt
- Klient posílá pouze tool ID, target, operation, parameters a timeout v pevném limitu.
- Klient nesmí posílat executable, shell text ani libovolné argv.
- Manifest určuje executable, capabilities, kategorii a enabled stav.
- Adapter má vlastní allowlist parametrů a validaci typů.
- Neznámý adapter, parametr, operace nebo vypnutý nástroj znamená deny.
- Každá operace potřebuje grant pro konkrétní session a nástroj.
- Audit se zapisuje před spuštěním. Nedostupný audit znamená zákaz spuštění.
- Timeout a cleanup musí ukončit celý procesní strom; prototyp zatím řeší pouze základní proces.

## Model lifecycle
1. Model Registry poskytne lokální manifest.
2. Hardware Profiler ověří kapacitu hostitele.
3. Uživatel potvrdí licenci a zahájí instalaci.
4. Downloader uloží soubory do staging adresáře.
5. Integrity Checker ověří definované SHA-256.
6. Runtime Manager připraví kompatibilní runtime.
7. Adapter Loader připojí LoRA, pokud jde o adapter.
8. Inference Tester provede smoke test.
9. Benchmark Suite vyhodnotí doménové úlohy.
10. Model Router zpřístupní model až po splnění acceptance policy.

## Síť
- API defaultně pouze na 127.0.0.1.
- LAN režim musí být explicitní a autentizovaný.
- Vzdálený přístup přes Tailscale nebo WireGuard.
- Workeři mají default-deny egress.
- DNS, redirecty a cílové IP se kontrolují na egress hranici.
- Loopback, private, link-local a metadata adresy jsou blokovány mimo výslovně povolenou laboratoř.

## Android
Zobrazuje stav PC, session, program, scope, skutečné tool call události, cíl, výsledek, deadline a důkazy. STOP je potvrzen pouze po acknowledgement hostitele.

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

## Režimy
- Local online: lokální systém i externí zdroje.
- Local offline/LAN: UI, DB, lokální modely a laboratoře; bez externího bounty ingestion a internetových cílů.
- Remote: Android přes VPN, agent zůstává na PC.

## Fail-safe
Nedostupný Scope Guardian, egress policy nebo audit store znamená stop aktivní práce. Expirace session odmítne nové úlohy a bezpečně přeruší běžící operace. Worker bez heartbeat se izoluje a ukončí podle watchdog policy.

## Stav implementace
Tool Gateway a Scope Guardian jsou zatím vývojový základ. Chybí podepsané granty, egress enforcement, izolované workery, process-tree cleanup, secret redaction, API integrace a nezávislé bezpečnostní review. Není schválen pro bounty provoz.
