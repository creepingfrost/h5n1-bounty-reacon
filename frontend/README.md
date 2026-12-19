# H5N1 Bounty Recon UI

React + TypeScript + Vite + Three.js UI foundation.

## Development
```powershell
cd frontend
npm install
npm run dev
```

## Companion asset
Vlož finální rigovaný GLB do `public/assets/companion/rabbithollow-pet.glb`.
Očekávané animation clips: Idle, Idle_Blink, Thinking, Talk, Research, Alert, Celebrate, Warning.
Dokumentace asset pipeline: `public/assets/companion/README.md`.

Bez GLB UI záměrně zobrazí informaci o chybějícím assetu. Nepoužívá statický obrázek ani náhradní low-poly geometrii.
