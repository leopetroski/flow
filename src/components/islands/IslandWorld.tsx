"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Cloud, Environment, Float, OrbitControls, Sparkles, Text, useGLTF } from "@react-three/drei";
import { useMemo, useRef } from "react";
import * as THREE from "three";
import { RiskLevel } from "@/types/portfolio";

const islandMeta = {
  green: { x: -4.2, top: "#75c94c", edge: "#4d943c", rock: "#71858a", label: "LOW RISK" },
  yellow: { x: 0, top: "#e9bd46", edge: "#c99535", rock: "#887861", label: "MEDIUM RISK" },
  red: { x: 4.2, top: "#a84334", edge: "#78332e", rock: "#59484a", label: "VOLATILITY WATCH" },
} as const;

function CameraRig({ selected, expeditionActive, reducedMotion }: { selected: RiskLevel | null; expeditionActive: boolean; reducedMotion: boolean }) {
  const { camera } = useThree();
  useFrame(() => {
    const destination = new THREE.Vector3(selected ? islandMeta[selected].x : 0, selected ? 4.2 : 6.2, selected ? 7 : 11.6);
    camera.position.lerp(destination, reducedMotion ? 1 : expeditionActive ? 0.022 : 0.04);
    camera.lookAt(selected ? islandMeta[selected].x : 0, 0, 0);
  });
  return null;
}

function Rock({ position, color = "#66777c", scale = 1 }: { position: [number, number, number]; color?: string; scale?: number }) {
  return <mesh position={position} rotation={[.2, .4, .1]} scale={scale} castShadow><dodecahedronGeometry args={[.22, 0]} /><meshStandardMaterial color={color} roughness={1} /></mesh>;
}

function useShadowedModel(url: string) {
  const { scene } = useGLTF(url);
  return useMemo(() => {
    const model = scene.clone(true);
    model.traverse((child) => {
      if (child instanceof THREE.Mesh) {
        child.castShadow = true;
        child.receiveShadow = true;
      }
    });
    return model;
  }, [scene]);
}

const shipRoute = {
  green: new THREE.Vector3(-3.05, .46, 2.35),
  yellow: new THREE.Vector3(-.78, .46, 2.08),
  red: new THREE.Vector3(2.62, .46, 2.18),
} as const;

function CaptainShip({ selected, expeditionActive, reducedMotion }: { selected: RiskLevel | null; expeditionActive: boolean; reducedMotion: boolean }) {
  const scene = useShadowedModel("/models/pirate-ship-realistic.glb");
  const ship = useRef<THREE.Group>(null);
  const wake = useRef<THREE.Group>(null);
  const wakeMaterial = useRef<THREE.MeshBasicMaterial>(null);
  const idlePosition = useMemo(() => new THREE.Vector3(-2.7, .46, 2.75), []);
  const targetPosition = useMemo(() => new THREE.Vector3(), []);
  const islandPosition = useMemo(() => new THREE.Vector3(), []);
  useFrame((state) => {
    if (!ship.current) return;
    const destination = selected && expeditionActive ? shipRoute[selected] : idlePosition;
    targetPosition.copy(destination);
    const previousX = ship.current.position.x;
    const previousZ = ship.current.position.z;
    const amount = reducedMotion ? 1 : expeditionActive ? .014 : .025;
    ship.current.position.x = THREE.MathUtils.lerp(ship.current.position.x, targetPosition.x, amount);
    ship.current.position.z = THREE.MathUtils.lerp(ship.current.position.z, targetPosition.z, amount);

    const focusRisk = selected ?? "yellow";
    islandPosition.set(islandMeta[focusRisk].x, 0, 0);
    const desiredHeading = Math.atan2(islandPosition.x - ship.current.position.x, islandPosition.z - ship.current.position.z) - 3.385;
    ship.current.rotation.y = reducedMotion ? desiredHeading : THREE.MathUtils.lerp(ship.current.rotation.y, desiredHeading, .035);

    if (reducedMotion) {
      ship.current.position.y = .46;
      ship.current.rotation.x = 0;
      ship.current.rotation.z = 0;
    } else {
      const time = state.clock.elapsedTime;
      ship.current.position.y = .46 + Math.sin(time * 1.05) * .045 + Math.sin(time * .57) * .018;
      ship.current.rotation.x = Math.sin(time * .82) * .012;
      ship.current.rotation.z = Math.sin(time * 1.18) * .02;
    }

    const frameTravel = Math.hypot(ship.current.position.x - previousX, ship.current.position.z - previousZ);
    const wakeStrength = reducedMotion ? 0 : THREE.MathUtils.clamp(frameTravel * 85, expeditionActive ? .18 : 0, .54);
    if (wake.current) wake.current.scale.setScalar(.82 + wakeStrength * .7);
    if (wakeMaterial.current) wakeMaterial.current.opacity = wakeStrength;
  });
  return <group ref={ship} position={[-2.7, .46, 2.75]} rotation={[0, -1.02, 0]} scale={.82}>
      <primitive object={scene} />
      <pointLight position={[.45, .2, 0]} color="#ffca52" intensity={1.3} distance={2} />
      <group ref={wake} position={[0, -.48, 1.18]} rotation={[-Math.PI / 2, 0, 0]}>
        <mesh position={[0, 0, 0]} scale={[1.5, 2.6, 1]}>
          <ringGeometry args={[.28, .48, 28, 1, .2, 2.74]} />
          <meshBasicMaterial ref={wakeMaterial} color="#d8fbff" transparent opacity={0} depthWrite={false} side={THREE.DoubleSide} />
        </mesh>
      </group>
    </group>;
}

function Island({ risk, selected, onSelect, onHover, reducedMotion }: { risk: RiskLevel; selected: boolean; onSelect: (risk: RiskLevel) => void; onHover: (risk: RiskLevel | null) => void; reducedMotion: boolean }) {
  const data = islandMeta[risk];
  const modelUrl = risk === "green" ? "/models/safe-harbor.glb" : risk === "yellow" ? "/models/golden-cove-realistic.glb" : "/models/ember-peak.glb";
  const scene = useShadowedModel(modelUrl);
  return <Float speed={reducedMotion ? 0 : 1.05} floatIntensity={reducedMotion ? 0 : .13} rotationIntensity={reducedMotion ? 0 : .025}>
    <group position={[data.x, -.05, 0]} scale={selected ? 1.1 : 1}
      onPointerOver={(event) => { event.stopPropagation(); document.body.style.cursor = "pointer"; onHover(risk); }}
      onPointerOut={() => { document.body.style.cursor = "auto"; onHover(null); }}
      onClick={(event) => { event.stopPropagation(); onSelect(risk); }}>
      <primitive object={scene} scale={.78} position={[0, -.55, 0]} rotation={[0, risk === "green" ? .06 : risk === "yellow" ? -.08 : -.04, 0]} />
      {risk === "yellow" && <><Sparkles position={[-.58, 1.05, .25]} count={reducedMotion ? 8 : 20} scale={[1.2, 1.6, 1.2]} size={4} speed={reducedMotion ? 0 : .3} color="#ffe064" opacity={.8} /><pointLight position={[-.58, 1.1, .25]} color="#ffca42" intensity={2.2} distance={4} /></>}
      {risk === "red" && <><Sparkles position={[-.35, 1.75, .05]} count={reducedMotion ? 8 : 22} scale={[.9, 2.2, .9]} size={5} speed={reducedMotion ? 0 : .2} color="#8b7773" opacity={.38} /><pointLight position={[-.35, 1.05, .05]} color="#ff3d15" intensity={2.4} distance={5} /></>}
      <Text position={[0, -1.48, .35]} fontSize={.26} color="#fff7dc" anchorX="center" outlineWidth={.025} outlineColor="#06263b">{risk === "green" ? "SAFE HARBOR" : risk === "yellow" ? "GOLDEN COVE" : "STORM REEF"}</Text>
      <Text position={[0, -1.78, .34]} fontSize={.13} color={risk === "green" ? "#bcf48f" : risk === "yellow" ? "#ffe085" : "#ff9f86"} anchorX="center">{data.label}</Text>
    </group>
  </Float>;
}

useGLTF.preload("/models/golden-cove-realistic.glb");
useGLTF.preload("/models/safe-harbor.glb");
useGLTF.preload("/models/ember-peak.glb");
useGLTF.preload("/models/pirate-ship-realistic.glb");

function OceanSurface({ reducedMotion }: { reducedMotion: boolean }) {
  const shader = useRef<THREE.ShaderMaterial>(null);
  useFrame((state) => {
    if (shader.current) shader.current.uniforms.uTime.value = reducedMotion ? 0 : state.clock.elapsedTime;
  });
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.07, 0]} receiveShadow>
    <planeGeometry args={[38, 28, 90, 70]} />
    <shaderMaterial ref={shader} transparent uniforms={{ uTime: { value: 0 } }}
      vertexShader={`
        uniform float uTime;
        varying float vWave;
        varying vec2 vUv;
        void main() {
          vUv = uv;
          vec3 p = position;
          float broad = sin(p.x * .55 + uTime * .62) * .075;
          float crossWave = sin(p.y * .82 - uTime * .48) * .052;
          float detail = sin((p.x + p.y) * 1.65 + uTime * 1.15) * .018;
          p.z += broad + crossWave + detail;
          vWave = broad + crossWave + detail;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
        }
      `}
      fragmentShader={`
        varying float vWave;
        varying vec2 vUv;
        void main() {
          vec3 deep = vec3(.018, .27, .43);
          vec3 shallow = vec3(.04, .62, .72);
          float lightBand = smoothstep(-.08, .13, vWave);
          float horizon = smoothstep(.0, 1.0, vUv.y);
          vec3 water = mix(deep, shallow, lightBand * .72 + horizon * .13);
          float glint = pow(max(0.0, vWave * 4.5), 3.0);
          water += vec3(.38, .68, .67) * glint;
          gl_FragColor = vec4(water, .98);
        }
      `} />
  </mesh>;
}

function OceanDetails({ reducedMotion }: { reducedMotion: boolean }) {
  return <>
    <OceanSurface reducedMotion={reducedMotion} />
    <group position={[-6.9, -.65, -1.6]}><Rock position={[0, 0, 0]} scale={1.7} /><Rock position={[.65, .1, .15]} scale={.8} /></group>
    <group position={[6.7, -.65, .5]}><Rock position={[0, 0, 0]} scale={1.4} /><Rock position={[-.55, -.04, .2]} scale={.7} /></group>
  </>;
}

export function IslandWorld({ selected, onSelect, onHover, expeditionActive, reducedMotion }: { selected: RiskLevel | null; onSelect: (risk: RiskLevel) => void; onHover: (risk: RiskLevel | null) => void; expeditionActive: boolean; reducedMotion: boolean }) {
  return <Canvas shadows dpr={[1, 1.4]} performance={{ min: .55 }} gl={{ antialias: true, powerPreference: "high-performance", toneMapping: THREE.ACESFilmicToneMapping }} camera={{ position: [0, 6.2, 11.6], fov: 41 }}>
    <color attach="background" args={["#76cfe1"]} />
    <Environment files="/environment/secluded_beach_1k.hdr" />
    <fog attach="fog" args={["#8bd9e9", 14, 27]} />
    <hemisphereLight args={["#eafcff", "#17465d", 1.55]} />
    <directionalLight position={[-6, 10, 7]} intensity={2.35} castShadow shadow-mapSize={[1024, 1024]} />
    <Cloud position={[-5.5, 5.2, -6]} speed={reducedMotion ? 0 : .12} opacity={.72} segments={14} />
    <Cloud position={[3.9, 4.6, -7]} speed={reducedMotion ? 0 : .08} opacity={.58} segments={12} />
    {selected === "red" && <Cloud position={[4.2, 3.2, -2.2]} speed={reducedMotion ? 0 : .22} opacity={.42} segments={16} color="#526875" />}
    <OceanDetails reducedMotion={reducedMotion} />
    <CaptainShip selected={selected} expeditionActive={expeditionActive} reducedMotion={reducedMotion} />
    {(["green", "yellow", "red"] as RiskLevel[]).map((risk) => <Island key={risk} risk={risk} selected={selected === risk} onSelect={onSelect} onHover={onHover} reducedMotion={reducedMotion} />)}
    <CameraRig selected={selected} expeditionActive={expeditionActive} reducedMotion={reducedMotion} />
    <OrbitControls enablePan={false} enableZoom={false} minPolarAngle={Math.PI / 3.2} maxPolarAngle={Math.PI / 2.18} />
  </Canvas>;
}
