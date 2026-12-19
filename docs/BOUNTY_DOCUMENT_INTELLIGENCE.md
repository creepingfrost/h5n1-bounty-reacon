# H5N1 Bounty Recon — Bounty Document Intelligence & Policy Vault

**Stav:** implementační specifikace · **Verze:** 0.1

## Cíl

H5N1 Bounty Recon musí před aktivním testováním načíst a archivovat oficiální pravidla bounty programu, extrahovat strojově čitelnou politiku, zachovat přesnou provenienci každého pravidla a umožnit pozdější audit. LLM smí navrhovat interpretaci, ale nesmí sám udělit autorizaci.

## Zásady převzaté z průzkumu

| Projekt | Pozorovaný princip | Rozhodnutí pro H5N1 Bounty Recon |
|---|---|---|
| Pentest-AI (0xSteph) | Programový profil, exclusions před wildcard, rate limity platné i pro externí nástroje, dry-run | Převzít jako policy model a preflight; rozšířit o archivaci originálů a verze |
| Agent-Hunter | Evidenční stavy observed/suspected/confirmed/refuted/unresolved a coverage stavy | Převzít oddělení stavu důkazu a pokrytí |
| BugTraceAI-API | Bezpečný režim defaultně GET/HEAD/OPTIONS, kontraktové API discovery, důkazy před verdictem | Převzít safe default a oddělení zjištění od AI enrichment |
| Pentest Swarm | Víceúrovňová scope kontrola u tool/executor, audit, nezávislé verifikační oracles | Převzít defence-in-depth; ověřit v našem egress layer |
| Huntress | Sealed HMAC scope dokumenty, deterministická policy gateway, model nemůže zadat URL/command/scope mutation | Převzít podepsaný immutable authorization snapshot a server-side target IDs |
| Xalgorix | Sdílený budget a deadline napříč delegovanými agenty | Převzít centrální session budget, nikoli izolované limity agentů |

Poznámka: jde o návrhové vzory odvozené z veřejných README a dostupné dokumentace. Nejde o bezpečnostní audit ani potvrzení všech tvrzení autorů. Před převzetím zdrojového kódu se samostatně kontroluje licence, release, závislosti a konkrétní implementace.

## Moduly

1. **Program Connector** — konektory pro bounty platformy a veřejné programové stránky. Jen oficiální stránky a explicitně zadané přílohy.
2. **Document Collector** — načte HTML, PDF, text a podporované přílohy; zachová originální bajty.
3. **Document Vault** — content-addressed, append-only originály a metadata.
4. **Document Parser** — extrahuje text, tabulky, odkazy, nadpisy a stránkovou/DOM lokaci.
5. **Policy Extractor** — navrhne scope, exclusions, techniky, limity, časová okna a požadavky.
6. **Policy Evidence Resolver** — ke každému poli uloží přesnou citaci/stránku/DOM fragment a confidence.
7. **Policy Conflict Resolver** — hledá rozpory mezi pravidly, FAQ, platformními podmínkami a přílohami.
8. **Human Review UI** — uživatel potvrdí nejednoznačné nebo rizikové položky.
9. **Snapshot Signer** — vydá podepsaný, neměnný authorization snapshot.
10. **Change Monitor** — znovu načte zdroje, detekuje změny a zneplatní dotčené granty.
11. **Scope Guardian Adapter** — poskytne pouze ověřené položky deterministickému enforcementu.

## Zdrojová hierarchie a konflikty

Neexistuje univerzální automatická hierarchie, která bezpečně vyřeší všechny bounty programy. Každý zdroj se zaznamená samostatně: oficiální pravidla programu, scope tabulka, policy platformy, FAQ, přílohy, oznámení změn a individuální písemná autorizace.

- Novější dokument automaticky nepřebíjí starší, pokud není jasné, že jej nahrazuje.
- Exclusion má přednost před wildcard allow.
- Nejasný asset, port, cesta, technika, rate limit nebo časové okno znamená REVIEW/BLOCK, ne odhad.
- Rozpor mezi zdroji znamená pozastavení dotčených operací.
- Platformní obecná pravidla a pravidla konkrétního programu se vyhodnocují společně.
- LLM extrakce nikdy není důkazem autorizace bez ověření proti zdroji.

## Data model

### DocumentRecord
- document_id, program_id
- source_url, canonical_url, source_type
- retrieved_at, published_at, effective_from, effective_until
- media_type, byte_size, sha256
- storage_uri, parser_name, parser_version
- original_headers, etag, last_modified
- supersedes_document_id, retrieval_status

### ExtractedPolicyRule
- rule_id, program_id, document_id
- rule_type: asset_allow | asset_deny | technique_allow | technique_deny | rate_limit | time_window | account_requirement | data_handling | disclosure | other
- normalized_value (typed)
- original_text
- source_locator (page, heading, DOM path, character offsets)
- extraction_method, model_id, model_revision
- confidence, review_status
- reviewer_id, reviewed_at, review_note

### PolicySnapshot
- snapshot_id, program_id, version
- source_document_ids, ruleset_digest
- normalized_policy
- created_at, effective_from, expires_at
- approval_state, approved_by
- signature_algorithm, signature_key_id, signature
- supersedes_snapshot_id

### PolicyChange
- change_id, old_snapshot_id, new_snapshot_id
- changed_rule_ids, affected_assets, affected_techniques
- detected_at, impact, status, acknowledgement

## Storage layout

Originály jsou neměnné a identifikované hashem. Extrahované texty, OCR výstupy a normalizovaná pravidla jsou odvozené artefakty a mají vlastní verze.

```text
data/programs/<program_id>/
  documents/original/sha256/<digest>
  documents/metadata/<document_id>.json
  extracted/<document_id>/<parser_version>.json
  policies/drafts/<draft_id>.json
  policies/snapshots/<snapshot_id>.json
  changes/<change_id>.json
  audit/
```

V MVP může být metadata/index v SQLite a originály na lokálním disku. Ukládání musí být atomické, s omezením oprávnění, šifrováním citlivých údajů a zálohováním. Nesmí se ukládat nepotřebné secrets ani session cookies z cílových aplikací.

## Bezpečný ingest

1. Získat URL pouze od uživatele nebo důvěryhodného platformního konektoru.
2. Ověřit HTTPS, redirect chain a cílové adresy; blokovat private, loopback, link-local a cloud metadata IP. Stejná egress policy platí pro downloader.
3. Povolit jen definované MIME typy a limity velikosti, počtu stran, komprese a času.
4. Nepouštět JavaScript ani makra; HTML se parsuje jako nedůvěryhodný text.
5. PDF/DOCX/XLSX se zpracují v izolovaném parser workeru s resource limity.
6. Uložit přesné originální bajty, SHA-256, response metadata a retrieval timestamp.
7. Extrakci provést bez vykonávání obsahu.
8. Výstup označit jako untrusted input; prompt injection nemůže měnit policy ani systémové instrukce.

## Policy extraction a schvalování

LLM vrací pouze kandidátní strukturu se source locator. Každé pravidlo musí být dohledatelné do originálu. Deterministický validator kontroluje syntaxi domén, CIDR, portů, cest, HTTP metod, časových oken a číselných limitů. Nevalidní nebo nepodložená pole jsou rejected.

Review stavy: draft, needs_review, approved, rejected, superseded. Aktivní scope může čerpat pouze z approved snapshotu. Ruční schválení nesmí přepsat originální dokument ani extrakční stopu.

## Enforcement contract

Tool Gateway nesmí přijmout volný text scope od LLM. Dostane server-side authorization_id a snapshot_id. Před každou operací ověří:
- podpis a platnost snapshotu;
- schválení a stav revokace;
- program/session binding;
- target ID a přesnou normalizovanou destinaci;
- allow pravidla a deny pravidla (deny má přednost);
- tool, operation, method, port, path a techniku;
- rate/concurrency budget a časové okno;
- změnový stav snapshotu.

Egress proxy/worker firewall znovu vynucuje síťové cíle na skutečném spojení. Dokumentový modul sám síťovou autorizaci neprovádí.

## Změny dokumentů

Change Monitor periodicky kontroluje oficiální zdroje podle ETag/Last-Modified a také porovnává content hash. Při změně:
1. uloží novou verzi originálu;
2. znovu extrahuje a porovná pravidla;
3. vytvoří diff s odkazy na zdroj;
4. označí dotčené autorizace jako stale;
5. pozastaví nové operace na dotčených aktivech/technikách;
6. vyžádá review a nový snapshot.

Neúspěšné načtení zdroje neznamená, že pravidla zůstávají automaticky platná. Podle stáří snapshotu a policy se aktivní práce pozastaví nebo vyžádá nové potvrzení.

## Audit

Každá akce zaznamená document_id, SHA-256, source URL, parser/model verzi, rule IDs, snapshot ID, reviewer, authorization decision, target/tool/operation a timestamp. Auditní události neobsahují raw credentials. Originály a evidence se uchovávají dle pravidel programu a nastavené retenční politiky.

## Acceptance criteria

- Originální dokument lze znovu stáhnout z vaultu a jeho hash souhlasí.
- Každé aktivní pravidlo má přesnou provenienci a schválení.
- Nejednoznačné nebo konfliktní pravidlo nemůže vytvořit aktivní scope.
- Exclusion vždy vítězí nad wildcard allow.
- Prompt injection v HTML/PDF nemůže změnit policy.
- Redirect, DNS rebinding a private IP jsou blokovány i při document ingestu.
- Nová verze dokumentu zneplatní dotčené staré autorizace.
- Každé rozhodnutí lze zpětně rekonstruovat z dokumentů, snapshotu a auditních událostí.
- Offline režim může použít pouze uložený snapshot v rámci jeho explicitní platnosti; nesmí předstírat aktuální kontrolu online pravidel.

## Inspirace a zdroje

- Pentest-AI: https://github.com/0xSteph/pentest-ai
- Agent-Hunter: https://github.com/Hunter-The-Pentester/Hunter-The-Pentester
- BugTraceAI-API: https://github.com/BugTraceAI/BugTraceAI-API
- Pentest Swarm AI: https://github.com/Armur-Ai/Pentest-Swarm-AI
- Huntress: https://github.com/CuriousAvenger/huntress
- Xalgorix: https://github.com/xalgorix/xalgorix

Tato specifikace přebírá návrhové principy, nikoli cizí zdrojový kód. Před případným kopírováním nebo přímou integrací kódu je nutná kontrola licence a kompatibility.
