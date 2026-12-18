import { useState } from "react";
import { Activity, Bot, ChevronDown, Command, Menu, Plus, Send, ShieldCheck, Sparkles, SquareTerminal } from "lucide-react";
import { PetCompanion } from "../companion/PetCompanion";
import type { CompanionState } from "../companion/companion-state";

const prompts = ["Proveď pasivní analýzu autorizovaného cíle", "Zkontroluj stav modelů", "Zobraz poslední auditní události"];

export function App() {
  const [state] = useState<CompanionState>("idle");
  const [message, setMessage] = useState("");
  return <main className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark">RH</div><div><strong>RABBIT<span>HOLLOW</span></strong><small>PRIVATE RESEARCH SYSTEM</small></div></div>
      <button className="new-chat"><Plus size={15}/> Nová konverzace <kbd>⌘ K</kbd></button>
      <div className="nav-label">WORKSPACE</div>
      <button className="nav-item active"><Bot size={16}/> AI Researcher</button>
      <button className="nav-item"><Activity size={16}/> Aktivita</button>
      <button className="nav-item"><ShieldCheck size={16}/> Model Center</button>
      <div className="sidebar-bottom"><div className="host-status"><span/> LOCAL HOST ONLINE</div><div className="profile"><div className="profile-avatar">RH</div><div><strong>Research workspace</strong><small>Lokální instance</small></div><ChevronDown size={14}/></div></div>
    </aside>
    <section className="main-panel">
      <header className="topbar"><div className="crumb"><span>WORKSPACE</span><b>/</b> AI Researcher</div><div className="top-actions"><span className="secure"><ShieldCheck size={13}/> LOCAL & ENCRYPTED</span><button aria-label="Menu"><Menu size={17}/></button></div></header>
      <div className="chat-layout">
        <section className="conversation">
          <div className="conversation-head"><div><div className="eyebrow"><Sparkles size={12}/> PERSONAL RESEARCH AGENT</div><h1>Research workspace</h1><p>Tvůj lokální bezpečnostní výzkumný asistent.</p></div><button className="model-select"><span className="model-dot"/> Model není spuštěn <ChevronDown size={14}/></button></div>
          <div className="welcome">
            <div className="welcome-icon"><Command size={19}/></div>
            <h2>Na čem dnes pracujeme?</h2>
            <p>Zadej výzkumný úkol. Agent nejprve ověří oprávnění a dostupné schopnosti.</p>
            <div className="prompt-list">{prompts.map((prompt) => <button key={prompt} onClick={() => setMessage(prompt)}>{prompt}<span>↗</span></button>)}</div>
          </div>
          <div className="composer-wrap"><div className="composer"><textarea value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Napiš RabbitHollow, co má prozkoumat…" rows={2}/><div className="composer-tools"><span><SquareTerminal size={13}/> Nástroje podléhají Scope Guardian</span><button disabled={!message.trim()} aria-label="Odeslat"><Send size={15}/></button></div></div><small>RabbitHollow může chybovat. Aktivní testování vyžaduje ověřený scope.</small></div>
        </section>
        <aside className="companion-panel"><div className="companion-head"><div><span className="eyebrow">YOUR COMPANION</span><h3>Hollow</h3></div><button aria-label="Companion settings"><ChevronDown size={15}/></button></div><PetCompanion state={state}/><div className="companion-caption"><span className="live-dot"/> Připravený naslouchat</div><div className="companion-note">Tvůj výzkumný parťák. Sleduje průběh práce a reaguje na skutečné události agenta.</div><div className="companion-meta"><span>3D CHARACTER</span><span>GLB / PBR / RIGGED</span></div></aside>
      </div>
    </section>
  </main>;
}
