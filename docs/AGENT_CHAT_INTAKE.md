# Agent Chat Intake

## Cíl

Chat Intake je jednotný vstupní bod pro zadání bezpečnostního úkolu přirozeným jazykem. Umí předběžně rozpoznat URL, domény, IP adresy a lokální cesty.

## Bezpečnostní chování

- Intake pouze klasifikuje cíle. Nespouští skenery, síťové požadavky ani modelové tool calls.
- URL a domény vyžadují existující explicitní autorizovaný scope.
- IP adresa vyžaduje samostatný IP scope a egress policy; současný ScopeGuardian podporuje pouze domény.
- Lokální cesta musí být následně předána aplikací přes bezpečný file picker nebo upload. Backend nesmí slepě otevřít libovolnou cestu dodanou v chatu.
- Přílohy se mají zpracovávat jako nedůvěryhodný vstup v izolovaném workeru.
- Žádné seed fráze, privátní klíče, wallet secrets ani podepisování transakcí.

## Další fáze

Navázat intake na scope grant, plánování, container runtime, evidence a report pipeline. Teprve po autorizaci a výběru schváleného profilu smí runtime spustit konkrétní nástroje.
