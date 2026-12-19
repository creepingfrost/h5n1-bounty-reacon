# H5N1 Bounty Recon — bezpečnostní model

## Základní pravidlo
Autentizace uživatele není autorizace cíle. Přihlášený uživatel může používat systém, ale aktivní testování konkrétního cíle vyžaduje ověřené oprávnění, konkrétní scope a povolenou techniku.

## Bounty Authorization Chain
1. Přijmout URL programu a ověřit identitu zdroje.
2. Načíst pravidla.
3. Extrahovat scope, exclusions, povolené techniky, limity a expiraci.
4. Uložit zdroj, timestamp, verzi a hash snapshotu.
5. Nejednoznačné podmínky předat k ručnímu potvrzení.
6. Vydat krátkodobou session autorizaci.
7. Před každou operací ověřit cíl, techniku, limit a expiraci.
8. Vynutit síťové omezení na workeru.
9. Zaznamenat rozhodnutí i výsledek.

Neověřitelné oprávnění znamená passive-only nebo neaktivní režim. Žádné aktivní testování na základě odhadu LLM.

## Session authorization
Autorizace je vázána na program ID, hash scope snapshotu, povolené cíle a operace, rate limity, dobu session, user/device/session ID, policy version a expiraci. Token je podepsaný a krátkodobý.

## Scope enforcement
Kontrolovat normalizaci hostname a IDN, wildcard pravidla, DNS A/AAAA/CNAME, redirecty, cílovou IP, port, protokol, tool, operaci, rate limit a expiraci. Ochrana počítá s DNS rebindingem, redirectem mimo scope, shared hostingem a nejednoznačnými rozsahy.

LLM prompt není bezpečnostní kontrola. Rozhodnutí dělá deterministický Scope Guardian a egress policy.

## Zakázané a omezené operace
Výchozí politika zakazuje DoS, destruktivní testy, persistence, neautorizované změny, přístup k cizím účtům, exfiltraci, obcházení scope, libovolný shell a takeover. Nástroje jako SQLmap, Nmap a Nuclei se používají pouze přes profily s explicitně povolenými operacemi. Instalace nástroje neznamená povolení všech jeho funkcí.

## Tool Gateway
LLM nesmí volat shell přímo. Adapter definuje typované vstupy, povolené operace, validaci parametrů, timeout, resource limity, scope check, síťový profil, normalizovaný výstup a audit. MCP je integrační protokol, nikoli bezpečnostní hranice.

## Egress a izolace
Workeři jsou oddělení od hostitele. Outbound síť je default-deny. Povolené cíle vycházejí z platné session autorizace. Každé spojení znovu kontroluje cílovou IP a hostname. Interní a metadata adresy jsou blokovány mimo explicitně povolenou laboratoř.

## Prompt injection
Bounty weby, cílové aplikace, HTTP odpovědi, JavaScript, dokumentace a výstupy nástrojů jsou nedůvěryhodná data. Nemohou měnit instrukce, scope, oprávnění ani policy.

## Audit a evidence
Každá událost obsahuje event ID, timestamp, user/device/session, program a scope hash, tool a adapter verzi, cíl, operaci, redigované parametry, authorization decision, výsledek a reference na důkazy. Audit je append-only a tamper-evident. Citlivé hodnoty se redigují. Text LLM není důkaz.

## STOP a deadline
STOP zpracovává Tool Gateway/worker manager. Backend vrací explicitní acknowledgement. Bez něj klient ukáže nepotvrzený stav. Deadline je vynucen na serveru. Po expiraci se odmítají nové operace a běžící práce se bezpečně přeruší.

## Fail closed
Při selhání Scope Guardian, policy store, egress enforcement, audit store, session manageru nebo integrity workeru se aktivní testování zastaví.

## Bezpečnostní testy před MVP
- wildcard scope a IDN normalizace;
- redirect mimo scope;
- DNS rebinding a CNAME změny;
- IPv4/IPv6 a nestandardní zápisy;
- blokování loopback/private/link-local/metadata;
- prompt injection v HTTP odpovědi;
- pokus o zakázané parametry nástroje;
- expirace session během běhu;
- ztráta audit store;
- ztráta spojení Android klienta;
- STOP při běžícím workeru;
- ověření, že worker neobejde gateway.