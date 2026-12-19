# H5N1 Bounty Recon

Osobní, self-hosted výzkumná platforma pro autorizovaný bug bounty a bezpečnostní výzkum.

> Stav: první implementační základy Model Centeru, chatového UI a Tool Gateway; agent ani 3D companion zatím nejsou dokončené.

## Principy
- Authorization first: aktivní testování pouze v ověřeném scope.
- LLM plánuje; deterministický Scope Guardian rozhoduje o oprávnění.
- LLM nikdy nedostává přímý shell ani libovolné executable.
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
- [Tool Center – instalace nástrojů](docs/TOOL_CENTER.md)
- [Model Center](docs/MODEL_CENTER.md)
- [3D Companion](docs/COMPANION.md)
- [Pocket Swarm](docs/POCKET_SWARM.md)
- [Bounty Document Vault](docs/BOUNTY_DOCUMENT_VAULT.md)
- [Rozhodnutí a otevřené otázky](docs/DECISIONS.md)

## Cíl MVP
1. Bezpečné lokální spuštění na Windows.
2. Interní identita a párování Android zařízení.
3. Import bounty programu a ověřitelný scope snapshot.
4. Deterministická autorizace každé aktivní operace.
5. Externí nástroje přes jednotné adaptéry.
6. Vlastní evidence, korelace a validace.
7. Auditovatelná session, backendový deadline a nouzový STOP.
8. Report s reprodukovatelnými důkazy.

H5N1 Bounty Recon není neomezený scanner libovolných cílů a negarantuje příjem z bounty.
