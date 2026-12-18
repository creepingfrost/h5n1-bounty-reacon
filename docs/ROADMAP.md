# RabbitHollow — plán vývoje

**Verze:** 0.3 · **Stav:** chat UI a 3D companion runtime foundation

## Produktový cíl
Uživatel zadá bounty program přirozeným jazykem. Systém načte pravidla, ověří scope, navrhne plán, provede povolený výzkum, zaznamená skutečné aktivity a vytvoří report s důkazy. Běžné ovládání probíhá přes chat, nikoli terminál.

## Fáze 0 — specifikace a výběr nástrojů
- [ ] Ověřit repozitáře, licence, release, závislosti a schopnosti kandidátů.
- [ ] Deduplikovat katalog a oddělit nástroje od pouhých schopností.
- [ ] Vytvořit Arsenal Registry.
- [ ] Připravit laboratorní benchmarky pro web, API, fuzzing a source-code analýzu.
- [ ] Otestovat lokální modely a jejich strukturované tool calling.
**Výstup:** schválený katalog a architektonická specifikace.

## Fáze 1 — host a provozní základ
- [ ] PowerShell 7 launcher: install, start, open, status, stop, doctor.
- [x] Základ React/TypeScript/Vite chat UI.
- [ ] Lokální API napojené na UI.
- [ ] Interní identita bez e-mailu a telefonu; Argon2id.
- [ ] QR pairing zařízení a možnost revoke.
- [ ] Session manager, watchdog a backendový deadline.
- [ ] Append-only audit a hash chain.
- [ ] Emergency STOP s potvrzením hostitele.
**Výstup:** bezpečný lokální host, identity, audit a ovládání.

## Fáze 2 — Bounty Intelligence a Scope Guardian
- [ ] Import programu a extrakce scope, exclusions, technik a limitů.
- [ ] Uložení zdroje, času, verze a hashe pravidel.
- [ ] Ruční potvrzení nejednoznačných pravidel.
- [ ] Krátkodobá autorizace svázaná s programem, scope snapshotem a session.
- [ ] Kontrola cíle a operace před každým tool callem.
- [ ] Egress enforcement ve worker síti.
**Výstup:** žádné aktivní testování bez ověřené autorizace.

## Fáze 3 — Tool Gateway a první externí arzenál
První integrační vlna: Subfinder, Amass, dnsx, httpx, Katana, Nmap, Nuclei, OWASP ZAP, ffuf, Gitleaks, Semgrep/OpenGrep, Schemathesis, SQLmap v omezeném profilu a Interactsh podle pravidel programu.

Každý adapter má typované vstupy/výstupy, pinovanou verzi, checksum, licenční manifest, timeouty, resource limity, scope enforcement a audit.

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

## Fáze 5 — orchestrátor a autonomní výzkum
- [ ] Chat → typovaný plán → policy check → Tool Gateway.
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
- [ ] Rozlišovat lokální funkce od funkcí vyžadujících internet.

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
- [ ] Idle, blink, thinking, talk, research, alert, warning, celebrate.
- [ ] Export a optimalizace GLB.
- [ ] Napojit reálné backend eventy na companion state.
- [ ] Ověřit desktop i Android výkon a animace.
**Výstup:** stabilní herní 3D postava integrovaná do LLM chatu.

## Kritéria dokončení MVP
- Aktivní testování nelze provést mimo autorizovaný scope.
- Každá operace má auditní záznam.
- STOP skutečně zastaví workery a vrátí potvrzení.
- Deadline je vynucen backendem.
- Report obsahuje skutečné důkazy.
- Hypotézy nejsou vydávány za potvrzené nálezy.
- Uživatel nemusí běžně ovládat systém přes terminál.
- Model se označí jako READY až po úspěšném inference testu.

## Rizika
Licence a aktuální stav nástrojů musí být ověřeny před přijetím. Bounty programy mohou zakazovat automatizaci či konkrétní techniky. Lokální model nemusí zvládnout složité plánování bez deterministických komponent. Výdělek z bounty není garantovaný.
