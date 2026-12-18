# RabbitHollow

Osobní, self-hosted výzkumná platforma pro autorizovaný bug bounty a bezpečnostní výzkum.

> Stav: architektura a první prototypy. Bounty Document Intelligence je zatím specifikace, nikoliv hotový ingest/authorization modul.

## Principy
- Authorization first: aktivní testování pouze v ověřeném scope.
- LLM plánuje; deterministický Scope Guardian rozhoduje o oprávnění.
- Originální bounty dokumenty jsou archivovány a verzovány.
- Každé aktivní pravidlo musí mít dohledatelný zdroj a schválený snapshot.
- Evidence over claims: reporty vycházejí ze skutečných událostí workerů.
- Fail closed: při selhání autorizace, egress nebo auditu se aktivní práce zastaví.
- Local-first: Windows PC je hostitel, Android je ovládací a monitorovací klient.

## Dokumentace
- [Plán vývoje](docs/ROADMAP.md)
- [Arzenál](docs/ARSENAL.md)
- [Architektura](docs/ARCHITECTURE.md)
- [Bezpečnostní model](docs/SECURITY_MODEL.md)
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

RabbitHollow není neomezený scanner libovolných cílů a negarantuje příjem z bounty.
