import { useEffect, useState } from "react";
import { Activity, AlertTriangle, Bot, Clock3, Cpu, Heart, Monitor, ShieldCheck, Terminal, X } from "lucide-react";
import "./pocket-swarm.css";

type Screen = "status" | "agents" | "activity" | "findings";
const tabs: { id: Screen; label: string }[] = [
  { id: "status", label: "Stav" }, { id: "agents", label: "Agenti" },
  { id: "activity", label: "Aktivita" }, { id: "findings", label: "Nálezy" },
];

function PixelRabbit() {
  return <svg className="pocket-rabbit" viewBox="0 0 64 64" role="img" aria-label="Pixelový králík Hollow">
    <g shapeRendering="crispEdges">
      <rect x="17" y="3" width="10" height="23" fill="#f3efff"/><rect x="38" y="2" width="10" height="24" fill="#f3efff"/>
      <rect x="20" y="7" width="4" height="14" fill="#d78bfa"/><rect x="41" y="7" width="4" height="14" fill="#d78bfa"/>
      <rect x="13" y="22" width="38" height="29" fill="#f3efff"/><rect x="17" y="18" width="30" height="8" fill="#f3efff"/>
      <rect x="9" y="31" width="8" height="13" fill="#f3efff"/><rect x="47" y="31" width="8" height="13" fill="#f3efff"/>
      <rect x="20" y="32" width="5" height="5" fill="#21152f"/><rect x="39" y="32" width="5" height="5" fill="#21152f"/>
      <rect x="29" y="40" width="7" height="4" fill="#b85de8"/><rect x="24" y="48" width="16" height="8" fill="#a879ff"/>
      <rect x="18" y="54" width="28" height="5" fill="#a879ff"/><rect x="13" y="57" width="9" height="4" fill="#66e5d2"/><rect x="42" y="57" width="9" height="4" fill="#66e5d2"/>
    </g>
  </svg>;
}

export function PocketSwarm({ onClose }: { onClose: () => void }) {
  const [screen, setScreen] = useState<Screen>("status");
  const [wide, setWide] = useState(false);
  const [fullscreen, setFullscreen] = useState(false);

  // Backend is intentionally not mocked. Connect the real event stream in a later integration step.
  const runtimeConnected = false;
  const agentCount = runtimeConnected ? 0 : "—";
  const eventCount = runtimeConnected ? 0 : "—";
  const findingCount = runtimeConnected ? 0 : "—";

  useEffect(() => {
    const keyHandler = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        setScreen((current) => {
          const index = tabs.findIndex((tab) => tab.id === current);
          const offset = event.key === "ArrowRight" ? 1 : -1;
          return tabs[(index + offset + tabs.length) % tabs.length].id;
        });
      }
    };
    window.addEventListener("keydown", keyHandler);
    return () => window.removeEventListener("keydown", keyHandler);
  }, [onClose]);

  useEffect(() => {
    if (!fullscreen) return;
    const element = document.documentElement;
    if (element.requestFullscreen) void element.requestFullscreen().catch(() => setFullscreen(false));
    return () => { if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined); };
  }, [fullscreen]);

  const title = tabs.find((tab) => tab.id === screen)?.label ?? "Stav";

  return <div className="pocket-overlay" role="dialog" aria-modal="true" aria-labelledby="pocket-title">
    <div className={"pocket-workspace" + (wide ? " is-wide" : "")}>
      <header className="pocket-toolbar">
        <div className="pocket-brand"><span className="pocket-brand-mark">RH</span><span><strong id="pocket-title">POCKET SWARM</strong><small>RABBIT HOLLOW / LIVE COMPANION</small></span></div>
        <div className="pocket-toolbar-actions">
          <span className="pocket-runtime-pill"><i/> BACKEND OFFLINE</span>
          <button className="pocket-icon-button" onClick={() => setWide((value) => !value)} aria-label="Přepnout šířku monitoru"><Monitor size={16}/></button>
          <button className="pocket-icon-button" onClick={() => setFullscreen((value) => !value)} aria-label="Přepnout fullscreen">⛶</button>
          <button className="pocket-icon-button" onClick={onClose} aria-label="Zavřít Pocket Swarm"><X size={17}/></button>
        </div>
      </header>
      <div className="pocket-content">
        <section className="pocket-device-column" aria-label="Virtuální handheld">
          <div className="pocket-device">
            <div className="pocket-device-top"><span>RABBIT<span>HOLLOW</span></span><i/></div>
            <div className="pocket-bezel"><div className="pocket-screen">
              <div className="pocket-screen-top"><span>◉ POCKET / {screen.toUpperCase()}</span><span>RH·01</span></div>
              {screen === "status" && <div className="pocket-home-screen">
                <div className="pocket-pet-orbit"><span className="pocket-orbit-dot"/><PixelRabbit/><b>✦</b></div>
                <div className="pocket-pet-name">HOLLOW <span>LV. 01</span></div>
                <div className="pocket-status-line"><span>ENERGY</span><b>—</b></div><div className="pocket-meter"/>
                <div className="pocket-status-line"><span>FOCUS</span><b>—</b></div><div className="pocket-meter mint"/>
                <div className="pocket-screen-message">ČEKÁM NA PŘIPOJENÍ<br/>SWARM RUNTIME...</div>
              </div>}
              {screen === "agents" && <div className="pocket-empty-screen"><Bot size={27}/><strong>AGENT PARTY</strong><span>Žádní agenti nejsou připojeni.</span></div>}
              {screen === "activity" && <div className="pocket-empty-screen"><Terminal size={27}/><strong>LIVE ACTIVITY</strong><span>Události se zobrazí po připojení event streamu.</span></div>}
              {screen === "findings" && <div className="pocket-empty-screen"><ShieldCheck size={27}/><strong>FINDINGS</strong><span>Zatím nejsou načtené žádné nálezy.</span></div>}
              <div className="pocket-screen-footer"><span>LOCAL-FIRST</span><span>NO MOCK ACTIVITY</span></div>
            </div></div>
            <div className="pocket-device-name">POCKET SWARM <span>COLOR</span></div>
            <div className="pocket-hardware"><div className="pocket-dpad"><i/><i/><i/><i/><b/></div><div className="pocket-buttons"><span>B</span><span>A</span></div></div>
            <div className="pocket-device-bottom"><span>MENU</span><span>••••••</span><span>ACTIVITY</span></div>
          </div>
          <p className="pocket-device-caption">✦ Digitální společník reaguje na skutečné události agentů.</p>
        </section>
        <section className="pocket-info-column">
          <div className="pocket-section-heading"><div><span>CONTROL DECK</span><h2>{title}</h2></div><small>UI PREVIEW</small></div>
          <nav className="pocket-nav" role="tablist" aria-label="Obrazovky Pocket Swarm">
            {tabs.map((tab) => <button key={tab.id} role="tab" aria-selected={screen === tab.id} className={screen === tab.id ? "is-active" : ""} onClick={() => setScreen(tab.id)}>
              {tab.id === "status" ? <Heart size={15}/> : tab.id === "agents" ? <Bot size={15}/> : tab.id === "activity" ? <Activity size={15}/> : <ShieldCheck size={15}/>} {tab.label}
            </button>)}
          </nav>
          <div className="pocket-metrics">
            <div><span>AGENTI ONLINE</span><strong>{agentCount}</strong></div><div><span>UDÁLOSTI</span><strong>{eventCount}</strong></div><div><span>VALIDOVANÉ NÁLEZY</span><strong>{findingCount}</strong></div>
          </div>
          <div className="pocket-panel-card">
            <div className="pocket-card-heading"><span>{screen === "agents" ? <Bot size={15}/> : screen === "activity" ? <Terminal size={15}/> : screen === "findings" ? <ShieldCheck size={15}/> : <Activity size={15}/>} {screen === "agents" ? "Agent registry" : screen === "activity" ? "Event stream" : screen === "findings" ? "Finding tracker" : "Runtime status"}</span><small>DISCONNECTED</small></div>
            <div className="pocket-connection-state"><span><AlertTriangle size={19}/></span><div><strong>{screen === "status" ? "Čekám na lokální API" : "Data zatím nejsou dostupná"}</strong><p>{screen === "status" ? "Rozhraní je připravené. Živá data se zobrazí po napojení backendového event streamu." : "Nezobrazuji simulované agenty, události ani nálezy. Tato obrazovka čeká na skutečná data z backendu."}</p></div></div>
            <div className="pocket-card-foot"><span>Transport: WebSocket</span><span>Source: Agent Runtime</span></div>
          </div>
          <div className="pocket-notice"><ShieldCheck size={14}/><span>Monitor je read-only. Schvalování a nouzové zastavení zůstávají v hlavním bezpečnostním rozhraní.</span></div>
          <footer className="pocket-footer"><span>RABBIT HOLLOW / POCKET SWARM</span><span>ESC · ZAVŘÍT</span></footer>
        </section>
      </div>
    </div>
  </div>;
}
