# Tool Gateway a Scope Guardian

## Záměr
LLM nikdy nespouští shell a nesestavuje libovolné příkazy. Žádá o typovanou schopnost z katalogu. Tool Gateway ověří autorizaci, nástroj, vstupy, timeout a audit; teprve poté volá konkrétní adapter.

## První implementační řez
- Validovaný lokální katalog nástrojů.
- Typované kontrakty požadavku, scope grantu a výsledku.
- Scope Guardian: explicitní exact/wildcard domény, povolené tool IDs, expirace, DNS kontrola a blokace ne-veřejných IP.
- Hash-chain JSONL audit s kontrolou integrity při startu.
- Executor bez shellu, s fixním executable a omezeným adapterem pro HTTP metadata probe.
- Výchozí nástroje jsou vypnuté. Katalog není automatické schválení nástroje.

## Kritické omezení
Tato implementace je vývojový základ, nikoli produkční síťová bezpečnostní hranice:
- DNS kontrola před spuštěním neodstraňuje DNS rebinding/TOCTOU; produkční worker musí mít egress firewall/proxy, který kontroluje skutečně navázané cílové IP a redirecty.
- Grant je nyní injektovaný do procesu; není ještě podepisovaný ani načítaný z perzistentního authorization store.
- Není implementována izolace procesu/kontejneru, resource quotas ani Windows worker.
- První adapter je záměrně úzký; ostatní nástroje odmítne.
- Hash chain je detekční mechanismus, ne kryptografický podpis ani ochrana proti lokálnímu útočníkovi, který může přepsat celý soubor.
- Výstupy jsou omezené délkou, ale nejsou zatím redigovány od tajemství.

## Pravidla pro další adaptéry
1. Žádné shell=True ani shell string.
2. Executable pouze z připnutého a ověřeného umístění.
3. Argument builder je vlastní pro každý nástroj a má allowlist parametrů.
4. Žádný libovolný target; vždy Scope Guardian.
5. Ověřit všechny redirecty, DNS odpovědi a výsledné IP na egress vrstvě.
6. Timeout, CPU/RAM/process limit a spolehlivé ukončení procesu.
7. Strukturované výstupy a schema validation.
8. Audit před spuštěním i po dokončení.
9. Fail-closed při chybě auditu, scope nebo policy.
10. Každý adapter má unit, integration a negative tests.

## Stav
Prototyp není povolen pro bounty provoz, dokud nejsou hotové egress enforcement, izolované workery, podepsané granty, secret redaction, integrační testy a bezpečnostní review.
