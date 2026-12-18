import { useState } from "react";
import { Activity, Bot, ChevronDown, Command, Menu, Plus, Send, ShieldCheck, Sparkles, SquareTerminal, Monitor } from "lucide-react";
import { PetCompanion } from "../companion/PetCompanion";
import type { CompanionState } from "../companion/companion-state";
import { PocketSwarm } from "../pocket-swarm/PocketSwarm";

const prompts = ["Proveď pasivní analýzu autorizovaného cíle", "Zkontroluj stav modelů", "Zobraz poslední auditní události"];

export function App() {
  const [state] = useState<CompanionState>("idle");
  const [message, setMessage] = useState("");
  const [pocketOpen, setPocketOpen] = useState(false);
  return <main className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark">RH</div><div><strong>RABBIT<span>HOLLOW</span></strong><small>PRIVATE RESEARCH SYSTEM</small></div></div>
      <button className="new-chat" disabled><Plus size={15}/> Nová konverzace <kbd>⌘ K</kbd></button>
      <div className="nav-label">WORKSPACE</div>
      <button className="nav-item active"><Bot size={16}/> AI Researcher</button>
      <button className="nav-item" disabled><Activity size={16}/> Aktivita</button>
      <button className="nav-item" disabled><ShieldCheck size={16}/> Model Center</button>
      <div className="sidebar-bottom"><div className="host-status"><span/> LOCAL HOST OFFLINE</div><div className="profile"><div className="profile-avatar">RH</div><div><strong>Research workspace</strong><small>Lokální instance</small></div><ChevronDown size={14}/></div></div>
    </aside>
    <section className="main-panel">
      <header className="topbar"><div className="crumb"><span>WORKSPACE</span><b>/</b> AI Researcher</div><div className="top-actions"><span className="secure"><ShieldCheck size={13}/> LOCAL UI PREVIEW</span><button className="pocket-launch" onClick={() => setPocketOpen(true)}><Monitor size={15}/> Pocket Swarm</button><button aria-label="Menu" disabled><Menu size={17}/></button></div></header>
      <div className="chat-layout">
        <section className="conversation">
          <div className="conversation-head"><div><div className="eyebrow"><Sparkles size={12}/> PERSONAL RESEARCH AGENT</div><h1>Research workspace</h1><p>Rozhraní lokálního bezpečnostního výzkumného asistenta.</p></div><button className="model-select" disabled><span className="model-dot"/> Backend není připojen <ChevronDown size={14}/></button></div>
          <div className="welcome">
            <div className="welcome-icon"><Command size={19}/></div>
            <h2>Chat čeká na připojení agenta</h2>
            <p>Vizuální základ je připraven. Odesílání zpráv aktivujeme po napojení lokálního API a orchestrátoru.</p>
            <div className="prompt-list">{prompts.map((prompt) => <button key={prompt} disabled>{prompt}<span>↗</span></button>)}</div>
          </div>
          <div className="composer-wrap"><div className="composer"><textarea value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Chat bude dostupný po připojení lokálního API…" rows={2} disabled/><div className="composer-tools"><span><SquareTerminal size={13}/> Tool Gateway / Scope Guardian</span><button disabled aria-label="Odeslat"><Send size={15}/></button></div></div><small>Preview UI — zatím neposílá příkazy ani síťové požadavky.</small></div>
        </section>
        <aside className="companion-panel"><div className="companion-head"><div><span className="eyebrow">YOUR COMPANION</span><h3>Hollow</h3></div><button aria-label="Companion settings" disabled><ChevronDown size={15}/></button></div><PetCompanion state={state}/><div className="companion-caption"><span className="live-dot"/> Runtime připraven — model čeká na asset</div><div className="companion-note">3D scéna a animační rozhraní jsou připravené. Finální rigovaný GLB model zatím není dodán.</div><div className="companion-meta"><span>3D CHARACTER</span><span>GLB / PBR / RIGGED</span></div></aside>
      </div>
    </section>
    {pocketOpen && <PocketSwarm onClose={() => setPocketOpen(false)} />}
  </main>;
}
