# Tool Gateway a Scope Guardian

## Záměr
LLM nikdy nespouští shell a nesestavuje libovolné příkazy. Žádá o typovanou schopnost z katalogu. Tool Gateway ověří autorizaci, nástroj, vstupy, timeout a audit; teprve poté volá konkrétní adapter.

## Implementovaný základ
- Validovaný lokální katalog nástrojů.
- Typované kontrakty požadavku, scope grantu a výsledku.
- Scope Guardian: exact domény, přesný wildcard formát `*.example.com`, expirace, allowlist nástrojů, URL validace, DNS kontrola a blokace ne-veřejných IP.
- Hash-chain JSONL audit s kontrolou integrity při startu.
- Auditní append používá `flush` + `fsync`; po chybě zápisu se instance auditu uzamkne.
- Executor bez shellu, s fixním executable a omezeným adapterem pro HTTPS metadata probe.
- Linux process group, dočasný pracovní adresář, omezené prostředí procesu, timeout a limit výstupu 256 KiB pro stdout i stderr.
- Při timeoutu/rušení se ukončuje process group, včetně potomků, kteří by mohli držet pipe otevřenou.
- Výchozí nástroje jsou vypnuté. Katalog není automatické schválení nástroje.

## Bezpečnostní omezení — zatím neprodukční
Tato implementace je vývojový základ, nikoli produkční sandbox ani síťová bezpečnostní hranice:
- DNS kontrola před spuštěním neodstraňuje DNS rebinding/TOCTOU. Produkční worker musí mít egress firewall/proxy, která kontroluje skutečně navázané cílové IP a každý redirect.
- Grant je nyní injektovaný do procesu; není podepisovaný ani načítaný z perzistentního authorization store.
- Dočasný pracovní adresář není OS sandbox. Chybí namespace/container/VM izolace, seccomp/AppArmor, read-only filesystem, cgroups CPU/RAM/PID limity a síťová policy.
- Process group kill není náhrada za cgroups nebo kontejnerový supervisor.
- Adapter zatím podporuje pouze úzký HTTPS metadata probe. Ostatní nástroje odmítne.
- Hash chain je detekční mechanismus. Není podepsaný, nechrání před útočníkem s možností přepsat celý soubor a implementace předpokládá jediný zapisující proces. Pro více worker procesů je nutný centrální audit service nebo transakční store.
- Výstupy mají limit velikosti, ale nejsou zatím redigovány od tajemství.
- Tool version a checksum musí být připnuté před povolením nástroje.

## Pravidla pro další adaptéry
1. Žádné shell stringy ani `shell=True`.
2. Executable pouze z připnutého a ověřeného umístění.
3. Argument builder je vlastní pro každý nástroj a má allowlist parametrů.
4. Žádný libovolný target; vždy Scope Guardian.
5. Ověřit všechny redirecty, DNS odpovědi a výsledné IP na egress vrstvě.
6. Timeout, CPU/RAM/PID limity a spolehlivé ukončení celého worker cgroup.
7. Strukturované výstupy a schema validation.
8. Write-ahead audit před spuštěním a výsledek po dokončení.
9. Fail-closed při chybě auditu, scope nebo policy.
10. Každý adapter má unit, integration a negative tests.
11. Výstupy jsou nedůvěryhodná data; nesmí přepisovat instrukce LLM.
12. Nástroje nesmí dostat secrets, které pro danou úlohu nepotřebují.

## Testy
Testy pokrývají explicitní scope, wildcard hranice, privátní/mixed DNS odpovědi, expiraci, nepovolený nástroj, URL edge cases, poškozený audit a souběžné appendy v rámci jedné instance. Testy zatím nebyly v tomto prostředí spuštěny; výsledek musí potvrdit CI.

## Stav
Prototyp není povolen pro bounty provoz, dokud nejsou hotové egress enforcement, izolované workery, podepsané granty, secret redaction, integrační testy a nezávislé bezpečnostní review.
