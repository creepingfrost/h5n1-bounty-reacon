# Tool Center — instalace lokálních nástrojů

## Účel
Tool Center odděluje stažení a ověření binárních nástrojů od jejich povolení v Tool Gateway. Instalace nikdy automaticky nezapíná nástroj ani nespouští stažený obsah.

## První katalog
- **JADX 1.5.7** — statická analýza Android APK/DEX; Windows balíček obsahuje JRE, Linux balíček vyžaduje kompatibilní Javu.
- **Apktool 3.0.3** — ověřený JAR pro dekódování APK; vyžaduje samostatnou Javu. Aktuální implementace ukládá JAR jako datový artefakt, nevytváří wrapper.
- **Gitleaks 8.30.1** — lokální kontrola repozitářů a souborů na tajemství.

Všechny tři položky jsou určeny pro lokální analýzu. Nejde o aktivní skenery cílových systémů. Nástroje zůstávají vypnuté pro Tool Gateway.

## Bezpečnostní model
1. Manifest je lokální a připíná konkrétní repository, tag, asset a executable.
2. Uživatel musí výslovně potvrdit licenci.
3. Instalátor čte metadata přes GitHub Releases API pro přesný tag.
4. Asset musí mít SHA-256 digest publikovaný přímo v GitHub release metadata.
5. Stahování má timeout a maximální velikost; přesměrování jsou omezená na GitHub asset hostitele.
6. SHA-256 se ověřuje před extrakcí.
7. ZIP/TAR extrakce odmítá traversal, symlinky, hardlinky a speciální soubory; hlídá počet položek a celkovou velikost.
8. Instalace probíhá ve staging adresáři a následně atomicky přechází do verzovaného adresáře.
9. Instalátor nikdy nespouští binární soubor, skript, JAR ani instalační hook.
10. Instalace neuděluje oprávnění k použití v Tool Gateway.

## API
- `GET /api/tools` — katalog a lokální stav instalace.
- `POST /api/tools/install` — instalace vybraného katalogového nástroje; vyžaduje `accept_license: true`.

Adresář lze změnit proměnnou `RH_TOOLS_DIR`, katalog `RH_TOOL_INSTALL_REGISTRY`.

## Omezení první iterace
- Pouze Windows/Linux x64 a artefakty uvedené v manifestu.
- Žádný automatický update ani odinstalace.
- Žádné automatické PATH změny, Windows registry ani system-wide instalace.
- Chybí podpisová verifikace cosign/Sigstore a SBOM policy.
- Apktool je pouze uložený JAR; Java runtime a bezpečný wrapper nejsou spravovány.
- Status installed znamená staženo a hash ověřen, nikoli funkčně otestováno.
- Tool Gateway stále nepovoluje nové nástroje.
