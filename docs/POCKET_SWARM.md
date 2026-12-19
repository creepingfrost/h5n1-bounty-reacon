# Pocket Swarm — UI a integrační specifikace

**Stav:** UI foundation / backend integration pending  
**Design:** vlastní handheld, hybridní pixel-art + moderní UI, Purple Edition

## Produktový záměr

Pocket Swarm je vizuální režim H5N1 Bounty Recon pro rychlé sledování stavu swarmu. Maskot a statistiky musí reagovat na skutečné události Agent Runtime. Dokud backend není připojen, UI musí jasně zobrazovat offline/preview stav a nesmí předstírat běžící agenty.

## UX režimy

- Pocket overlay: otevření z hlavní horní navigace.
- Full Monitor: stejný pohled přes celou obrazovku; připraveno pro druhý monitor.
- Čtyři obrazovky: Stav, Agenti, Aktivita, Nálezy.
- Escape zavře overlay; šipky vlevo/vpravo přepínají obrazovky.
- Monitor je read-only. Schvalování a nouzové STOP zůstávají v hlavním bezpečnostním rozhraní.

## Vizuální systém

| Token | Hodnota | Použití |
|---|---|---|
| Graphite | #171321 | základ |
| Deep Purple | #352052 | tělo a panely |
| Neon Violet | #A879FF | aktivní prvky |
| Mint Signal | #66E5D2 | online stav |
| Soft Pink | #F4B8E8 | akcenty |
| Pixel White | #F3EFFF | maskot a text |

Pixel art používá crisp edges. Moderní části používají čitelnou typografii, jemné stíny a dostatečný kontrast. Animace respektují prefers-reduced-motion.

## Frontend moduly

- frontend/src/pocket-swarm/PocketSwarm.tsx — handheld, obrazovky, navigace a offline states.
- frontend/src/pocket-swarm/pocket-swarm.css — Purple Edition design system.
- frontend/src/ui/App.tsx — launcher v topbaru a overlay lifecycle.

## Backend event contract — další krok

Navržené události: agent.registered, agent.status_changed, task.created, task.started, task.completed, task.failed, tool.call.requested, tool.call.authorized, tool.call.denied, tool.call.completed, scope.decision, approval.requested, approval.resolved, finding.created, finding.validated, finding.rejected, runtime.heartbeat a runtime.disconnected.

Každá událost musí obsahovat event_id, timestamp, session_id, agent_id (pokud relevantní), event_type, severity, correlation_id a bezpečně redigovaný payload. Zdrojem pravdy je backend, nikoliv frontendový odhad.

## Bezpečnost a soukromí

- Pocket Swarm nemá přímý přístup k nástrojům ani cílové síti.
- UI zobrazuje pouze redigované eventy a metadata.
- Secret/token/cookie redakce musí proběhnout na backendu před streamováním.
- UI neumožňuje měnit scope ani schvalovat operace.
- Ztráta WebSocket spojení přepne UI do stale/offline stavu.
- Události se zobrazují podle serverového času a pořadí sekvence.

## Acceptance criteria

- Otevření a zavření overlay funguje myší i klávesnicí.
- Obrazovky lze přepínat tlačítky i šipkami.
- Mobilní layout nepřetéká horizontálně.
- Offline režim je jednoznačný; žádné falešné počty ani simulované logy.
- Žádné interaktivní ovládání agenta není dostupné v read-only monitoru.
- Build a typecheck musí projít před označením UI za ověřené.
