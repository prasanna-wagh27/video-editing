/*
 * WORLD3D style — real 3D scenes (three.js via @remotion/three), cinematic dusk lighting, moving cameras,
 * in-world sign boards (canvas textures), bold caption words. First used by reels/crusherdesk-3d.
 */
import React, {useMemo, useState, useEffect} from 'react';
import {delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {EffectComposer, Bloom, N8AO, Vignette, SMAA, ToneMapping, BrightnessContrast, HueSaturation} from '@react-three/postprocessing';
import {ToneMappingMode} from 'postprocessing';

/* ---------- palette ---------- */
export const C = {
  ground: '#b9ab96', dust: '#cdbfa8', road: '#4a4a4f', stripe: '#f2f2ee', steel: '#5b6670', steelD: '#38414a',
  orange: '#f08a1c', yellow: '#f6c21b', red: '#e0382f', white: '#f4f4f2', glass: '#9fd2ff', stone: '#9b9184', stoneD: '#7d7468',
  tyre: '#1d1d20', cab: '#e9e6df', blue: '#2f5fd0', green: '#2fbf5b', concrete: '#c9c6bf', wood: '#8a5a3a',
};

export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp01 = (t) => Math.max(0, Math.min(1, t));
export const ease = (t) => { t = clamp01(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const eOut = (t) => 1 - Math.pow(1 - clamp01(t), 3);

/* ---------- camera rig: set position + lookAt each frame ---------- */
export const Cam = ({pos, look, fov = 42}) => {
  const {camera} = useThree();
  camera.position.set(...pos);
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.lookAt(...look);
  return null;
};

/* ---------- sky / lights ---------- */
const skyTex = (top, mid, bot) => {
  const c = document.createElement('canvas'); c.width = 4; c.height = 512;
  const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, top); gr.addColorStop(0.3, mid); gr.addColorStop(0.49, bot); gr.addColorStop(1, bot);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
export const SKIES = {
  dusk: ['#1f2f63', '#6f73a8', '#f6a873'],
  night: ['#050817', '#121a3d', '#2c2f58'],
  day: ['#3f86dd', '#9cc8f2', '#f4e9d8'],
};
export const Sky = ({kind = 'dusk'}) => {
  const tex = useMemo(() => skyTex(...SKIES[kind]), [kind]);
  return <mesh scale={[-1, 1, 1]}><sphereGeometry args={[400, 32, 16]} /><meshBasicMaterial map={tex} side={THREE.BackSide} fog={false} toneMapped={false} /></mesh>;
};
export const Lights = ({kind = 'dusk'}) => {
  const sun = kind === 'night' ? ['#8ea2ff', 0.5] : kind === 'day' ? ['#fff6e5', 2.6] : ['#ffc78f', 2.2];
  return <>
    <hemisphereLight args={[kind === 'night' ? '#30407a' : '#c9d4ff', '#7a6248', kind === 'night' ? 0.5 : 1.15]} />
    <ambientLight intensity={kind === 'night' ? 0.12 : 0.25} />
    <directionalLight position={[-40, 38, 26]} color={sun[0]} intensity={sun[1]} castShadow
      shadow-mapSize-width={1536} shadow-mapSize-height={1536} shadow-camera-left={-60} shadow-camera-right={60}
      shadow-camera-top={60} shadow-camera-bottom={-60} shadow-camera-far={200} shadow-bias={-0.0004} />
  </>;
};
export const Fog = ({kind = 'dusk', near = 70, far = 300}) => <fog attach="fog" args={[kind === 'night' ? '#151a3a' : kind === 'day' ? '#dfe4e6' : '#c99f93', near, far]} />;

/* ---------- primitives ---------- */
const RBox = ({p, s, c, r, rough, metal, emissive, ei, cast, recv, op, rad}) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 3, Math.min(rad, Math.min(...s) / 2.01)), [s[0], s[1], s[2], rad]);
  useEffect(() => () => geo.dispose(), [geo]);
  return <mesh geometry={geo} position={p} rotation={r} castShadow={cast} receiveShadow={recv}>
    <meshStandardMaterial color={c} roughness={rough} metalness={metal} emissive={emissive || '#000'} emissiveIntensity={emissive ? ei : 0} transparent={op !== undefined} opacity={op ?? 1} />
  </mesh>;
};
export const Box = ({p = [0, 0, 0], s = [1, 1, 1], c = '#ccc', r = [0, 0, 0], rough = 0.8, metal = 0.05, emissive, ei = 1, cast = true, recv = true, op, rad}) => rad ? <RBox {...{p, s, c, r, rough, metal, emissive, ei, cast, recv, op, rad}} /> : (
  <mesh position={p} rotation={r} castShadow={cast} receiveShadow={recv}>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={rough} metalness={metal} emissive={emissive || '#000'} emissiveIntensity={emissive ? ei : 0}
      transparent={op !== undefined} opacity={op ?? 1} />
  </mesh>
);
export const Cyl = ({p = [0, 0, 0], rt = 0.5, rb = 0.5, h = 1, c = '#ccc', r = [0, 0, 0], seg = 24, rough = 0.8, metal = 0.05, emissive, ei = 1}) => (
  <mesh position={p} rotation={r} castShadow receiveShadow>
    <cylinderGeometry args={[rt, rb, h, seg]} />
    <meshStandardMaterial color={c} roughness={rough} metalness={metal} emissive={emissive || '#000'} emissiveIntensity={emissive ? ei : 0} />
  </mesh>
);

/* deterministic noise */
export const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* ---------- ground + road ---------- */
export const Ground = ({c = C.ground}) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[800, 800]} /><meshStandardMaterial color={c} roughness={1} /></mesh>
);
export const Road = ({x = 0, z0 = -200, z1 = 60, w = 9, lanes = 2}) => {
  const len = z1 - z0; const dashes = [];
  for (let z = z0; z < z1; z += 6) for (let l = 1; l < lanes; l++) dashes.push([x - w / 2 + (w / lanes) * l, z]);
  return <group>
    <Box p={[x, 0.02, (z0 + z1) / 2]} s={[w, 0.04, len]} c={C.road} rough={0.95} cast={false} />
    <Box p={[x - w / 2 + 0.25, 0.05, (z0 + z1) / 2]} s={[0.18, 0.02, len]} c={C.stripe} cast={false} />
    <Box p={[x + w / 2 - 0.25, 0.05, (z0 + z1) / 2]} s={[0.18, 0.02, len]} c={C.stripe} cast={false} />
    {dashes.map(([dx, dz], i) => <Box key={i} p={[dx, 0.05, dz]} s={[0.16, 0.02, 2.6]} c={C.stripe} cast={false} />)}
  </group>;
};

/* stone pile (lumpy cone) */
export const Pile = ({p = [0, 0, 0], r = 6, h = 5, c = C.stone, seed = 1}) => {
  const geo = useMemo(() => {
    const g = new THREE.ConeGeometry(r, h, 28, 6);
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i); if (y > h / 2 - 0.01) continue;
      const n = 1 + (rnd(i * 3.1 + seed) - 0.5) * 0.12;
      pos.setX(i, pos.getX(i) * n); pos.setZ(i, pos.getZ(i) * n); pos.setY(i, y + (rnd(i + seed * 7) - 0.5) * 0.25);
    }
    g.computeVertexNormals(); return g;
  }, [r, h, seed]);
  return <mesh geometry={geo} position={[p[0], p[1] + h / 2, p[2]]} castShadow receiveShadow><meshStandardMaterial color={c} roughness={1} flatShading /></mesh>;
};

/* rocks scattered */
export const Rocks = ({n = 40, area = [40, 40], center = [0, 0], seed = 3}) => (
  <group>{Array.from({length: n}, (_, i) => {
    const x = center[0] + (rnd(i + seed) - 0.5) * area[0], z = center[1] + (rnd(i * 2.3 + seed) - 0.5) * area[1], sc = 0.3 + rnd(i * 5.7) * 0.9;
    return <mesh key={i} position={[x, sc * 0.35, z]} rotation={[rnd(i) * 3, rnd(i * 9) * 3, 0]} castShadow receiveShadow>
      <dodecahedronGeometry args={[sc, 0]} /><meshStandardMaterial color={rnd(i * 4) > 0.5 ? C.stone : C.stoneD} roughness={1} flatShading /></mesh>;
  })}</group>
);

/* tipper truck, faces +z. load 0..1, tip 0..1 */
export const Truck = ({p = [0, 0, 0], ry = 0, body = C.orange, cab = C.cab, load = 1, tip = 0, wheelSpin = 0, lights = false, plate = 'MH 12'}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {/* chassis */}
    <Box p={[0, 0.9, 0]} s={[2.2, 0.35, 8.4]} c={C.steelD} metal={0.3} rough={0.6} />
    {/* cab */}
    <group position={[0, 0, 3.2]}>
      <Box p={[0, 2.05, 0]} s={[2.5, 2.2, 2.0]} c={cab} rough={0.35} metal={0.15} rad={0.18} />
      <Box p={[0, 2.55, 1.01]} s={[2.2, 0.95, 0.04]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[1.26, 2.5, 0.1]} s={[0.04, 0.8, 1.2]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[-1.26, 2.5, 0.1]} s={[0.04, 0.8, 1.2]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[0, 1.15, 1.05]} s={[2.5, 0.35, 0.15]} c="#2a2a2e" rad={0.06} metal={0.5} rough={0.35} />
      <Box p={[0.85, 1.45, 1.03]} s={[0.4, 0.22, 0.06]} c="#fff6d8" emissive={lights ? '#fff2c0' : undefined} ei={3} />
      <Box p={[-0.85, 1.45, 1.03]} s={[0.4, 0.22, 0.06]} c="#fff6d8" emissive={lights ? '#fff2c0' : undefined} ei={3} />
      <Box p={[0, 3.2, -0.2]} s={[2.3, 0.12, 1.4]} c={body} rad={0.05} />
    </group>
    {/* tipper bed (pivot at rear) */}
    <group position={[0, 1.15, -4.0]} rotation={[tip * 0.75, 0, 0]}>
      <group position={[0, 0, 2.9]}>
        <Box p={[0, 0.15, 0]} s={[2.5, 0.3, 5.8]} c={body} rough={0.55} metal={0.2} />
        <Box p={[1.2, 0.95, 0]} s={[0.14, 1.6, 5.8]} c={body} rough={0.45} metal={0.25} rad={0.05} />
        <Box p={[-1.2, 0.95, 0]} s={[0.14, 1.6, 5.8]} c={body} rough={0.45} metal={0.25} rad={0.05} />
        <Box p={[0, 0.95, 2.86]} s={[2.5, 1.6, 0.12]} c={body} rough={0.55} metal={0.2} />
        <Box p={[0, 0.95, -2.86]} s={[2.5, 1.6, 0.12]} c={body} rough={0.55} metal={0.2} />
        {[-1.8, 0, 1.8].map((z) => <Box key={z} p={[1.27, 0.95, z]} s={[0.04, 1.5, 0.12]} c="#00000033" op={0.25} />)}
        {load > 0 && <mesh position={[0, 1.4, 0]} scale={[1.15, 0.55 * load, 2.7]} castShadow><sphereGeometry args={[1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={C.stone} roughness={1} flatShading /></mesh>}
      </group>
    </group>
    {/* wheels */}
    {[[1.15, 3.0], [-1.15, 3.0], [1.15, -2.2], [-1.15, -2.2], [1.15, -3.5], [-1.15, -3.5]].map(([x, z], i) => (
      <group key={i} position={[x, 0.62, z]} rotation={[wheelSpin, 0, Math.PI / 2]}>
        <Cyl rt={0.62} rb={0.62} h={0.5} c={C.tyre} rough={0.9} seg={20} />
        <Cyl p={[0, x > 0 ? 0.26 : -0.26, 0]} rt={0.3} rb={0.3} h={0.04} c="#b8b8b8" metal={0.7} rough={0.3} seg={12} />
      </group>
    ))}
    {lights && <pointLight position={[0, 1.6, 5.5]} color="#ffe9b0" intensity={30} distance={22} />}
  </group>
);

/* crusher plant: hopper + jaw house + conveyors + frame */
export const Crusher = ({p = [0, 0, 0], ry = 0, belt = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {/* platform legs */}
    {[[-3, -3], [3, -3], [-3, 3], [3, 3]].map(([x, z], i) => <Box key={i} p={[x, 3.5, z]} s={[0.4, 7, 0.4]} c={C.steel} metal={0.5} rough={0.5} />)}
    {[1.5, 4.5].map((y) => <group key={y}><Box p={[0, y, -3]} s={[6.4, 0.25, 0.25]} c={C.steel} metal={0.5} /><Box p={[0, y, 3]} s={[6.4, 0.25, 0.25]} c={C.steel} metal={0.5} /><Box p={[-3, y, 0]} s={[0.25, 0.25, 6.4]} c={C.steel} metal={0.5} /><Box p={[3, y, 0]} s={[0.25, 0.25, 6.4]} c={C.steel} metal={0.5} /></group>)}
    {/* deck */}
    <Box p={[0, 7.1, 0]} s={[7.2, 0.3, 7.2]} c={C.steelD} metal={0.4} />
    {/* jaw house */}
    <Box p={[0, 9.0, 0]} s={[4.6, 3.6, 4.6]} c={C.orange} rough={0.4} metal={0.3} rad={0.15} />
    <Box p={[0, 9.0, 2.32]} s={[3.4, 2.2, 0.06]} c={C.yellow} rough={0.5} />
    {/* hopper (inverted frustum) */}
    <Cyl p={[0, 12.6, 0]} rt={4.2} rb={2.2} h={3.6} c={C.yellow} seg={4} r={[0, Math.PI / 4, 0]} rough={0.55} metal={0.2} />
    {/* railings */}
    {[-3.5, 3.5].map((x) => <Box key={x} p={[x, 7.8, 0]} s={[0.08, 0.08, 7.2]} c={C.yellow} />)}
    {/* walkway stairs */}
    {Array.from({length: 10}, (_, i) => <Box key={i} p={[4.4, 0.35 + i * 0.7, -2.5 + i * 0.5]} s={[1.2, 0.1, 0.5]} c={C.steel} metal={0.5} />)}
    {/* out conveyor */}
    <Conveyor p={[0, 0, 3.2]} len={22} angle={0.36} belt={belt} />
    <Conveyor p={[-3.2, 0, 0]} ry={-Math.PI / 2} len={18} angle={0.4} belt={belt} />
  </group>
);
export const Conveyor = ({p = [0, 0, 0], ry = 0, len = 20, angle = 0.35, belt = 0}) => {
  const h = Math.sin(angle) * len, d = Math.cos(angle) * len;
  return <group position={p} rotation={[0, ry, 0]}>
    <group position={[0, 1.2 + h / 2, d / 2]} rotation={[-angle, 0, 0]}>
      <Box s={[1.4, 0.35, len]} c={C.steelD} metal={0.4} />
      <Box p={[0, 0.2, 0]} s={[1.1, 0.06, len]} c="#232325" rough={0.9} />
      {Array.from({length: 8}, (_, i) => { const z = ((i / 8 + belt) % 1) * len - len / 2; return <mesh key={i} position={[0, 0.38, z]} castShadow><dodecahedronGeometry args={[0.28, 0]} /><meshStandardMaterial color={C.stone} flatShading /></mesh>; })}
      <Box p={[0.75, 0.45, 0]} s={[0.06, 0.6, len]} c={C.yellow} />
    </group>
    {[0.25, 0.55, 0.85].map((f) => <Box key={f} p={[0, (1.2 + h * f) / 2, d * f]} s={[0.25, 1.2 + h * f, 0.25]} c={C.steel} metal={0.5} />)}
  </group>;
};

/* weighbridge / gate cabin with glass + boom barrier */
export const Cabin = ({p = [0, 0, 0], ry = 0, lit = true, boom = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <Box p={[0, 0.2, 0]} s={[4.4, 0.4, 3.6]} c={C.concrete} />
    <Box p={[0, 1.6, 0]} s={[4, 2.4, 3.2]} c={C.white} rough={0.4} rad={0.1} />
    <Box p={[0, 2.0, 1.61]} s={[3.2, 1.3, 0.05]} c={C.glass} rough={0.05} metal={0.3} emissive={lit ? '#ffe7b0' : undefined} ei={0.55} />
    <Box p={[2.01, 2.0, 0]} s={[0.05, 1.3, 2.4]} c={C.glass} rough={0.05} metal={0.3} emissive={lit ? '#ffe7b0' : undefined} ei={0.55} />
    <Box p={[0, 3.0, 0]} s={[4.8, 0.3, 4.0]} c={C.blue} rough={0.4} rad={0.08} />
    <Box p={[0, 0.9, 1.62]} s={[4, 0.18, 0.05]} c={C.blue} />
    {lit && <pointLight position={[0, 2.2, 2.6]} color="#ffdca0" intensity={14} distance={10} />}
    {/* barrier post + boom */}
    <group position={[2.9, 0, 2.6]}>
      <Box p={[0, 0.6, 0]} s={[0.6, 1.2, 0.6]} c={C.yellow} rad={0.06} rough={0.4} />
      <group position={[0, 1.1, 0]} rotation={[0, 0, boom * 1.35]}>
        {Array.from({length: 8}, (_, i) => <Box key={i} p={[0.45 + i * 0.9, 0, 0]} s={[0.9, 0.16, 0.16]} c={i % 2 ? C.white : C.red} rough={0.4} />)}
      </group>
    </group>
    {/* kerb stripes */}
    {Array.from({length: 6}, (_, i) => <Box key={i} p={[-2.2 + i * 0.9, 0.15, 2.3]} s={[0.9, 0.3, 0.4]} c={i % 2 ? '#222' : C.yellow} />)}
  </group>
);

/* lamp post */
export const Lamp = ({p = [0, 0, 0], on = true, h = 7}) => (
  <group position={p}>
    <Cyl p={[0, h / 2, 0]} rt={0.08} rb={0.12} h={h} c={C.steel} metal={0.6} />
    <Box p={[0.6, h, 0]} s={[1.3, 0.12, 0.3]} c={C.steel} />
    <Box p={[1.1, h - 0.1, 0]} s={[0.5, 0.06, 0.25]} c="#fff" emissive={on ? '#fff0c8' : undefined} ei={4} />
    {on && <pointLight position={[1.1, h - 0.4, 0]} color="#ffe2a8" intensity={40} distance={18} />}
  </group>
);

/* hills on the horizon */
export const Hills = () => (
  <group>{Array.from({length: 9}, (_, i) => (
    <mesh key={i} position={[-200 + i * 50, 0, -220 - rnd(i) * 40]} scale={[40 + rnd(i * 3) * 30, 18 + rnd(i * 7) * 22, 20]}>
      <sphereGeometry args={[1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={i % 2 ? '#6d6a7d' : '#7b7487'} roughness={1} />
    </mesh>))}</group>
);

/* ---------- in-world sign board: canvas texture (fonts must be loaded) ---------- */
const drawIcon = (g, n, cx, cy, sz, col) => {
  g.save(); g.translate(cx, cy); const k = sz / 24; g.scale(k, k); g.translate(-12, -12);
  g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 2.6; g.lineCap = 'round'; g.lineJoin = 'round';
  const P = (d) => { const p = new Path2D(d); g.stroke(p); };
  if (n === 'check') { g.beginPath(); g.arc(12, 12, 11, 0, 7); g.fill(); g.strokeStyle = '#0b0d12'; g.lineWidth = 3; P('M6.5 12.5l3.8 3.8L17.5 8.5'); }
  else if (n === 'x') { g.beginPath(); g.arc(12, 12, 11, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 3; P('M8 8l8 8M16 8l-8 8'); }
  else if (n === 'wifiOff') { P('M3 9a14 14 0 0 1 18 0M6 12.5a9 9 0 0 1 12 0M9 16a4 4 0 0 1 6 0'); g.beginPath(); g.arc(12, 19.5, 1.2, 0, 7); g.fill(); g.lineWidth = 3; P('M3.5 3.5l17 17'); }
  else if (n === 'lock') { g.beginPath(); g.roundRect(4.5, 10.5, 15, 10.5, 2.5); g.fill(); P('M8 10.5V7.5a4 4 0 0 1 8 0v3'); }
  else if (n === 'truck') { P('M2.5 6.5h11v9h-11zM13.5 9.5h4l3 3.2v2.8h-7'); g.beginPath(); g.arc(6.5, 17, 1.8, 0, 7); g.arc(16.5, 17, 1.8, 0, 7); g.fill(); }
  else if (n === 'phone') { P('M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2'); }
  else if (n === 'clock') { g.beginPath(); g.arc(12, 12, 9.5, 0, 7); g.stroke(); P('M12 7v5l3.5 2'); }
  else if (n === 'up') { P('M12 20V5M5.5 11.5L12 5l6.5 6.5'); }
  else if (n === 'down') { P('M12 4v15M5.5 12.5L12 19l6.5-6.5'); }
  else if (n === 'dot') { g.beginPath(); g.arc(12, 12, 6, 0, 7); g.fill(); }
  else if (n === 'cam') { g.beginPath(); g.roundRect(2.5, 7, 19, 13, 3); g.stroke(); P('M8 7l1.8-3h4.4L16 7'); g.beginPath(); g.arc(12, 13.5, 3.8, 0, 7); g.stroke(); }
  else if (n === 'user') { g.beginPath(); g.arc(12, 8, 4, 0, 7); g.fill(); P('M4.5 21c0-4.5 3.4-7 7.5-7s7.5 2.5 7.5 7'); }
  else if (n === 'rupee') { P('M7 5h10M7 9h10M7 5h3a4 4 0 0 1 0 8H7l7 7'); }
  g.restore();
};
const roundRect = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
/* rows: [{t, size, color, weight, align, bg}] drawn top-down */
export const drawBoard = (w, h, rows, {bg = '#0d0f14', border = '#ffffff22', font = 'Anek', pad = 48, radius = 36} = {}) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  roundRect(g, 4, 4, w - 8, h - 8, radius); g.fillStyle = bg; g.fill(); g.lineWidth = 6; g.strokeStyle = border; g.stroke();
  let y = pad;
  for (const r of rows) {
    const sz = r.size || 56; if (r.gap) { y += r.gap; continue; }
    if (r.bg) { roundRect(g, pad - 16, y - 6, w - 2 * pad + 32, sz * 1.3, 14); g.fillStyle = r.bg; g.fill(); }
    g.font = `${r.weight || 600} ${sz}px "${font}"`; g.fillStyle = r.color || '#fff'; g.textBaseline = 'top';
    g.textAlign = r.align || 'left';
    let x = r.align === 'center' ? w / 2 : r.align === 'right' ? w - pad : pad;
    if (r.icon) { drawIcon(g, r.icon, x + sz * 0.45, y + sz * 0.62, sz * 0.82, r.iconColor || r.color || '#fff'); x += sz * 1.15; }
    g.fillText(r.t, x, y + sz * 0.12);
    if (r.right) { g.textAlign = 'right'; g.fillStyle = r.rightColor || r.color || '#fff'; g.fillText(r.right, w - pad, y + sz * 0.12); }
    if (r.strike) { const tw = g.measureText(r.t).width; g.strokeStyle = r.strike; g.lineWidth = sz * 0.09; g.beginPath(); g.moveTo(x - 6, y + sz * 0.68); g.lineTo(x + tw + 6, y + sz * 0.6); g.stroke(); }
    if (r.line) { g.strokeStyle = r.line; g.lineWidth = 2; g.beginPath(); g.moveTo(pad - 10, y + sz * 1.38); g.lineTo(w - pad + 10, y + sz * 1.38); g.stroke(); }
    y += sz * (r.lh || 1.45);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
/* wait for webfonts before drawing canvas text */
export const useFontsReady = (spec = '600 40px "Anek"') => {
  const [ok, setOk] = useState(() => typeof document !== 'undefined' && document.fonts.check(spec));
  const [h] = useState(() => (ok ? null : delayRender('board-fonts', {timeoutInMilliseconds: 60000})));
  useEffect(() => {
    if (ok) return;
    let alive = true;
    const tick = () => { if (!alive) return; if (document.fonts.check(spec)) { setOk(true); continueRender(h); } else setTimeout(tick, 50); };
    tick(); return () => { alive = false; };
  }, []);
  return ok;
};
export const Board = ({p = [0, 0, 0], r = [0, 0, 0], w = 6, px = 1024, rows, opts, scale = 1, post = 0, glow = 1.05, face}) => {
  const {camera} = useThree();
  const ph = Math.round(px * (opts?.aspect || 0.62));
  const ready = useFontsReady();
  const tex = useMemo(() => drawBoard(px, ph, rows, opts), [JSON.stringify(rows), JSON.stringify(opts || {}), px, ph, ready]);
  useEffect(() => () => tex.dispose(), [tex]);
  const h = w * ph / px;
  const rot = face ? [0, Math.atan2(camera.position.x - p[0], camera.position.z - p[2]), 0] : r;
  if (scale <= 0.001) return null;
  return <group position={p} rotation={rot} scale={scale}>
    <mesh castShadow><planeGeometry args={[w, h]} /><meshBasicMaterial map={tex} transparent side={THREE.DoubleSide} color={new THREE.Color(...Array(3).fill(glow * (opts?.bg === '#fbf6e9' ? 0.84 : 1)))} /></mesh>
    {post > 0 && <Box p={[0, -h / 2 - post / 2, -0.05]} s={[0.18, post, 0.18]} c={C.steel} metal={0.6} />}
  </group>;
};

/* ---------- textured ground (dust variation) ---------- */
const groundTex = (base) => {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) {
    const x = rnd(i) * 512, y = rnd(i * 1.7) * 512, r = 1 + rnd(i * 3.3) * 10, a = 0.03 + rnd(i * 5.1) * 0.07;
    g.fillStyle = rnd(i * 7.7) > 0.5 ? `rgba(255,255,255,${a})` : `rgba(60,40,20,${a})`; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(60, 60); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
export const DustGround = ({c = C.ground}) => {
  const tex = useMemo(() => groundTex(c), [c]);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[900, 900]} /><meshStandardMaterial map={tex} roughness={1} /></mesh>;
};

/* ---------- people (stylised) ---------- */
export const Person = ({p = [0, 0, 0], ry = 0, shirt = '#3c6fd8', pants = '#2b2b33', skin = '#b07a55', cap, seated = 0, arm = 0, mustache = true, scale = 1, hair = '#1b1512'}) => {
  const hip = lerp(1.0, 0.55, seated);
  return <group position={p} rotation={[0, ry, 0]} scale={scale}>
    {/* legs */}
    {[-0.17, 0.17].map((x) => <group key={x} position={[x, hip, 0]} rotation={[-seated * Math.PI / 2, 0, 0]}>
      <mesh position={[0, -0.5, 0]} castShadow><capsuleGeometry args={[0.13, 0.75, 4, 10]} /><meshStandardMaterial color={pants} roughness={0.85} /></mesh>
    </group>)}
    {seated > 0.5 && [-0.17, 0.17].map((x) => <mesh key={'s' + x} position={[x, 0.28, 0.5]} castShadow><capsuleGeometry args={[0.12, 0.42, 4, 8]} /><meshStandardMaterial color={pants} /></mesh>)}
    {/* torso */}
    <mesh position={[0, hip + 0.55, 0]} castShadow><capsuleGeometry args={[0.3, 0.6, 6, 14]} /><meshStandardMaterial color={shirt} roughness={0.8} /></mesh>
    {/* arms */}
    {[-1, 1].map((sd) => <group key={sd} position={[sd * 0.38, hip + 0.95, 0]} rotation={[-(sd > 0 ? arm : arm * 0.6), 0, sd * 0.12]}>
      <mesh position={[0, -0.38, 0]} castShadow><capsuleGeometry args={[0.09, 0.6, 4, 8]} /><meshStandardMaterial color={shirt} roughness={0.8} /></mesh>
      <mesh position={[0, -0.78, 0]}><sphereGeometry args={[0.09, 10, 8]} /><meshStandardMaterial color={skin} /></mesh>
    </group>)}
    {/* head */}
    <mesh position={[0, hip + 1.32, 0]} castShadow><sphereGeometry args={[0.24, 20, 16]} /><meshStandardMaterial color={skin} roughness={0.7} /></mesh>
    <mesh position={[0, hip + 1.42, -0.03]} scale={[1.02, 0.7, 1.02]}><sphereGeometry args={[0.245, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={hair} roughness={0.9} /></mesh>
    {[-0.085, 0.085].map((x) => <mesh key={'e' + x} position={[x, hip + 1.36, 0.215]}><sphereGeometry args={[0.035, 10, 8]} /><meshStandardMaterial color="#14100d" roughness={0.3} /></mesh>)}
    {[-0.085, 0.085].map((x) => <Box key={'b' + x} p={[x, hip + 1.43, 0.21]} s={[0.1, 0.025, 0.03]} c={hair} cast={false} />)}
    {mustache && <Box p={[0, hip + 1.24, 0.225]} s={[0.18, 0.04, 0.03]} c="#1a1410" cast={false} />}
    {cap && <mesh position={[0, hip + 1.52, 0]} castShadow><cylinderGeometry args={[0.2, 0.25, 0.2, 18]} /><meshStandardMaterial color={cap} roughness={0.7} /></mesh>}
  </group>;
};

/* ---------- house (cutaway room, open towards +z) ---------- */
export const Room = ({p = [0, 0, 0], w = 12, d = 9, h = 4.2, wall = '#e8dccb', floor = '#9b7653', night = true}) => (
  <group position={p}>
    <Box p={[0, -0.05, 0]} s={[w, 0.1, d]} c={floor} rough={0.6} />
    <Box p={[0, h / 2, -d / 2]} s={[w, h, 0.2]} c={wall} rough={0.9} />
    <Box p={[-w / 2, h / 2, 0]} s={[0.2, h, d]} c={wall} rough={0.9} />
    <Box p={[w / 2, h / 2, 0]} s={[0.2, h, d]} c={wall} rough={0.9} />
    {night && <Box p={[0, h + 0.05, 0]} s={[w, 0.1, d]} c={wall} rough={0.9} cast={false} />}
    {/* window with night sky */}
    <Box p={[-2.5, 2.4, -d / 2 + 0.12]} s={[2.6, 1.7, 0.05]} c={night ? '#0e1535' : '#9cc8f2'} emissive={night ? '#1a2550' : '#9cc8f2'} ei={0.6} cast={false} />
    <Box p={[-2.5, 2.4, -d / 2 + 0.15]} s={[0.08, 1.7, 0.05]} c="#5a3d26" cast={false} />
    <Box p={[-2.5, 1.5, -d / 2 + 0.2]} s={[2.9, 0.1, 0.25]} c="#5a3d26" cast={false} />
    {/* skirting + wall clock */}
    <Box p={[0, 0.12, -d / 2 + 0.12]} s={[w, 0.24, 0.05]} c="#6d5038" cast={false} />
  </group>
);
export const Table = ({p = [0, 0, 0], w = 3.2, d = 1.6, h = 1.0, c = '#7a4f30', plates = 4}) => (
  <group position={p}>
    <Box p={[0, h, 0]} s={[w, 0.1, d]} c={c} rough={0.35} rad={0.04} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => <Box key={i} p={[x * (w / 2 - 0.12), h / 2, z * (d / 2 - 0.12)]} s={[0.1, h, 0.1]} c={c} />)}
    {Array.from({length: plates}, (_, i) => { const x = -w / 2 + 0.5 + (i % 2 ? 0 : 0) + (Math.floor(i / 2)) * (w - 1), z = i % 2 ? 0.45 : -0.45;
      return <group key={i} position={[x, h + 0.07, z]}><Cyl rt={0.28} rb={0.22} h={0.04} c="#f4f1ea" rough={0.3} /><Cyl p={[0.0, 0.05, 0]} rt={0.12} rb={0.12} h={0.06} c="#e6a23a" /></group>; })}
  </group>
);
export const Chair = ({p = [0, 0, 0], ry = 0, c = '#6a4329'}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <Box p={[0, 0.55, 0]} s={[0.6, 0.08, 0.6]} c={c} />
    <Box p={[0, 1.0, -0.27]} s={[0.6, 0.9, 0.07]} c={c} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => <Box key={i} p={[x * 0.25, 0.27, z * 0.25]} s={[0.06, 0.55, 0.06]} c={c} />)}
  </group>
);
export const HangLamp = ({p = [0, 3.6, 0], on = true, color = '#ffd59a', intensity = 30}) => (
  <group position={p}>
    <Cyl p={[0, 0.5, 0]} rt={0.01} rb={0.01} h={1} c="#222" />
    <Cyl rt={0.15} rb={0.45} h={0.35} c="#2a2a2a" seg={20} />
    <mesh position={[0, -0.15, 0]}><sphereGeometry args={[0.13, 12, 8]} /><meshStandardMaterial color="#fff" emissive={color} emissiveIntensity={on ? 4 : 0} /></mesh>
    {on && <pointLight position={[0, -0.35, 0]} color={color} intensity={intensity} distance={14} castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} />}
  </group>
);
/* paper slip stack */
export const Papers = ({p = [0, 0, 0], n = 8, seed = 1, spread = 0.6}) => (
  <group position={p}>{Array.from({length: n}, (_, i) => (
    <Box key={i} p={[(rnd(i + seed) - 0.5) * spread, 0.02 + i * 0.025, (rnd(i * 2 + seed) - 0.5) * spread]} r={[0, (rnd(i * 3 + seed) - 0.5) * 1.2, 0]} s={[0.42, 0.02, 0.6]}
      c={i % 3 === 0 ? '#fff6c8' : i % 3 === 1 ? '#ffffff' : '#ffe1e1'} rough={0.9} />))}</group>
);
export const Book = ({p = [0, 0, 0], r = [0, 0, 0], c = '#8e2b2b'}) => (
  <group position={p} rotation={r}><Box s={[0.7, 0.14, 0.95]} c={c} rough={0.7} /><Box p={[0.02, 0, 0]} s={[0.66, 0.1, 0.93]} c="#f3efe4" /></group>
);
export const PhoneProp = ({p = [0, 0, 0], r = [0, 0, 0], glow = 1, color = '#3bd16f'}) => (
  <group position={p} rotation={r}>
    <Box s={[0.36, 0.04, 0.7]} c="#111" rough={0.3} metal={0.4} />
    <Box p={[0, 0.025, 0]} s={[0.32, 0.01, 0.64]} c="#000" emissive={color} ei={glow * 1.6} cast={false} />
  </group>
);
/* desk with monitor-tablet + printer (cabin interior) */
export const Printer = ({p = [0, 0, 0], out = 0}) => (
  <group position={p}>
    <Box p={[0, 0.2, 0]} s={[0.8, 0.4, 0.6]} c="#2c2f36" rough={0.35} rad={0.06} />
    <Box p={[0, 0.41, -0.05]} s={[0.6, 0.02, 0.3]} c="#111" />
    {out > 0 && <Box p={[0, 0.42, 0.3 + out * 0.4]} r={[-0.15, 0, 0]} s={[0.5, 0.01, out * 0.8]} c="#ffffff" rough={0.9} emissive="#ffffff" ei={0.15} />}
  </group>
);
/* quarry pit: terraced rings going down */
export const Quarry = ({p = [0, 0, 0]}) => (
  <group position={p}>
    {[0, 1, 2, 3].map((i) => <mesh key={i} position={[0, -i * 2.2 - 1.1, 0]} receiveShadow castShadow>
      <cylinderGeometry args={[30 - i * 6, 30 - i * 6, 2.2, 48, 1, true]} /><meshStandardMaterial color={i % 2 ? '#8c8174' : '#9b8f80'} roughness={1} side={THREE.DoubleSide} flatShading /></mesh>)}
    {[0, 1, 2, 3].map((i) => <mesh key={'f' + i} position={[0, -i * 2.2 - 2.2 + 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <ringGeometry args={[24 - i * 6, 30 - i * 6, 48]} /><meshStandardMaterial color="#a69a8a" roughness={1} flatShading /></mesh>)}
    <mesh position={[0, -8.8, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><circleGeometry args={[7, 48]} /><meshStandardMaterial color="#6f8a8f" roughness={0.3} metalness={0.2} /></mesh>
  </group>
);
/* simple house exterior */
export const House = ({p = [0, 0, 0], lit = true}) => (
  <group position={p}>
    <Box p={[0, 2.2, 0]} s={[10, 4.4, 8]} c="#efe4cf" rough={0.9} rad={0.12} />
    <mesh position={[0, 5.4, 0]} rotation={[0, Math.PI / 4, 0]} castShadow><coneGeometry args={[7.6, 2.6, 4]} /><meshStandardMaterial color="#9a3b2b" roughness={0.8} /></mesh>
    {[-2.8, 2.8].map((x) => <Box key={x} p={[x, 2.6, 4.02]} s={[1.6, 1.4, 0.05]} c="#ffd38a" emissive={lit ? '#ffc56b' : undefined} ei={1.6} cast={false} />)}
    <Box p={[0, 1.2, 4.02]} s={[1.4, 2.4, 0.06]} c="#5a3a22" />
    <Box p={[0, 0.15, 5]} s={[12, 0.3, 2]} c="#b9b1a3" />
    {lit && <pointLight position={[0, 3, 6]} color="#ffcf88" intensity={25} distance={14} />}
  </group>
);
/* tree */
export const Tree = ({p = [0, 0, 0], s = 1, c = '#3f6b3a'}) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 1.5, 0]} rt={0.18} rb={0.28} h={3} c="#5b3b24" />
    <mesh position={[0, 4, 0]} castShadow><icosahedronGeometry args={[1.8, 0]} /><meshStandardMaterial color={c} roughness={0.9} flatShading /></mesh>
    <mesh position={[0.8, 3.4, 0.4]} castShadow><icosahedronGeometry args={[1.2, 0]} /><meshStandardMaterial color={c} roughness={0.9} flatShading /></mesh>
  </group>
);

/* ---------- look: environment reflections + post (AO, bloom, SMAA, vignette) ---------- */
export const Env = ({intensity = 0.45}) => {
  const {gl, scene} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const t = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return t; }, [gl]);
  scene.environment = env; scene.environmentIntensity = intensity;
  useEffect(() => () => env.dispose(), [env]);
  return null;
};
export const Post = ({ao = 1, bloom = 0.8, thr = 0.82, vig = 0.45, aoRadius = 2.2}) => (
  <EffectComposer multisampling={0} disableNormalPass>
    {ao > 0 ? <N8AO aoRadius={aoRadius} intensity={2.6 * ao} distanceFalloff={1.2} quality="performance" halfRes aoSamples={8} denoiseSamples={4} /> : <></>}
    <Bloom intensity={bloom} luminanceThreshold={thr} luminanceSmoothing={0.2} mipmapBlur radius={0.7} />
    <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
    <BrightnessContrast brightness={0.0} contrast={0.12} />
    <HueSaturation saturation={0.12} />
    <SMAA />
    <Vignette offset={0.32} darkness={vig} />
  </EffectComposer>
);
/* floating dust motes catching the light */
export const Dust = ({t = 0, n = 260, area = [60, 16, 60], center = [0, 0, 0], color = '#ffe2b8', size = 0.09, op = 0.55}) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(); const a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { a[i * 3] = (rnd(i * 1.3) - 0.5) * area[0]; a[i * 3 + 1] = rnd(i * 2.9) * area[1]; a[i * 3 + 2] = (rnd(i * 4.7) - 0.5) * area[2]; }
    g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g;
  }, [n]);
  useEffect(() => () => geo.dispose(), [geo]);
  return <points geometry={geo} position={[center[0] + Math.sin(t * 0.3) * 1.2, center[1] + (t * 0.25) % 2, center[2] + t * 0.4 % 3]}>
    <pointsMaterial color={color} size={size} sizeAttenuation transparent opacity={op} depthWrite={false} />
  </points>;
};
