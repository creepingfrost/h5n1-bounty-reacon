# RabbitHollow — plán vývoje

**Verze:** 0.6 · **Stav:** chat UI, Model Center foundation, Tool Gateway prototype a specifikace Bounty Document Intelligence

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

## Fáze 2 — Bounty Document Intelligence a Scope Guardian
- [x] Architektonická specifikace Document Collector, Parser, Policy Extractor a Vault.
- [x] Data model originálních dokumentů, extrahovaných pravidel a podepsaných snapshotů.
- [x] Zdrojová provenience každého pravidla a conflict handling.
- [x] Change monitoring a revokace zastaralých autorizací — specifikace.
- [ ] Program connectors a bezpečný ingest HTML/PDF/příloh.
- [ ] Neměnné lokální úložiště originálů a SQLite metadata index.
- [ ] Parser workers s limity a bez vykonávání obsahu.
- [ ] Extrakce pravidel a deterministická validace.
- [ ] Human review UI pro nejasná pravidla.
- [ ] Podepisování snapshotů a revokace grantů.
- [ ] Napojení Scope Guardianu a egress proxy.
**Výstup:** každá aktivní operace je doložitelná na originální verzi pravidel.

## Fáze 3 — Tool Gateway a první externí arzenál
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

## Fáze 4 — vlastní RabbitHollow Intelligence
1. RH-001 Scope Guardian
2. RH-002 Bounty Intelligence
3. RH-003 Asset Graph
4. RH-004 Recon Fusion
5. RH-005 Endpoint Intelligence
6. RH-006 JS Intelligence
7. RH-007 API Behavior Mapper
8. RH-008 AuthZ Researcher
9. RH-009 Vulnerability Correlator
10. RH-010 Finding Validator
11. RH-011 False Positive Filter
12. RH-012 Evidence Collector
13. RH-013 Attack Path Analyzer
14. RH-014 Research Memory
15. RH-015 Report Intelligence
16. RH-016 Session Watchdog
17. RH-025 Program Connector
18. RH-026 Document Collector
19. RH-027 Document Parser
20. RH-028 Policy Extraction Engine
21. RH-029 Document Vault
22. RH-030 Policy Evidence Resolver
23. RH-031 Policy Conflict Resolver
24. RH-032 Policy Version Manager
25. RH-033 Scope Change Monitor
26. RH-034 Authorization Snapshot Manager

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
- [x] Bezpečné stahování do staging adresáře.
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
- Ověřená pravidla a podepsaný scope snapshot.
- Každé aktivní pravidlo má provenienci k originálu.
- Změna pravidel pozastaví dotčené operace a zneplatní staré granty.
- Egress enforcement ve worker síti; DNS pre-check nestačí.
- Všechny aktivní operace přes Tool Gateway.
- Každá operace má write-ahead audit.
- STOP a deadline skutečně ukončují worker procesy.
- Evidence obsahuje původní výstupy a provenance.
- Report rozlišuje hypotézu a potvrzený nález.
- Pilot začíná s ručním schválením plánu a citlivých operací.

## Rizika
Extrahované pravidlo není samo o sobě autorizace. Nejednoznačnost, rozpor nebo zastaralý snapshot znamená blokaci dotčených operací. Licence a aktuální stav nástrojů musí být ověřeny před přijetím. Lokální model nemusí zvládnout složité plánování bez deterministických komponent. Výdělek z bounty není garantovaný.
