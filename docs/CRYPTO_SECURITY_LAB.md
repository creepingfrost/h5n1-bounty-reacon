# Crypto Security Lab

## Cíl

Crypto Security Lab je specializovaný subsystém pro autorizovaný bezpečnostní výzkum kryptoměnových peněženek, crypto API, dApp a smart kontraktů. Katalog upřednostňuje open-source nástroje a lokální reprodukovatelné testování.

## První katalog

| Nástroj | Licence upstream projektu | Úloha |
|---|---|---|
| Slither | AGPL-3.0 | Statická analýza Solidity/Vyper |
| Echidna | AGPL-3.0 | Property-based fuzzing EVM kontraktů |
| Medusa | AGPL-3.0 | Paralelní coverage-guided fuzzing |
| Foundry | Apache-2.0 OR MIT | Build, testy, fuzzing a lokální EVM fork |
| Mythril | MIT | Symbolická analýza EVM bytecode |
| Schemathesis | MIT | Testování REST/GraphQL/gRPC API podle schémat |

Licence jsou uvedeny podle upstream repozitářů a musí se znovu ověřit při každém připnutí konkrétní verze. Licence nástroje sama o sobě nepokrývá automaticky licence všech jeho závislostí.

## Stav implementace

Aktuální změna přidává validovaný katalog a read-only API:

- GET /api/crypto-lab/tools
- GET /api/crypto-lab/tools/{tool_id}
- GET /api/crypto-lab/profiles

Položky mají stav catalog_only. Nejsou instalovatelné ani spustitelné. To je záměr: stávající Tool Center vyžaduje ověřený release asset a SHA-256 digest; Crypto Lab nesmí předstírat instalaci, dokud nebude připravený reprodukovatelný image build, pin verze/digestu a kontejnerový runtime.

## Bezpečnostní hranice

- Všechny budoucí nástroje poběží pouze v izolovaných kontejnerech.
- Smart-contract fuzzing začíná nad lokálním zdrojovým kódem nebo lokálním forkem.
- Crypto API testování vyžaduje explicitní autorizovaný scope.
- Žádné seed fráze, privátní klíče, podepisování transakcí ani pohyb prostředků.
- Žádné automatické testy proti produkčním walletům nebo burzám bez explicitního scope a schválení.
- Katalogový záznam není důkazem, že je nástroj nainstalovaný, ověřený nebo povolený.

## Další technický krok

Připravit pinned container images pro Foundry/Slither, Echidna, Medusa, Mythril a Schemathesis; ověřovat image digest a licence; následně propojit jejich omezené vstupní profily s Tool Gateway a Evidence Store.
