/*
 * WORLD3D style — real 3D scenes (three.js via @remotion/three), cinematic dusk lighting, moving cameras,
 * in-world sign boards (canvas textures), bold caption words. First used by reels/crusherdesk-3d.
 */
import React, {useMemo, useState, useEffect} from 'react';
import {delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';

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
  gr.addColorStop(0, top); gr.addColorStop(0.55, mid); gr.addColorStop(1, bot);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
export const SKIES = {
  dusk: ['#27396b', '#7d7fa8', '#f3b386'],
  night: ['#070b1c', '#18224a', '#3d3f66'],
  day: ['#4f8fd8', '#a9cdf0', '#e8eef2'],
};
export const Sky = ({kind = 'dusk'}) => {
  const tex = useMemo(() => skyTex(...SKIES[kind]), [kind]);
  return <mesh scale={[-1, 1, 1]}><sphereGeometry args={[400, 32, 16]} /><meshBasicMaterial map={tex} side={THREE.BackSide} fog={false} /></mesh>;
};
export const Lights = ({kind = 'dusk'}) => {
  const sun = kind === 'night' ? ['#8ea2ff', 0.5] : kind === 'day' ? ['#fff6e5', 2.6] : ['#ffc78f', 2.2];
  return <>
    <hemisphereLight args={[kind === 'night' ? '#30407a' : '#b8c6ff', '#6b5a44', kind === 'night' ? 0.55 : 1.0]} />
    <directionalLight position={[-40, 38, 26]} color={sun[0]} intensity={sun[1]} castShadow
      shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-camera-left={-60} shadow-camera-right={60}
      shadow-camera-top={60} shadow-camera-bottom={-60} shadow-camera-far={200} shadow-bias={-0.0004} />
  </>;
};
export const Fog = ({kind = 'dusk'}) => <fog attach="fog" args={[kind === 'night' ? '#1a2045' : kind === 'day' ? '#cfe0ef' : '#b9a6a8', 60, 260]} />;

/* ---------- primitives ---------- */
export const Box = ({p = [0, 0, 0], s = [1, 1, 1], c = '#ccc', r = [0, 0, 0], rough = 0.8, metal = 0.05, emissive, ei = 1, cast = true, recv = true, op}) => (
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
      <Box p={[0, 2.05, 0]} s={[2.5, 2.2, 2.0]} c={cab} rough={0.45} metal={0.1} />
      <Box p={[0, 2.55, 1.01]} s={[2.2, 0.95, 0.04]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[1.26, 2.5, 0.1]} s={[0.04, 0.8, 1.2]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[-1.26, 2.5, 0.1]} s={[0.04, 0.8, 1.2]} c="#1b2a3a" rough={0.1} metal={0.6} />
      <Box p={[0, 1.15, 1.05]} s={[2.5, 0.35, 0.15]} c="#2a2a2e" />
      <Box p={[0.85, 1.45, 1.03]} s={[0.4, 0.22, 0.06]} c="#fff6d8" emissive={lights ? '#fff2c0' : undefined} ei={3} />
      <Box p={[-0.85, 1.45, 1.03]} s={[0.4, 0.22, 0.06]} c="#fff6d8" emissive={lights ? '#fff2c0' : undefined} ei={3} />
      <Box p={[0, 3.2, -0.2]} s={[2.3, 0.12, 1.4]} c={body} />
    </group>
    {/* tipper bed (pivot at rear) */}
    <group position={[0, 1.15, -4.0]} rotation={[tip * 0.75, 0, 0]}>
      <group position={[0, 0, 2.9]}>
        <Box p={[0, 0.15, 0]} s={[2.5, 0.3, 5.8]} c={body} rough={0.55} metal={0.2} />
        <Box p={[1.2, 0.95, 0]} s={[0.12, 1.6, 5.8]} c={body} rough={0.55} metal={0.2} />
        <Box p={[-1.2, 0.95, 0]} s={[0.12, 1.6, 5.8]} c={body} rough={0.55} metal={0.2} />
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
    <Box p={[0, 9.0, 0]} s={[4.6, 3.6, 4.6]} c={C.orange} rough={0.5} metal={0.25} />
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
    <Box p={[0, 1.6, 0]} s={[4, 2.4, 3.2]} c={C.white} rough={0.5} />
    <Box p={[0, 2.0, 1.61]} s={[3.2, 1.3, 0.05]} c={C.glass} rough={0.05} metal={0.3} emissive={lit ? '#ffe7b0' : undefined} ei={0.55} />
    <Box p={[2.01, 2.0, 0]} s={[0.05, 1.3, 2.4]} c={C.glass} rough={0.05} metal={0.3} emissive={lit ? '#ffe7b0' : undefined} ei={0.55} />
    <Box p={[0, 3.0, 0]} s={[4.8, 0.3, 4.0]} c={C.blue} rough={0.5} />
    <Box p={[0, 0.9, 1.62]} s={[4, 0.18, 0.05]} c={C.blue} />
    {lit && <pointLight position={[0, 2.2, 2.6]} color="#ffdca0" intensity={14} distance={10} />}
    {/* barrier post + boom */}
    <group position={[2.9, 0, 2.6]}>
      <Box p={[0, 0.6, 0]} s={[0.6, 1.2, 0.6]} c={C.yellow} />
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
const roundRect = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
/* rows: [{t, size, color, weight, align, bg}] drawn top-down */
export const drawBoard = (w, h, rows, {bg = '#0d0f14', border = '#ffffff22', font = 'Anek Devanagari', pad = 48, radius = 36} = {}) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  roundRect(g, 4, 4, w - 8, h - 8, radius); g.fillStyle = bg; g.fill(); g.lineWidth = 6; g.strokeStyle = border; g.stroke();
  let y = pad;
  for (const r of rows) {
    const sz = r.size || 56; if (r.gap) { y += r.gap; continue; }
    if (r.bg) { roundRect(g, pad - 16, y - 6, w - 2 * pad + 32, sz * 1.3, 14); g.fillStyle = r.bg; g.fill(); }
    g.font = `${r.weight || 700} ${sz}px "${font}"`; g.fillStyle = r.color || '#fff'; g.textBaseline = 'top';
    g.textAlign = r.align || 'left';
    const x = r.align === 'center' ? w / 2 : r.align === 'right' ? w - pad : pad;
    g.fillText(r.t, x, y + sz * 0.12);
    if (r.right) { g.textAlign = 'right'; g.fillStyle = r.rightColor || r.color || '#fff'; g.fillText(r.right, w - pad, y + sz * 0.12); }
    y += sz * (r.lh || 1.45);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
/* wait for webfonts before drawing canvas text */
export const useFontsReady = (spec = '700 40px "Anek Devanagari"') => {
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
export const Board = ({p = [0, 0, 0], r = [0, 0, 0], w = 6, px = 1024, rows, opts, scale = 1, post = 0, glow = 0.9}) => {
  const ph = Math.round(px * (opts?.aspect || 0.62));
  const ready = useFontsReady();
  const tex = useMemo(() => drawBoard(px, ph, rows, opts), [JSON.stringify(rows), px, ph, ready]);
  const h = w * ph / px;
  return <group position={p} rotation={r} scale={scale}>
    <mesh castShadow><planeGeometry args={[w, h]} /><meshStandardMaterial map={tex} transparent emissive="#ffffff" emissiveMap={tex} emissiveIntensity={glow} roughness={0.6} side={THREE.DoubleSide} /></mesh>
    {post > 0 && <Box p={[0, -h / 2 - post / 2, -0.05]} s={[0.18, post, 0.18]} c={C.steel} metal={0.6} />}
  </group>;
};
