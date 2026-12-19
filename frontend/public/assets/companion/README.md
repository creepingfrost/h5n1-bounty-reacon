# H5N1 Bounty Recon Companion — finální 3D asset

Umístění runtime assetu: `rabbithollow-pet.glb` (tento soubor zatím záměrně není přítomen).

## Art direction
Převést přiložený spritesheet na konzistentní herní postavu:
- malý bílý antropomorfní králík;
- velká hlava, kompaktní tělo a krátké končetiny;
- dlouhé uši s výraznou červenou vnitřní plochou;
- ostré, sebevědomé černé oči a drobný čumák;
- výrazný sytě červený plášť, fyzicky oddělený od těla;
- zlatý drobný detail u krku;
- proporce, silueta a výrazy musí odpovídat referenčnímu spritesheetu.

## Produkční standard
- Originální ručně vytvořený high-quality stylized 3D asset, nikoli AI image-to-3D mesh.
- Čistá topologie a deformovatelné edge loops v ramenou, loktech, kolenou, krku a bázi uší.
- PBR materiály: jemný bílý coat, růžovočervené ušní vnitřky, červená látka pláště, zlatý kovový akcent.
- Plášť jako samostatný skinned mesh s kontrolovanou sekundární simulací; žádné nekontrolované cloth self-collision.
- Rig: root, pelvis, spine, neck, head, ears.L/R, arms.L/R, hands.L/R, legs.L/R, feet.L/R, cape bones.
- Facial rig: blink.L/R, eye aim, brow/eye expression controls, jaw open, mouth shapes.
- Animace: Idle, Idle_Blink, Thinking, Talk, Research, Alert, Celebrate, Warning.
- Každá animace musí mít plynulé přechody, loop flags a konzistentní root transform.
- GLB 2.0, embedded textures, PBR metallic-roughness, bez externích cest.
- Cílový budget: 35–60k triangles, 1–2 materials atlases, 2K textures; LODs podle potřeby.
- Ověřit scale, origin, normals, tangents, skin weights, clip names a mobilní výkon.

## Acceptance checklist
- Silueta a identita odpovídá referenci zepředu i z profilu.
- Žádné propadání pláště do těla při idle/talk/research.
- Uši a plášť reagují přirozeně na pohyb.
- Mrkání a eye aim jsou nezávislé na body animacích.
- Všechny klipy fungují v Three.js AnimationMixer.
- GLB se načte bez warningů a bez chybějících textur.
- Výkon ověřen na desktopu i běžném Android zařízení.

## Důležité
Nesubstituovat chybějící GLB statickým PNG, billboardem ani procedurálním low-poly králíkem. UI musí jasně ukázat, že asset není dodán.
