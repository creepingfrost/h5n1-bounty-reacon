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
- Bounty Intelligence načítá pravidla a vytváří versioned scope snapshot.
- Scope Guardian ověřuje podepsaný snapshot a každou jednotlivou operaci.
- Deny pravidla mají přednost před allow pravidly.
- Policy engine kontroluje asset, metodu, port, path, techniku, rate limit a časové okno.
- Krátkodobý grant je svázán s programem, snapshot hashem, povolenými nástroji a expirací.
- Egress controller vynucuje skutečnou síťovou destinaci; preflight DNS kontrola nestačí.

### Tool Plane
- Tool Registry obsahuje validované manifesty schopností.
- Tool Gateway přijímá typované požadavky a kontroluje scope.
- Adapter sestavuje argv z pevného executable a allowlistovaných parametrů.
- Proces se spouští bez shellu.
- Linux workeři běží v izolované VM/kontejneru s resource limity.
- Egress proxy ověřuje skutečnou síťovou destinaci včetně DNS, redirectů a IP.
- Výstup se normalizuje a vrací jako strukturovaná data.

### Evidence Plane
- Write-ahead audit před spuštěním nástroje.
- Výsledek, exit code, čas a vazba na autorizaci.
- Hash-chain JSONL v prototypu; produkčně append-only storage a podpisy.
- Raw event log, evidence store, Finding Validator a Report Generator.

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

## Tool Gateway — implementační kontrakt
- Klient posílá pouze tool ID, target, operation, parameters a timeout v pevném limitu.
- Klient nesmí posílat executable, shell text ani libovolné argv.
- Manifest určuje executable, capabilities, kategorii a enabled stav.
- Adapter má vlastní allowlist parametrů a validaci typů.
- Neznámý adapter, parametr, operace nebo vypnutý nástroj znamená deny.
- Každá operace potřebuje grant pro konkrétní session a nástroj.
- Audit se zapisuje před spuštěním. Nedostupný audit znamená zákaz spuštění.
- Timeout a cleanup musí ukončit celý procesní strom; aktuální prototyp má omezení popsaná v roadmapě.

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

## Stav implementace
Tool Gateway, Scope Guardian, Model Center a chat UI mají dílčí implementační základy. Bounty Document Intelligence je zatím specifikace; downloader, parser, vault, signer, change monitor a jejich integrace nejsou hotové. Chybí také produkční egress enforcement, izolované workery a nezávislé bezpečnostní review. Projekt není schválen pro autonomní bounty provoz.
