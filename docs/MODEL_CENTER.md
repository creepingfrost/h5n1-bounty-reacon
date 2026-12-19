# H5N1 Bounty Recon — Model Center

## Cíl
Lokální správa specializovaných bezpečnostních modelů. Uživatel vybere katalogový model a spustí instalaci jedním požadavkem. Hostitel zajistí stažení, kontrolu integrity, runtime, inference testy a diagnostiku. Model nikdy nezíská přímá oprávnění k shellu ani cílové síti.

## Stav první iterace
Implementováno:
- lokální katalog s validovaným manifestem;
- pevně určený Hugging Face repository a revision;
- explicitní potvrzení licence;
- stažení do dočasného adresáře a výměna cílové instalace;
- volitelná SHA-256 kontrola artefaktů;
- provenance marker;
- API pro katalog, hardware profil, instalaci a základní diagnostiku;
- testy úspěšného stažení, chyby sítě, hash mismatch a licence.

Zatím není implementováno:
- GPU/VRAM detekce;
- runtime installation a start/stop;
- LoRA adapter loading;
- inference smoke test a benchmark;
- automatické opravy prostředí;
- UI karta a průběhové události.

Stažení není totéž co funkční model. Stav downloaded se nesmí zobrazovat jako ready.

## Modely
VEXT Pentest-7B je experimentální kandidát a LoRA adapter nad Qwen2.5-7B-Instruct. Jeho deklarované výsledky jsou self-reported. Před nasazením je nutné ověřit konkrétní commit, licenční soubory, základní model, adapter, kompatibilitu a vlastní benchmark H5N1 Bounty Recon.

## Bezpečnostní pravidla
1. Katalog je lokální a kontrolovaný; klient neposílá URL, revision ani příkazy.
2. Modelové soubory se nikdy automaticky nespouštějí.
3. Žádné instalátory, setup.py, shell skripty ani modelem dodaný kód se nespouští.
4. Instalace probíhá do staging adresáře a při chybě se odstraní.
5. Opravy mohou později provádět pouze explicitně allowlistované operace.
6. Model Doctor nesmí měnit Scope Guardian, egress policy ani bezpečnostní konfiguraci.
7. Chyba integrity znamená odmítnutí instalace.

## Spuštění prototypu
PowerShell 7:
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[huggingface,test]"
uvicorn rabbithollow.model_center.api:app --host 127.0.0.1 --port 8787

API: http://127.0.0.1:8787/docs
