import { Component, Suspense, useEffect, useMemo, type ErrorInfo, type ReactNode } from "react";
import { Canvas } from "@react-three/fiber";
import { ContactShadows, Environment, Html, useAnimations, useGLTF } from "@react-three/drei";
import * as THREE from "three";
import { COMPANION_CLIPS, type CompanionState } from "./companion-state";

type PetModelProps = { state: CompanionState; modelUrl: string };

function PetModel({ state, modelUrl }: PetModelProps) {
  const { scene, animations } = useGLTF(modelUrl);
  const { actions, names, mixer } = useAnimations(animations, scene);
  const preferred = COMPANION_CLIPS[state];
  const clipName = preferred.find((name) => names.includes(name)) ?? names[0];

  useEffect(() => {
    Object.values(actions).forEach((action) => action?.fadeOut(0.15));
    if (!clipName) return;
    const next = actions[clipName];
    if (!next) return;
    next.reset().fadeIn(0.25).play();
    return () => { next.fadeOut(0.2); };
  }, [actions, clipName]);

  useEffect(() => {
    mixer.timeScale = state === "thinking" ? 0.82 : state === "researching" ? 1.08 : 1;
  }, [mixer, state]);

  const transform = useMemo(() => {
    const box = new THREE.Box3().setFromObject(scene);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const scale = 2.15 / (Math.max(size.x, size.y, size.z) || 1);
    scene.traverse((node) => {
      if ((node as THREE.Mesh).isMesh) {
        const mesh = node as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
      }
    });
    return { scale, position: [-center.x * scale, -box.min.y * scale, -center.z * scale] as [number, number, number] };
  }, [scene]);

  return <group scale={transform.scale} position={transform.position}><primitive object={scene} /></group>;
}

function LoadingPet() {
  return <Html center><div className="pet-loading"><span className="pet-loading-orbit" />Načítám 3D model…</div></Html>;
}

function MissingPet({ path }: { path: string }) {
  return <Html center>
    <div className="pet-missing">
      <div className="pet-missing-mark">RH</div>
      <strong>3D companion asset není připojen</strong>
      <span>Očekávám: {path}</span>
      <small>Žádný falešný 3D placeholder. Zobrazí se až skutečný rigovaný model.</small>
    </div>
  </Html>;
}

class PetAssetErrorBoundary extends Component<{ path: string; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error: Error, _info: ErrorInfo) {
    // Keep details in the browser console; never replace the missing asset with a fake character.
    console.error("RabbitHollow companion GLB failed to load:", error);
  }
  render() {
    return this.state.failed ? <MissingPet path={this.props.path} /> : this.props.children;
  }
}

export function PetCompanion({ state, modelUrl = "/assets/companion/rabbithollow-pet.glb" }: { state: CompanionState; modelUrl?: string }) {
  return <div className="pet-stage" data-state={state}>
    <Canvas camera={{ position: [0, 1.05, 4.2], fov: 34 }} dpr={[1, 1.7]} shadows gl={{ alpha: true, antialias: true }}>
      <ambientLight intensity={0.75} />
      <directionalLight position={[3, 5, 4]} intensity={2.2} castShadow shadow-mapSize={[1024, 1024]} />
      <spotLight position={[-3, 2, -2]} intensity={26} color="#a92738" angle={0.55} penumbra={0.8} />
      <PetAssetErrorBoundary path={modelUrl}>
        <Suspense fallback={<LoadingPet />}>
          <PetModel modelUrl={modelUrl} state={state} />
          <Environment preset="studio" />
          <ContactShadows position={[0, -1.05, 0]} opacity={0.38} scale={4} blur={2.5} far={2.5} />
        </Suspense>
      </PetAssetErrorBoundary>
    </Canvas>
    <div className="pet-state"><span className="pet-state-dot" />{state}</div>
  </div>;
}
