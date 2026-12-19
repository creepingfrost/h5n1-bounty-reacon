# H5N1 Bounty Recon — rozhodnutí a otevřené otázky

Tento dokument zachycuje směr po konzultaci. Návrhy nejsou automaticky implementované.

## Rozhodnutí

### D-001 — Osobní výzkumný projekt
H5N1 Bounty Recon je osobní interní projekt pro autorizovaný bug bounty výzkum, nikoli plánovaný komerční SaaS.

### D-002 — PC jako hlavní hostitel
Windows PC vlastní data, modely, session, klíče a workery. Android je klient.

### D-003 — Přirozený jazyk jako primární UX
Úkoly se zadávají chatem. PowerShell slouží pro instalaci, diagnostiku a servis.

### D-004 — Lokální a vzdálený přístup
Lokální provoz přes localhost/LAN. Vzdálený přístup přes VPN, nikoli veřejně otevřený API port.

### D-005 — Externí a vlastní arzenál
Cílem je více než 50 externích kandidátů a samostatná sada vlastních modulů. Počet není metrika kvality.

### D-006 — LLM není autorizační vrstva
LLM plánuje a interpretuje. Scope Guardian, Tool Gateway a egress policy vynucují oprávnění.

### D-007 — Evidence-first
Události pocházejí z workerů. Nález bez reprodukovatelného důkazu zůstává hypotézou.

### D-008 — Fail closed
Selhání bezpečnostní nebo auditní komponenty blokuje další aktivní práci.

### D-009 — Interní identita
Interní účty nevyžadují e-mail ani telefon. Registrace sama neuděluje oprávnění k cíli.

## Otevřené otázky
1. Zůstane systém single-owner, nebo má datový model od začátku podporovat další interní výzkumníky?
2. Android: Kotlin nebo React Native?
3. Worker: WSL2, Docker Desktop, nebo samostatná Linux VM?
4. Které lokální modely zvládnou plánování a strukturované tool calls na dostupném hardwaru?
5. SQLite pro MVP a PostgreSQL až při potřebě více souběžných uživatelů?
6. LangGraph versus vlastní stavový orchestrátor?
7. Tailscale versus WireGuard?
8. Které licence jsou přijatelné pro osobní použití a případné budoucí zveřejnění?
9. Které bounty platformy budou podporované v první verzi?

## Zásady změn
- Změna bezpečnostního modelu vyžaduje samostatné rozhodnutí a test.
- Přidání nástroje neznamená jeho automatické povolení.
- Změna scope během session vyžaduje novou autorizaci.
- Nevratné operace vyžadují explicitní souhlas.
- Každé architektonické rozhodnutí má mít důvod, důsledky a datum revize.