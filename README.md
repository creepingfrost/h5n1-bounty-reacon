# H5N1 Bounty Recon

Osobní, self-hosted výzkumná platforma pro autorizovaný bug bounty a bezpečnostní výzkum.

> Stav: první implementační základy Model Centeru, chatového UI a Tool Gateway. Bounty Document Intelligence je zatím specifikace, nikoliv hotový ingest/authorization modul. Agent ani 3D companion zatím nejsou dokončené. Probe Engine nyní obsahuje deterministickou analýzu šesti typů dodaných observací; aktivní síťové sondy a centrální integrace zůstávají další prací.

## Principy
- Authorization first: aktivní testování pouze v ověřeném scope.
- LLM plánuje; deterministický Scope Guardian rozhoduje o oprávnění.
- LLM nikdy nedostává přímý shell ani libovolné executable.
- Originální bounty dokumenty jsou archivovány a verzovány.
- Každé aktivní pravidlo musí mít dohledatelný zdroj a schválený snapshot.
- Evidence over claims: reporty vycházejí ze skutečných událostí workerů.
- Fail closed: při selhání autorizace, egress nebo auditu se aktivní práce zastaví.
- Local-first: Windows PC je hostitel, Android je ovládací a monitorovací klient.
- Nástroje vybíráme podle funkčnosti a přínosu, nikoli popularity.

## Dokumentace
- [Plán vývoje](docs/ROADMAP.md)
- [Arzenál](docs/ARSENAL.md)
- [Architektura](docs/ARCHITECTURE.md)
- [Bezpečnostní model](docs/SECURITY_MODEL.md)
- [Tool Gateway a Scope Guardian](docs/TOOL_GATEWAY.md)
- [Probe Engine](docs/PROBE_ENGINE.md)
- [Bounty Document Intelligence & Policy Vault](docs/BOUNTY_DOCUMENT_INTELLIGENCE.md)
- [Rozhodnutí a otevřené otázky](docs/DECISIONS.md)
- [Model Center](docs/MODEL_CENTER.md)
- [3D Companion](docs/COMPANION.md)

## Cíl MVP
1. Bezpečné lokální spuštění na Windows.
2. Interní identita a párování Android zařízení.
3. Načtení a archivace bounty pravidel včetně verzí.
4. Extrakce pravidel s proveniencí a ručním schválením nejasností.
5. Podepsaný scope snapshot a deterministická autorizace každé aktivní operace.
6. Externí nástroje přes jednotné adaptéry.
7. Evidence, nezávislá validace a report s reprodukovatelnými důkazy.
8. Auditovatelná session, backendový deadline a nouzový STOP.

H5N1 Bounty Recon není neomezený scanner libovolných cílů a negarantuje příjem z bounty.
