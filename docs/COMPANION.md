# H5N1 Bounty Recon Companion — produkční 3D postava

## Cíl
V LLM chatu má být trvale přítomný vlastní 3D společník podle uživatelem dodaného spritesheetu: malý bílý králík s červenými vnitřky uší a výrazným červeným pláštěm. Výsledkem má být asset na úrovni stylizované herní postavy, nikoli statický obrázek, billboard, AI image-to-3D mesh nebo procedurální low-poly náhražka.

## Co je nyní v repozitáři
- React + TypeScript + Vite UI foundation.
- Three.js přes React Three Fiber.
- GLB loader a AnimationMixer integrace.
- Stavový kontrakt companion ↔ agent.
- Mapování událostí agenta na animace.
- Chybový stav, který výslovně ukáže chybějící GLB; žádná falešná náhradní postava.
- Art direction a acceptance checklist v `frontend/public/assets/companion/README.md`.

**Finální 3D model, rig a animační klipy zatím nejsou vytvořené.** UI foundation není vydávána za hotového maskota.

## Art direction
Zachovat identitu spritesheetu:
- bílý, kompaktní antropomorfní králík s velkou hlavou;
- dlouhé uši s červenou vnitřní plochou;
- ostré, sebevědomé černé oči a drobný čumák;
- výrazný červený plášť, který je samostatnou látkovou součástí;
- malý zlatý detail u krku;
- čistá, čitelná silueta i v malém rozměru.

Styl: prémiová stylizovaná herní postava s kvalitním sculptem, čistou topologií, PBR materiály, promyšleným shadingem a ručně kontrolovanou deformací. Ne fotorealistický králík a ne generický AI mascot.

## Asset pipeline
1. Character concept: front, side, back, 3/4 views a expression sheet.
2. High-poly sculpt a schválení proporcí/siluety.
3. Retopology a UV.
4. PBR texturing.
5. Rig těla, obličeje, uší a pláště.
6. Skinning a test deformací.
7. Idle/talk/thinking/research/alert/success animace.
8. Export GLB 2.0 s embedded texturami.
9. Kontrola v Three.js a na mobilním GPU.

## Runtime contract
Cesta: `frontend/public/assets/companion/rabbithollow-pet.glb`

Očekávané klipy:
- `Idle`, `Idle_Blink`
- `Thinking`
- `Talk`
- `Research`
- `Alert`
- `Warning`
- `Celebrate`

Přechody musí být cross-fade, nikoli tvrdý střih. Chybějící klip se má degradovat na Idle a zaznamenat diagnostiku. Model se normalizuje podle bounding boxu, ale exportní origin a orientace mají být předem standardizované.

## Události
| Agent event | Companion state |
|---|---|
| chat.started | thinking |
| chat.token | speaking |
| chat.completed | idle |
| research.started | researching |
| finding.detected | finding |
| agent.warning / agent.error | warning |
| task.completed | success |
| agent.idle | idle |

Události musí pocházet z backendu/orchestrátoru, nikoli z odhadů podle textu v UI.

## Performance budget
- GLB komprimovaný a načítaný lokálně.
- Preferovat KTX2 pro textury a Meshopt/Draco pro geometrii po ověření kompatibility.
- Desktop kvalitní stíny; mobilní fallback nižší DPR a levnější stíny.
- Žádné nepřetržité zbytečné renderování mimo animaci; využít demand rendering, pokud neporuší plynulost.
- Cílit na stabilní 30–60 FPS na běžném mobilu.

## Acceptance
- Vizuální shoda s referencí ze všech hlavních úhlů.
- Čitelný výraz a silueta v rozměru chat panelu.
- Přirozený idle, mrkání, uši a plášť.
- Talk/thinking/research/alert/success bez viditelného trhání.
- Žádné propadání pláště ani deformace obličeje.
- GLB bez chybějících textur a bez runtime warningů.
- Ověřený výkon desktop + Android.
