# Bounty Document Vault — první implementační řez

## Stav

Implementovaný základ pro příjem a neměnné lokální uložení originálních bounty dokumentů. Jde pouze o storage vrstvu; nejde o hotový Bounty Intelligence ani o autorizaci scope.

## Funkce

- Příjem dodaných bajtů přes lokální API `POST /api/bounty/documents`.
- Podporované MIME typy: HTML, text, PDF a JSON.
- Limit jednoho dokumentu: 10 MiB.
- Volitelná zdrojová URL musí být HTTPS a nesmí obsahovat credentials ani fragment.
- SHA-256 content addressing v rámci programu.
- Metadata obsahují ID dokumentu/programu, zdroj, čas příjmu, MIME typ, velikost, SHA-256 a relativní storage URI.
- Originály se ukládají create-only; existující obsah se nepřepisuje.
- Metadata jsou samostatné pro každý příjem, i když se originální obsah deduplikuje.
- Při čtení originálu se znovu kontroluje velikost a SHA-256.
- Ukládání používá dočasný soubor, fsync a hard-link create-only operaci; pokud filesystem tuto operaci nepodporuje, zápis selže bezpečně.

## API

### `POST /api/bounty/documents`

JSON body:

- `program_id`: lokální ID programu (2–64 znaků, lowercase).
- `source_url`: nepovinná HTTPS URL původu dokumentu.
- `media_type`: `text/html`, `text/plain`, `application/pdf` nebo `application/json`.
- `content_base64`: Base64 originálních bajtů.

Vrací metadata včetně `document_id` a SHA-256.

### `GET /api/bounty/documents/{program_id}/{document_id}`

Vrací metadata uloženého dokumentu. Originální bajty zůstávají v lokálním vaultu a nejsou touto routou vystaveny.

Adresář lze změnit proměnnou `RH_BOUNTY_VAULT_DIR`; výchozí cesta je `~/.rabbithollow/bounty-vault`.

## Bezpečnostní hranice a omezení

- Modul URL nestahuje. Pole `source_url` je pouze provenance metadata; žádné síťové spojení se neprovádí.
- HTML, PDF ani jiné dokumenty se nespouštějí a zatím se neparsují.
- Uložený dokument není ověřený zdroj pravidel a nevytváří scope grant.
- Žádné pravidlo není automaticky schválené; tato iterace neobsahuje policy extraction, review workflow ani podpis snapshotu.
- API předpokládá lokální host binding. Před LAN/remote použitím je nutná autentizace a autorizace.
- Produkční nasazení vyžaduje šifrování dat, retenční politiku, centrální audit a nezávislé bezpečnostní review.

## Další kroky

1. Parser worker pro HTML/PDF s limity a zachováním přesné provenience.
2. Extrakce kandidátních pravidel do draft stavu.
3. Deterministická validace a ruční schválení.
4. Neměnný policy snapshot a podpis.
5. Teprve poté napojení na Scope Guardian.
