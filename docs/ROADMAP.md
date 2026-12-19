# H5N1 Bounty Recon — plán vývoje

**Verze:** 0.6 · **Stav:** chat UI, Model Center, Tool Center a první Bounty Document Vault

## Produktový cíl
Uživatel zadá bounty program přirozeným jazykem. Systém načte pravidla, ověří scope, navrhne plán, provede povolený výzkum, zaznamená skutečné aktivity a vytvoří report s důkazy. Běžné ovládání probíhá přes chat, nikoli terminál.

## Fáze 0 — specifikace a výběr nástrojů
- [ ] Ověřit repozitáře, licence, release, závislosti a schopnosti kandidátů.
- [ ] Deduplikovat katalog a oddělit nástroje od pouhých schopností.
- [ ] Arsenal Registry s verzemi, checksums a capability metadata.
- [ ] Připravit laboratorní benchmarky pro web, API, fuzzing a source-code analýzu.
- [ ] Otestovat lokální modely a jejich strukturované tool calling.

## Fáze 1 — host a provozní základ
- [ ] PowerShell 7 launcher: install, start, open, status, stop, doctor.
- [x] Základ React/TypeScript/Vite chat UI.
- [ ] Lokální API napojené na UI.
- [ ] Interní identita bez e-mailu a telefonu; Argon2id.
- [ ] QR pairing zařízení a možnost revoke.
- [ ] Session manager, watchdog a backendový deadline.
- [ ] Append-only audit a hash chain.
- [ ] Emergency STOP s potvrzením hostitele.

## Fáze 2 — Bounty Intelligence a Scope Guardian
- [x] Typovaný scope grant s expirací, snapshot hashem a allowlistem nástrojů.
- [x] Exact domény a striktní wildcard formát.
- [x] DNS pre-check a blokace privátních/neveřejných IP odpovědí.
- [x] Lokální Bounty Document Vault: originální bajty, SHA-256, metadata a API ingestu.
- [ ] Bezpečný oficiální URL collector s egress kontrolou, redirect/DNS ochranou a limity.
- [ ] Parser HTML/PDF s přesnou proveniencí a izolovaným workerem.
- [ ] Import programu a extrakce scope, exclusions, technik a limitů.
- [ ] Policy draft/review workflow, conflict resolver a podepsané neměnné snapshoty.
- [ ] Podepsané krátkodobé autorizace svázané s programem a session.
- [ ] Ochrana proti DNS rebinding/TOCTOU v egress proxy.
- [ ] Kontrola každé operace a redirectu na síťové hranici.
**Poznámka:** DNS pre-check není egress firewall a sám o sobě neautorizuje produkční bounty testování.

## Fáze 3 — Tool Gateway a první externí arzenál
- [x] Tool Center: verzovaný katalog, GitHub Release asset pinning, SHA-256 ověření, staging a bezpečná extrakce — implementační základ.
- [ ] Integrační testy instalace na Windows a Linux CI.
- [ ] Podpisová verifikace, SBOM a bezpečné odinstalování/aktualizace.
- [ ] Funkční smoke test jednotlivých binárek; instalace zatím neznamená READY.

- [x] Lokální Tool Registry a validované manifesty.
- [x] Typovaný požadavek a výsledek nástroje.
- [x] Subprocess bez shellu a bez caller-supplied executable.
- [x] Úzký HTTPS metadata adapter; ostatní nástroje zůstávají vypnuté.
- [x] Write-ahead hash-chain audit s fsync a fail-stop při chybě zápisu.
- [x] Linux process group, timeout, dočasný pracovní adresář a omezení stdout/stderr.
- [x] Negativní testy scope a integrity auditu včetně souběžných appendů jedné instance.
- [ ] CI musí potvrdit úspěšný běh testů.
- [ ] Ověřit a připnout konkrétní release a checksum každého nástroje.
- [ ] Dokončit adaptery pro Subfinder, Amass, dnsx, httpx, Katana, Nmap, Nuclei, OWASP ZAP, ffuf, Gitleaks, Semgrep/OpenGrep a Schemathesis.
- [ ] Skutečná VM/kontejner izolace, cgroups, read-only filesystem a egress enforcement.
- [ ] Centrální audit pro více procesů, secret redaction a normalizace výsledků.

## Fáze 4 — vlastní H5N1 Bounty Recon Intelligence
1. H5N1-001 Scope Guardian
2. H5N1-002 Bounty Intelligence
3. H5N1-003 Asset Graph
4. H5N1-004 Recon Fusion
5. H5N1-005 Endpoint Intelligence
6. H5N1-006 JS Intelligence
7. H5N1-007 API Behavior Mapper
8. H5N1-008 AuthZ Researcher
9. H5N1-009 Vulnerability Correlator
10. H5N1-010 Finding Validator
11. H5N1-011 False Positive Filter
12. H5N1-012 Evidence Collector
13. H5N1-013 Attack Path Analyzer
14. H5N1-014 Research Memory
15. H5N1-015 Report Intelligence
16. H5N1-016 Session Watchdog

## Fáze 5 — orchestrátor a autonomní výzkum
- [ ] Chat → typovaný plán → policy check → Tool Gateway.
- [ ] Model tool calling pouze přes registrované capabilities.
- [ ] Stav a rozhodnutí ukládat průběžně.
- [ ] Každý výsledek propojit s důkazy.
- [ ] Neověřené výsledky označovat jako hypotézy.
- [ ] Bezpečně přerušit práci při STOP, expiraci nebo porušení policy.

## Fáze 6 — Android klient
- [ ] Párování a správa zařízení.
- [ ] Chat a stav PC/session.
- [ ] Live feed skutečných tool call událostí.
- [ ] Cíl, nástroj, operace, výsledek a zbývající čas.
- [ ] Notifikace, evidence a STOP acknowledgement.
- [ ] Při nedostupném hostiteli zobrazit STOP jako nepotvrzený.

## Fáze 7 — LAN, offline a vzdálený režim
- [ ] LAN provoz bez internetu.
- [ ] Lokální modely a databáze.
- [ ] Vzdálený přístup přes Tailscale nebo WireGuard.
- [ ] Žádné veřejně vystavené API porty.

## Fáze 8 — rozšířený arzenál a benchmarky
Mobile: MobSF, JADX, apktool, Frida. Binary: Ghidra, Rizin, angr. CTI: MISP, OpenCTI, YARA, Sigma. Cloud: Prowler, Trivy, Grype, Kubescape. Fuzzing: AFL++, LibAFL, Honggfuzz, boofuzz. AI security: garak, PyRIT, promptfoo.

## Fáze 9 — Model Center
- [x] Lokální katalog modelů a validace manifestu.
- [x] Bezpečné stažení do staging adresáře.
- [x] Kontrola SHA-256 pro definované artefakty.
- [x] API katalogu, instalace a základní diagnostiky.
- [x] Základní testy instalačního workflow.
- [ ] GPU/VRAM a RAM profilování.
- [ ] Runtime manager a LoRA adapter loading.
- [ ] Inference smoke test a benchmarkovací sada.
- [ ] Model Doctor s allowlistem bezpečných oprav a rollbackem.
- [ ] UI karta s průběhem instalace a skutečným stavem modelu.
- [ ] Model Router a směrování úloh podle ověřených schopností.

## Fáze 10 — 3D Companion
- [x] Chat UI layout a Three.js runtime foundation.
- [x] Kontrakt stavů agenta a mapování událostí na animace.
- [x] GLB loader, AnimationMixer a přechody animací.
- [x] Explicitní chybový stav bez falešné náhradní postavy.
- [x] Art direction a specifikace produkčního assetu.
- [ ] Vytvořit high-quality stylized 3D character podle spritesheetu.
- [ ] Retopology, UV, PBR materiály a rig těla/obličeje/uší/pláště.
- [ ] Animace a napojení na reálné backend eventy.
- [ ] Ověřit desktop i Android výkon.

## Kritéria pro první bounty pilot
- Ověřená pravidla a podepsaný scope grant.
- Egress enforcement ve worker síti; DNS pre-check nestačí.
- Všechny aktivní operace přes Tool Gateway.
- Každá operace má write-ahead audit.
- STOP a deadline skutečně ukončují worker procesy.
- Evidence obsahuje původní výstupy a provenance.
- Report rozlišuje hypotézu a potvrzený nález.
- Pilot začíná s ručním schválením plánu a citlivých operací.

## Rizika
Licence a aktuální stav nástrojů musí být ověřeny před přijetím. Bounty programy mohou zakazovat automatizaci či konkrétní techniky. Lokální model nemusí zvládnout složité plánování bez deterministických komponent. Výdělek z bounty není garantovaný.
