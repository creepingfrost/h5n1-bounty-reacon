import { Suspense, useEffect, useMemo } from "react";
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
    if (!clipName) return;
    const next = actions[clipName];
    if (!next) return;
    next.reset().fadeIn(0.28).play();
    return () => { next.fadeOut(0.22); };
  }, [actions, clipName]);

  useEffect(() => {
    mixer.timeScale = state === "thinking" ? 0.82 : state === "researching" ? 1.08 : 1;
  }, [mixer, state]);

  const normalized = useMemo(() => {
    const clone = scene.clone(true);
    const box = new THREE.Box3().setFromObject(clone);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const maxAxis = Math.max(size.x, size.y, size.z) || 1;
    clone.scale.setScalar(2.15 / maxAxis);
    clone.position.set(-center.x * clone.scale.x, -box.min.y * clone.scale.y, -center.z * clone.scale.z);
    clone.traverse((node) => {
      if ((node as THREE.Mesh).isMesh) {
        const mesh = node as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
      }
    });
    return clone;
  }, [scene]);

  return <primitive object={normalized} />;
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

export function PetCompanion({ state, modelUrl = "/assets/companion/rabbithollow-pet.glb" }: { state: CompanionState; modelUrl?: string }) {
  return <div className="pet-stage" data-state={state}>
    <Canvas camera={{ position: [0, 1.05, 4.2], fov: 34 }} dpr={[1, 1.7]} shadows gl={{ alpha: true, antialias: true }}>
      <ambientLight intensity={0.75} />
      <directionalLight position={[3, 5, 4]} intensity={2.2} castShadow shadow-mapSize={[1024, 1024]} />
      <spotLight position={[-3, 2, -2]} intensity={26} color="#a92738" angle={0.55} penumbra={0.8} />
      <Suspense fallback={<LoadingPet />}>
        <PetAssetBoundary modelUrl={modelUrl} state={state} />
        <Environment preset="studio" />
        <ContactShadows position={[0, -1.05, 0]} opacity={0.38} scale={4} blur={2.5} far={2.5} />
      </Suspense>
    </Canvas>
    <div className="pet-state"><span className="pet-state-dot" />{state}</div>
  </div>;
}

function PetAssetBoundary({ modelUrl, state }: PetModelProps) {
  // A missing model must remain visibly missing; never silently substitute a low-quality procedural mascot.
  return <AssetProbe modelUrl={modelUrl} state={state} />;
}

function AssetProbe({ modelUrl, state }: PetModelProps) {
  try {
    return <PetModel modelUrl={modelUrl} state={state} />;
  } catch {
    return <MissingPet path={modelUrl} />;
  }
}
