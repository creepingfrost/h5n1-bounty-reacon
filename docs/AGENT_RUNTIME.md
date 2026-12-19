# Agent Runtime

Agent Runtime je první skutečná orchestrace RabbitHollow. Odděluje návrh modelu od vykonání nástrojů.

## Implementováno

- Asynchronní ModelAdapter kontrakt a Ollama adapter přes lokální HTTP API.
- Striktní Pydantic schémata pro plán a jednotlivé kroky; neznámá pole jsou odmítnuta.
- Omezení plánu na 12 kroků (konfigurovatelný limit 1–12).
- Model nedostává shell, subprocess, executable ani přímý handle na Tool Gateway.
- Každý krok je převeden na ToolRequest a musí projít existujícím ToolGateway a ScopeGuardian.
- Běhy mají stav, výsledky a sekvenční události.
- Události se zapisují do hash-chain auditu před zveřejněním.
- STOP ruší právě běžící task nástroje; Tool Gateway při cancellation ukončuje process group.
- HTTP API podporuje založení běhu na pozadí, stav, STOP a SSE event stream.

## Integrace

create_app(..., agent_runtime=runtime) připojí /api/agent router. Runtime je záměrně opt-in: host aplikace musí dodat model adapter, Tool Gateway a explicitní mapu scope grantů. Výchozí aplikace nevytváří automatické ani implicitní autorizace.

```python
from pathlib import Path
from rabbithollow.agent_runtime.runtime import AgentRuntime
from rabbithollow.agent_runtime.providers import OllamaAdapter
from rabbithollow.tooling.audit import HashChainAudit
from rabbithollow.tooling.gateway import ToolGateway
from rabbithollow.tooling.registry import ToolRegistry
from rabbithollow.tooling.scope_guardian import ScopeGuardian

registry = ToolRegistry(Path('config/tools.json'))
audit = HashChainAudit(Path.home() / '.rabbithollow' / 'audit.jsonl')
gateway = ToolGateway(registry, ScopeGuardian(), audit, grants)
runtime = AgentRuntime(OllamaAdapter(), gateway, grants)
```

Ollama proměnné prostředí: RH_OLLAMA_URL (výchozí http://127.0.0.1:11434) a RH_AGENT_MODEL (povinný název modelu).

## API

- POST /api/agent/runs – vytvoří běh a vrátí jeho ID; tělo: session_id, objective.
- GET /api/agent/runs/{run_id} – stav, události a výsledky.
- GET /api/agent/runs/{run_id}/events – SSE stream událostí.
- POST /api/agent/runs/{run_id}/stop – požádá o zastavení a zruší aktivní tool task.

## Limity – zatím to není hotový autonomní pentester

- Granty jsou předávány runtime jako in-memory objekty. Neexistuje podepisování grantů ani autorizační služba.
- API router je opt-in, ale globální Control Plane zatím nemá autentizaci; před vystavením mimo důvěryhodný localhost musí být doplněna autentizace a autorizace.
- Běhy i SSE události jsou v paměti; restart procesu je ztratí. Auditní záznamy zůstávají v hash-chain souboru.
- Model inference má konfigurovatelný timeout (1–600 sekund) a STOP ruší i právě probíhající modelový požadavek.
- Jeden modelový návrh se vykoná jako omezený plán; není implementováno iterativní plánování na základě výsledků, evidence validation ani report generation.
- Tool Gateway stále vyžaduje samostatné egress enforcement. DNS pre-check sám o sobě neřeší DNS rebinding/TOCTOU.
- STOP ruší aktivní asyncio task a spoléhá na ukončení procesu v Tool Gateway; distribuované cancellation není implementováno.
- Výchozí katalog má httpx-probe vypnutý. Agent nemůže spustit nástroj, dokud není bezpečně nainstalován, připnut a explicitně povolen.

## Bezpečnostní invarianty

1. Model smí pouze navrhnout typovaný krok.
2. Runtime nesmí obejít Tool Gateway.
3. Tool Gateway zůstává jediným místem spuštění externího nástroje.
4. Neexistující grant, zakázaný nástroj, nevalidní parametr nebo selhání auditu znamená odmítnutí.
5. Nález se nesmí označit jako potvrzený jen na základě textu modelu; tato vrstva zatím žádné findings nevytváří.

## Evidence a nálezy

Modul `rabbithollow.agent_runtime.evidence` přidává content-addressed úložiště přesných bajtů (`EvidenceStore`) a konzervativní posouzení kandidátních nálezů (`FindingValidator`). Identifikátor důkazu je SHA-256 obsahu; duplicitní obsah se deduplikuje a změněné bajty neprojdou kontrolou integrity. `FindingCandidate` musí odkazovat alespoň na jeden důkaz. Výsledek s integritně ověřeným důkazem má vždy stav `needs_review`, nikdy automaticky `confirmed`: kryptografická integrita dokládá nezměněnost artefaktu, nikoli pravdivost interpretace ani bezpečnostní dopad.
