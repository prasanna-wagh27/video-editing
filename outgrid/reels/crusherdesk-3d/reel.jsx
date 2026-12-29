/*
 * CrusherDesk 3D — Outgrid Labs reel in the WORLD3D style (shared/world3d.jsx): real 3D scenes (three.js),
 * moving cameras, in-world sign boards, bold Marathi captions. Font: Anek Devanagari everywhere.
 * Story: Patil's stone crusher, 9 PM paper chaos, mismatched trips/cash, ₹2-3 lakh loss → CrusherDesk.
 * Truck numbers, names and amounts are illustrative.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {Mark, WA_D} from '../../shared/kit.jsx';
import {
  C, Cam, Sky, Lights, Fog, DustGround, Road, Pile, Rocks, Truck, Crusher, Cabin, Lamp, Hills, Board, Box, Cyl,
  Person, Room, Table, Chair, HangLamp, Papers, Book, PhoneProp, Printer, Quarry, House, Tree, Env, Post, Dust, lerp, ease, eOut, clamp01, rnd,
} from '../../shared/world3d.jsx';
import {CAPS} from './captions.js';

const W = 1080, H = 1920, FPS = 30;
const GLS = 0.6667;   // 3D layer renders at 720x1280 (software GL), UI/captions stay at 1080x1920
const FONT = 'Anek, sans-serif';
const Y = '#FFC52E', GRN = '#2FBF5B', RED = '#FF4D4D';
const PHONE = '80109 50380';

/* ---------- timing from the aligned captions ---------- */
const CI = (i) => (i <= 6 ? i : i + 1);                       // script line -> caption chunk (line 6 is split in two)
const L = (i) => CAPS[CI(i)].words[0].t / FPS;                    // start of caption line i (s)
const WT = (i, j) => { const c = CAPS[CI(i)]; return c.words[Math.min(j, c.words.length - 1)].t / FPS; }; // word j of line i
const VO_END = CAPS[CAPS.length - 1].b / FPS;
const TOTAL_S = Math.ceil((VO_END + 2.4) * FPS) / FPS;

/* animation helpers (seconds) */
const k01 = (t, a, b) => clamp01((t - a) / (b - a));
const backOut = (x) => { x = clamp01(x); const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const popAt = (t, t0, d = 0.38) => (t < t0 ? 0 : backOut((t - t0) / d));
const outAt = (t, t0, d = 0.25) => 1 - eOut((t - t0) / d);
const V3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const camMove = (k, from, to, fov = 40) => <Cam pos={V3(from[0], to[0], ease(k))} look={V3(from[1], to[1], ease(k))} fov={fov} />;
const fmt = (n) => Math.round(n).toLocaleString('en-IN');
const mr = (n) => String(n).replace(/[0-9]/g, (d) => '०१२३४५६७८९'[d]);

/* dark board preset (reference look) */
const DARK = {bg: 'rgba(12,14,20,0.94)', border: 'rgba(255,255,255,0.16)'};
const PAPER = {bg: '#fbf6e9', border: '#d8cdb4'};

/* ---------- shared sets ---------- */
const PATIL = {shirt: '#f4f1ea', pants: '#e8e2d4', cap: '#fbfaf6', skin: '#a8714c'};
const truckZ = (t, off, speed = 7, len = 150) => ((t * speed + off) % len) - len / 2;

const Plant = ({t, kind = 'dusk', trucks = true, boom = 0, cabinSign, lampsOn = true}) => <>
  <Sky kind={kind} /><Fog kind={kind} /><Lights kind={kind} />
  <DustGround /><Hills />
  <Road x={10} z0={-220} z1={120} />
  <Crusher p={[-8, 0, -6]} belt={t * 0.12} />
  <Pile p={[-9, 0, 21]} r={7} h={6} seed={2} />
  <Pile p={[-30, 0, -2]} r={6.5} h={5.5} seed={5} c="#a49a8c" />
  <Pile p={[-26, 0, 22]} r={5} h={4} seed={9} c="#8f8578" />
  <Rocks n={70} area={[60, 60]} center={[-12, 6]} />
  <Cabin p={[3, 0, 14]} boom={boom} lit={kind !== 'day'} />
  {cabinSign}
  {trucks && <>
    <Truck p={[11.6, 0, truckZ(t, 20)]} wheelSpin={t * 4} lights={kind !== 'day'} />
    <Truck p={[11.6, 0, truckZ(t, 95)]} body="#2c7be5" wheelSpin={t * 4} lights={kind !== 'day'} />
    <Truck p={[8.4, 0, -truckZ(t, 50)]} ry={Math.PI} body={C.yellow} load={0} wheelSpin={-t * 4} lights={kind !== 'day'} />
  </>}
  {[[6, 10], [6, -18], [15, 32], [15, -40], [6, -60]].map(([x, z], i) => <Lamp key={i} p={[x, 0, z]} on={lampsOn && kind !== 'day'} />)}
  {[[-40, -30], [-48, 10], [30, -50], [34, 40], [-20, 50]].map(([x, z], i) => <Tree key={i} p={[x, 0, z]} s={1.2 + rnd(i) * 0.6} />)}
  <Dust t={t} center={[-4, 0, 10]} color={kind === 'night' ? '#cfd8ff' : '#ffe2b8'} op={kind === 'day' ? 0.35 : 0.6} />
</>;

const Home = ({kind = 'night', family = true, patilAtTable = false, lampOn = true}) => <>
  <color attach="background" args={['#0b0f22']} />
  <ambientLight intensity={0.18} />
  <hemisphereLight args={['#5a6bb0', '#3a2a1a', 0.35]} />
  <Room p={[0, 0, 0]} />
  <HangLamp p={[0, 3.7, 0]} on={lampOn} intensity={28} />
  <Table p={[0, 0, 0]} />
  {[[-0.9, -1.15, 0], [0.9, -1.15, 0], [-0.9, 1.15, Math.PI], [0.9, 1.15, Math.PI]].map(([x, z, ry], i) => <Chair key={i} p={[x, 0, z]} ry={ry} />)}
  {family && <>
    <Person p={[-0.9, 0, -1.05]} seated={1} shirt="#c0392b" pants="#7b2a24" skin="#b07a55" mustache={false} hair="#120c0a" arm={0.9} />
    <Person p={[0.9, 0, -1.05]} seated={1} shirt="#2e86de" pants="#1f3d6b" skin="#b98260" mustache={false} scale={0.78} arm={0.9} />
    <Person p={[-0.9, 0, 1.05]} ry={Math.PI} seated={1} shirt="#f1c40f" pants="#5b4a1a" skin="#b98260" mustache={false} scale={0.72} arm={0.9} />
  </>}
  {patilAtTable && <Person p={[0.9, 0, 1.05]} ry={Math.PI} seated={1} {...PATIL} arm={0.9} />}
  {/* side desk (work corner) */}
  <Box p={[4.4, 0.95, -2.6]} s={[2.6, 0.1, 1.4]} c="#5e3b22" />
  {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z], i) => <Box key={i} p={[4.4 + x * 1.2, 0.47, -2.6 + z * 0.6]} s={[0.08, 0.95, 0.08]} c="#5e3b22" />)}
</>;

/* ---------- SHOTS ---------- */
/* each: [key, startLine, ({t, lt, d, a}) => {world, ui}] — a = shot start (s) */
const SHOTS = [
  /* 1 — Patil */
  ['intro', 0, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[3.4, 2.6, 28.8], [2.0, 3.4, 23.6]], [[5.6, 3.6, 33.5], [2, 4.2, 23.2]], 42)}
      <Plant t={t} kind="dusk" />
      <Person p={[2, 0, 24]} ry={0.35} {...PATIL} />
      <Board p={[2.2, 4.6, 23.8]} face w={2.4} scale={popAt(t, 0.25)} opts={{...DARK, aspect: 0.36}} rows={[
        {t: 'पाटील', size: 120, weight: 700, lh: 1.15}, {t: 'स्टोन क्रशर मालक', size: 66, color: '#aab3c2', weight: 500}]} />
    </>,
  })],
  /* 2 — 40 trucks a day */
  ['trucks', 1, ({t, lt, d}) => {
    const n = Math.round(40 * eOut(k01(t, WT(2, 1) - 0.2, WT(2, 1) + 1.0)));
    return {world: <>
      {camMove(lt / d, [[40, 22, 60], [2, 6, 10]], [[28, 14, 44], [3, 7, 14]], 42)}
      <Plant t={t} kind="dusk" boom={0.5 + 0.5 * Math.sin(t * 2)} />
      <Board p={[3, 9.8, 17]} face w={6.4} post={6.5} scale={popAt(t, L(1) + 0.1)} opts={{...DARK, aspect: 0.6}} rows={[
        {t: 'आजचे डिस्पॅच', size: 62, color: '#aab3c2', weight: 500},
        {t: `${mr(n)} गाड्या`, size: 170, weight: 700, lh: 1.2},
        {t: 'माल बाहेर', size: 58, color: GRN, weight: 600, icon: 'up', iconColor: GRN}]} />
    </>};
  }],
  /* 3 — business is booming... or so he thinks */
  ['jorat', 4, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[-24, 4, 32], [-6, 8, 2]], [[-16, 3, 25], [-5, 9, 4]], 50)}
      <Plant t={t} kind="dusk" />
      <Board p={[-3, 10, 7]} face w={6} scale={popAt(t, L(4) + 0.05) * outAt(t, L(5) - 0.1)} opts={{...DARK, aspect: 0.32}} rows={[
        {t: 'धंदा जोरात', size: 110, weight: 700, color: GRN, icon: 'up', iconColor: GRN}]} />
      <Board p={[-3, 10, 7]} face w={2.6} scale={popAt(t, L(5))} opts={{bg: Y, border: '#00000022', aspect: 0.7, pad: 40}} rows={[
        {t: '?', size: 520, weight: 700, color: '#111', align: 'center', lh: 1}]} />
    </>,
  })],
  /* 4 — 9 PM, house at night */
  ['night', 6, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[12, 4, 38], [0, 4.6, 0]], [[6, 3.4, 26], [0, 4.6, 2]], 44)}
      <Sky kind="night" /><Fog kind="night" near={40} far={200} /><Lights kind="night" />
      <DustGround c="#6d6455" /><Hills />
      <House p={[0, 0, 0]} />
      {[[-12, -4], [12, -6], [-16, 8]].map(([x, z], i) => <Tree key={i} p={[x, 0, z]} s={1.3} c="#22351f" />)}
      <Board p={[-1.5, 9.2, 5]} face w={4.6} scale={popAt(t, WT(6, 2))} opts={{...DARK, aspect: 0.46}} rows={[
        {t: 'रात्री', size: 70, color: '#aab3c2', weight: 500, icon: 'clock', iconColor: Y}, {t: '९:०० PM', size: 160, weight: 700, color: Y, lh: 1.1}]} />
    </>,
  })],
  /* 5 — family sits to eat */
  ['dinner', 7, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[0.5, 3.0, 7.5], [0, 1.7, -0.5]], [[-1.0, 2.6, 6.4], [0.2, 1.7, -0.5]], 52)}
      <Home family />
      <Board p={[0, 3.25, -3.6]} w={2.4} scale={popAt(t, L(8))} opts={{...DARK, aspect: 0.38}} rows={[
        {t: 'जेवण तयार', size: 100, weight: 700, color: '#fff'}]} />
    </>,
  })],
  /* 6 — Patil stuck with slips, WhatsApp, supervisor calls */
  ['stuck', 9, ({t, lt, d}) => {
    const ring = t > L(12) ? Math.sin(t * 40) * 0.04 : 0;
    return {world: <>
      {camMove(lt / d, [[1.2, 2.5, 0.2], [4.6, 2.0, -3.0]], [[1.7, 2.3, -0.4], [4.6, 2.0, -3.1]], 58)}
      <Home family />
      <Person p={[4.4, 0, -1.7]} ry={Math.PI} seated={1} {...PATIL} arm={1.1} />
      <Chair p={[4.4, 0, -1.6]} ry={Math.PI} />
      <Papers p={[3.7, 1.0, -2.6]} n={14} seed={2} spread={0.9} />
      <Book p={[5.0, 1.08, -2.7]} r={[0, 0.3, 0]} />
      <Book p={[5.1, 1.22, -2.6]} r={[0, -0.2, 0]} c="#2b4f8e" />
      <PhoneProp p={[4.3, 1.04 + Math.abs(ring), -2.35]} r={[0, ring * 8, 0]} glow={t > L(11) ? 1 : 0.2} />
      <pointLight position={[4.4, 2.2, -2.2]} color="#ffe3b0" intensity={6} distance={5} />
      <Board p={[2.9, 2.6, -3.6]} r={[0, 0.35, 0]} w={1.5} scale={popAt(t, L(10))} opts={{...PAPER, aspect: 0.62}} rows={[
        {t: 'स्लिप बुक', size: 92, weight: 700, color: '#2b2116', line: '#d8cdb4'}, {t: 'MH12 · ६ ब्रास', size: 64, color: '#6b5d48', strike: '#c0392b'}, {t: 'MH14 · ४ ब्रास ?', size: 64, color: '#6b5d48'}]} />
      <Board p={[4.6, 2.75, -3.75]} r={[0, 0, 0]} w={1.6} scale={popAt(t, L(11))} opts={{bg: '#0b141a', border: '#25d36655', aspect: 0.74}} rows={[
        {t: 'WhatsApp · ४७ नवीन', size: 62, weight: 700, color: '#25D366'},
        {t: 'गाडी निघाली का?', size: 62, color: '#e9edef', bg: '#1f2c34'}, {t: '७ ब्रास पाठवला', size: 62, color: '#e9edef', bg: '#005c4b'},
        {t: 'UPI केलं, बघा', size: 62, color: '#e9edef', bg: '#1f2c34'}]} />
      <Board p={[5.3, 1.78, -3.25]} r={[0, -0.25, 0]} w={1.0} scale={popAt(t, L(12)) * (1 + Math.abs(ring) * 2)} opts={{...DARK, aspect: 0.62}} rows={[
        {t: 'कॉल येतोय…', size: 66, color: GRN, icon: 'phone', iconColor: GRN}, {t: 'Supervisor', size: 104, weight: 700}]} />
    </>};
  }],
  /* 7 — 2-3 hours daily */
  ['hours', 14, ({t, lt, d}) => {
    const mins = lerp(21 * 60, 23 * 60 + 45, eOut(k01(t, L(14), L(17) - 0.2)));
    const hh = Math.floor(mins / 60) - 12, mm = Math.floor(mins % 60);
    return {world: <>
      {camMove(lt / d, [[5.5, 2.6, 2.2], [4.4, 2.0, -3.0]], [[5.2, 2.4, 1.4], [4.4, 2.1, -3.1]], 58)}
      <Home family={false} />
      <Person p={[4.4, 0, -1.7]} ry={Math.PI} seated={1} {...PATIL} arm={1.1} />
      <Chair p={[4.4, 0, -1.6]} ry={Math.PI} />
      <Papers p={[4.4, 1.0, -2.6]} n={22} seed={6} spread={1.2} />
      <pointLight position={[4.4, 2.2, -2.2]} color="#ffe3b0" intensity={6} distance={5} />
      <Board p={[4.0, 2.95, -3.88]} w={1.7} opts={{...DARK, aspect: 0.5}} rows={[
        {t: 'वेळ', size: 64, color: '#aab3c2', icon: 'clock', iconColor: '#aab3c2'}, {t: `${mr(hh)}:${mr(String(mm).padStart(2, '0'))} PM`, size: 170, weight: 700, color: Y, lh: 1.1}]} />
      <Board p={[5.6, 2.3, -3.3]} r={[0, -0.3, 0]} w={1.4} scale={popAt(t, WT(14, 1))} opts={{bg: '#3a0d10', border: RED, aspect: 0.5}} rows={[
        {t: 'रोज', size: 70, color: '#ffb3b3'}, {t: '२-३ तास', size: 150, weight: 700, color: '#fff', lh: 1.1}]} />
    </>};
  }],
  /* 8 — never matches */
  ['headache', 17, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[4.4, 4.4, 0.6], [4.4, 1.2, -2.7]], [[4.4, 4.0, 0.0], [4.4, 1.3, -2.8]], 56)}
      <Home family={false} lampOn={false} />
      <Papers p={[4.4, 1.0, -2.6]} n={26} seed={9} spread={1.6} />
      <Book p={[3.6, 1.08, -2.3]} r={[0, 0.5, 0]} /><PhoneProp p={[5.3, 1.04, -2.3]} r={[0, -0.4, 0]} glow={0.6} />
      <pointLight position={[4.4, 2.6, -2.2]} color="#ffe3b0" intensity={10} distance={6} />
      <Board p={[4.4, 2.0, -2.6]} r={[-0.6, 0, 0]} w={1.7} scale={popAt(t, L(18) - 0.1)} opts={{...PAPER, aspect: 0.62}} rows={[
        {t: 'हिशोब', size: 96, weight: 700, color: '#2b2116', line: '#d8cdb4'},
        {t: 'वहीत', size: 70, color: '#6b5d48', right: '₹ १,८४,५००', rightColor: '#2b2116'},
        {t: 'हातात', size: 70, color: '#6b5d48', right: '₹ १,५२,०००', rightColor: '#c0392b'},
        ...(t > L(19) ? [{t: 'जुळत नाही', size: 86, weight: 700, color: '#c0392b', icon: 'x', iconColor: '#c0392b'}] : [])]} />
    </>,
  })],
  /* 9 — 9 trucks leave, 7 reach */
  ['count', 20, ({t, lt, d}) => {
    const left = Math.round(9 * eOut(k01(t, L(20), L(21))));
    const k = ease(k01(t, L(21) - 0.2, L(22) + 0.2));
    return {world: <>
      <Cam pos={V3([22, 7, 30], [24, 9, -66], k)} look={V3([8, 3, 12], [10, 3, -96], k)} fov={42} />
      <Plant t={t} kind="dusk" boom={0.9} />
      {/* customer site */}
      <group position={[20, 0, -100]}>
        {[0, 1, 2].map((fl) => <Box key={fl} p={[0, 1.6 + fl * 3.2, 0]} s={[12, 0.3, 9]} c="#b9b4ab" />)}
        {[[-5.5, -4], [5.5, -4], [-5.5, 4], [5.5, 4], [0, -4], [0, 4]].map(([x, z], i) => <Box key={i} p={[x, 4.8, z]} s={[0.5, 9.6, 0.5]} c="#9d978c" />)}
        <Pile p={[-10, 0, 6]} r={3.5} h={2.6} seed={4} />
      </group>
      <Board p={[3, 8, 17]} face w={5.4} post={5} opts={{...DARK, aspect: 0.52}} rows={[
        {t: 'प्लांटवरून निघाल्या', size: 62, color: '#aab3c2', icon: 'up', iconColor: GRN}, {t: `${mr(left)} गाड्या`, size: 170, weight: 700, lh: 1.15}]} />
      <Board p={[13, 9.5, -92]} face w={6} post={5.5} scale={popAt(t, WT(22, 0))} opts={{bg: '#3a0d10', border: RED, aspect: 0.52}} rows={[
        {t: 'ग्राहक म्हणतो पोहोचल्या', size: 58, color: '#ffb3b3', icon: 'down', iconColor: RED}, {t: `${mr(7)} गाड्या`, size: 170, weight: 700, lh: 1.15}]} />
    </>};
  }],
  /* 10 — cash, UPI, credit jumbled in one register */
  ['register', 23, ({t, lt, d}) => {
    const mess = ease(k01(t, L(24), L(25) + 0.3));
    const row = (i, label, amt, col) => {
      const base = [-0.2 + i * 0.0, 2.55 - i * 0.42, -2.75];
      const jit = [Math.sin(i * 2.1 + t * 1.3) * 0.5 * mess, Math.cos(i * 1.7) * 0.25 * mess + (i - 1) * -0.25 * mess, 0.1 * i * mess];
      return <Board key={label} p={[4.4 + base[0] + jit[0], base[1] + jit[1], base[2] + jit[2]]} r={[0, 0, (i - 1) * 0.22 * mess]} w={1.7}
        scale={popAt(t, WT(23, i === 0 ? 0 : i === 1 ? 1 : 3) - 0.05)} opts={{...PAPER, aspect: 0.2, pad: 30}} rows={[{t: label, size: 92, weight: 700, color: col, right: amt, rightColor: '#2b2116'}]} />;
    };
    return {world: <>
      {camMove(lt / d, [[4.6, 2.5, 1.6], [4.3, 2.0, -2.8]], [[4.2, 2.4, 1.0], [4.3, 2.0, -2.8]], 58)}
      <Home family={false} />
      <Book p={[4.4, 1.08, -2.5]} r={[0, 0.1, 0]} c="#7a2121" />
      <Papers p={[4.6, 1.0, -2.7]} n={16} seed={12} spread={1.4} />
      <pointLight position={[4.4, 2.6, -1.6]} color="#ffe3b0" intensity={10} distance={6} />
      {row(0, 'रोख', '₹ ४५,०००', '#1f7a3e')}{row(1, 'यूपीआय', '₹ ३२,५००', '#2c5fd0')}{row(2, 'उधारी', '₹ ६०,०००', '#c0392b')}
      <Board p={[5.6, 3.3, -2.4]} r={[0, -0.2, -0.15]} w={1.6} scale={popAt(t, WT(25, 0))} opts={{bg: RED, border: '#00000022', aspect: 0.36}} rows={[
        {t: 'गोंधळ!', size: 150, weight: 700, color: '#fff', align: 'center', lh: 1}]} />
    </>};
  }],
  /* 11 — truck diverted, entry missed */
  ['divert', 26, ({t, lt, d}) => {
    const k = clamp01((t - L(26) + 0.4) / 3.2);
    /* straight on the road, then turn right onto a dirt track at z=-30 */
    const zS = lerp(10, -30, Math.min(1, k / 0.45));
    const turn = clamp01((k - 0.45) / 0.55);
    const ang = turn * Math.PI / 2;
    const px = turn > 0 ? 11.6 + (1 - Math.cos(ang)) * 10 + turn * 14 : 11.6;
    const pz = turn > 0 ? -30 - Math.sin(ang) * 10 : zS;
    return {world: <>
      {camMove(lt / d, [[-6, 34, 18], [14, 0, -20]], [[-2, 38, 6], [18, 0, -28]], 44)}
      <Plant t={t} kind="dusk" trucks={false} />
      <Box p={[40, 0.03, -40]} s={[50, 0.04, 5]} c="#8f7d66" cast={false} />
      <Truck p={[px, 0, pz]} ry={Math.PI + ang} wheelSpin={t * 4} />
      <Truck p={[11.6, 0, truckZ(t, 0, 7)]} ry={Math.PI} body="#2c7be5" wheelSpin={t * 4} />
      <Board p={[26, 8, -40]} face w={9} scale={popAt(t, WT(27, 0))} opts={{bg: '#3a0d10', border: RED, aspect: 0.3}} rows={[
        {t: 'दुसरीकडे वळली?', size: 120, weight: 700, color: '#fff', icon: 'truck', iconColor: RED}]} />
      <Board p={[3, 8.5, 17]} face w={6} post={5.5} scale={popAt(t, L(28))} opts={{...DARK, aspect: 0.48}} rows={[
        {t: 'एंट्री रजिस्टर', size: 62, color: '#aab3c2'}, {t: 'MH12 AB 4521', size: 80, weight: 600, right: 'नोंद झाली', rightColor: GRN},
        {t: 'MH14 CD 7710', size: 80, weight: 600, color: RED, right: '— नोंद नाही', rightColor: RED}]} />
    </>};
  }],
  /* 12 — ₹2-3 lakh loss every month */
  ['loss', 30, ({t, lt, d}) => {
    const v = 250000 * eOut(k01(t, L(31) - 0.1, L(32) + 0.4));
    return {world: <>
      {camMove(lt / d, [[30, 10, 50], [2, 8, 10]], [[20, 8, 36], [2, 9, 12]], 42)}
      <Plant t={t} kind="night" boom={0} />
      <Board p={[2, 9.5, 12]} face w={9} scale={popAt(t, L(30) + 0.1)} opts={{bg: '#2a0709', border: RED, aspect: 0.48}} rows={[
        {t: 'दर महिन्याला नुकसान', size: 66, color: '#ffb3b3', icon: 'down', iconColor: RED},
        {t: `− ₹ ${mr(fmt(v))}`, size: 170, weight: 700, color: RED, lh: 1.15},
        {t: '२ ते ३ लाख रुपये', size: 76, weight: 600, color: '#fff'}]} />
    </>};
  }],
  /* 13 — one day: CrusherDesk */
  ['switch', 33, ({t, lt, d}) => {
    const on = popAt(t, WT(34, 0) - 0.1);
    return {world: <>
      {camMove(lt / d, [[22, 5, 34], [3, 4, 14]], [[11, 4.2, 24], [3, 4.4, 14]], 40)}
      <Plant t={t} kind="day" boom={0.9}
        cabinSign={<Board p={[3, 4.4, 15.7]} w={4.4} scale={on} glow={1.2} opts={{bg: '#E8590C', border: '#ffffff55', aspect: 0.26, pad: 30}} rows={[
          {t: 'CrusherDesk', size: 150, weight: 700, color: '#fff', align: 'center', lh: 1}]} />} />
      <Person p={[-0.5, 0, 18]} ry={0.6} {...PATIL} />
    </>};
  }],
  /* 14 — operator: 30-second Marathi entry + print */
  ['entry', 35, ({t, lt, d}) => {
    const out = eOut(k01(t, WT(38, 2), WT(38, 2) + 1.0));
    return {world: <>
      {camMove(lt / d, [[2.2, 2.4, 3.4], [0, 1.4, 0]], [[1.4, 2.1, 2.6], [-0.2, 1.3, 0]], 46)}
      <color attach="background" args={['#9cc8f2']} />
      <ambientLight intensity={0.35} /><hemisphereLight args={['#dfe9ff', '#7a6248', 0.9]} />
      <directionalLight position={[-6, 8, 6]} intensity={1.6} color="#fff4e0" castShadow />
      <Room p={[0, 0, 0]} w={7} d={5} h={3.2} wall="#f1f1ec" floor="#8d8f94" night={false} />
      <Box p={[0, 0.95, -1.3]} s={[3.4, 0.1, 1.2]} c="#c9c3b8" />
      <Box p={[0, 0.47, -1.3]} s={[3.2, 0.9, 1.0]} c="#a19a8f" />
      <Person p={[-0.4, 0, -0.35]} ry={Math.PI} seated={1} shirt="#1f6f8b" pants="#2b2b33" arm={1.1} />
      <Chair p={[-0.4, 0, -0.25]} ry={Math.PI} c="#333" />
      <Box p={[-0.4, 1.35, -1.6]} r={[-0.25, 0, 0]} s={[1.2, 0.75, 0.05]} c="#111" emissive="#2a6bd8" ei={0.5} />
      <Printer p={[1.1, 1.0, -1.4]} out={out} />
    </>, ui: <EntryUI t={t} />};
  }],
  /* 15 — no network at the quarry, work continues */
  ['offline', 39, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[44, 30, 44], [2, 0, 2]], [[34, 22, 34], [2, 1, 2]], 46)}
      <Sky kind="day" /><Fog kind="day" near={80} far={320} /><Lights kind="day" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><ringGeometry args={[30, 500, 48, 1]} /><meshStandardMaterial color="#bfae96" roughness={1} /></mesh><Hills />
      <Quarry p={[0, 0, 0]} />
      <Truck p={[lerp(-14, 10, k01(t, L(39), L(41)))-6.6, -14]} ry={Math.PI / 2} wheelSpin={t * 4} />
      <Truck p={[-12, -2.2, 18]} ry={0.4} body={C.yellow} />
      <Board p={[4, 9, 4]} face w={8} scale={popAt(t, WT(39, 1)) * outAt(t, L(40) - 0.05)} opts={{bg: '#3a0d10', border: RED, aspect: 0.3}} rows={[
        {t: 'नेटवर्क नाही', size: 128, weight: 700, color: '#fff', icon: 'wifiOff', iconColor: RED}]} />
      <Board p={[4, 9, 4]} face w={8} scale={popAt(t, L(40))} opts={{bg: '#0b2a17', border: GRN, aspect: 0.46}} rows={[
        {t: 'काम सुरू', size: 128, weight: 700, color: '#fff', icon: 'check', iconColor: GRN}, {t: 'ऑफलाईन सेव्ह · नंतर सिंक', size: 62, color: '#a9e8bf'}]} />
    </>,
  })],
  /* 16 — every truck: photo + signed slip saved */
  ['photo', 41, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[-1, 3.5, 30], [8.4, 2.2, 18]], [[0.5, 3.2, 27], [8.4, 2.0, 18]], 40)}
      <Plant t={t} kind="day" trucks={false} boom={0} />
      <Truck p={[8.4, 0, lerp(30, 18, eOut(k01(t, L(41) - 0.6, L(41) + 0.6)))]} ry={Math.PI} body={C.orange} />
      <Box p={[5.6, 2.5, 21]} s={[0.15, 5, 0.15]} c={C.steel} />
      <Box p={[6.2, 4.9, 21]} s={[1.2, 0.4, 0.5]} c="#222" emissive={t > WT(41, 2) && t < WT(41, 2) + 0.2 ? '#ffffff' : undefined} ei={8} />
    </>, ui: <PhotoUI t={t} />,
  })],
  /* 17 — cabin staff see trips only */
  ['staff', 44, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[1.9, 2.7, 1.6], [-0.4, 1.3, -1.6]], [[1.5, 2.5, 1.0], [-0.4, 1.3, -1.6]], 50)}
      <color attach="background" args={['#9cc8f2']} />
      <ambientLight intensity={0.35} /><hemisphereLight args={['#dfe9ff', '#7a6248', 0.9]} />
      <directionalLight position={[-6, 8, 6]} intensity={1.6} color="#fff4e0" castShadow />
      <Room p={[0, 0, 0]} w={7} d={5} h={3.2} wall="#f1f1ec" floor="#8d8f94" night={false} />
      <Box p={[0, 0.95, -1.3]} s={[3.4, 0.1, 1.2]} c="#c9c3b8" />
      <Person p={[-0.4, 0, -0.35]} ry={Math.PI} seated={1} shirt="#1f6f8b" pants="#2b2b33" arm={1.1} />
      <Box p={[-0.4, 1.35, -1.6]} r={[-0.25, 0, 0]} s={[1.2, 0.75, 0.05]} c="#111" emissive="#2a6bd8" ei={0.5} />
    </>, ui: <StaffUI t={t} />,
  })],
  /* 18 — workers: attendance, kharchi, uchal, salary — offline */
  ['workers', 47, ({t, lt, d}) => {
    const W5 = [['रामू', 1], ['सुरेश', 1], ['गणेश', 0], ['बाळू', 1], ['विठ्ठल', 1]];
    return {world: <>
      {camMove(lt / d, [[-3, 5, 47], [-10, 4.8, 24]], [[-5, 4.6, 41], [-10, 4.8, 24]], 44)}
      <Plant t={t} kind="day" />
      {W5.map(([, h], i) => <Person key={i} p={[-15 + i * 1.6, 0, 27]} ry={0.2} shirt={['#d35400', '#2980b9', '#7f8c8d', '#27ae60', '#8e44ad'][i]} cap={C.yellow} pants="#3b3b44" skin={['#9b6a48', '#a8714c', '#8d5c3c', '#b07a55', '#96633f'][i]} />)}
      <Board p={[-10, 6.4, 25]} face w={4.6} scale={popAt(t, WT(48, 1)) * outAt(t, L(49) - 0.1)} opts={{...DARK, aspect: 0.74}} rows={[
        {t: 'आजची हजेरी', size: 66, color: '#aab3c2', icon: 'user', iconColor: '#aab3c2', line: 'rgba(255,255,255,0.12)'},
        ...W5.slice(0, 4).map(([n, h], i) => ({t: n, size: 70, weight: 600, right: t > WT(48, 1) + 0.15 * i ? (h ? 'हजर' : 'रजा') : '', rightColor: h ? GRN : '#f0a04b'}))]} />
      <Board p={[-10, 6.2, 25]} face w={4.4} scale={popAt(t, L(49))} opts={{...PAPER, aspect: 0.66}} rows={[
        {t: 'रामू · डिसेंबर', size: 66, weight: 700, color: '#2b2116', line: '#d8cdb4'},
        {t: 'खर्ची', size: 66, color: '#6b5d48', right: '− ₹ ५००', rightColor: '#c0392b'},
        {t: 'उचल', size: 66, color: '#6b5d48', right: '− ₹ २,०००', rightColor: '#c0392b'},
        ...(t > L(50) ? [{t: 'पगार', size: 76, weight: 700, color: '#2b2116', right: '₹ १४,५००', rightColor: '#1f7a3e'}] : [])]} />
      <Board p={[-10, 9.3, 25]} face w={3.4} scale={popAt(t, WT(52, 1))} opts={{bg: '#0b2a17', border: GRN, aspect: 0.26}} rows={[
        {t: 'ऑफलाईन', size: 110, weight: 700, color: '#fff', icon: 'check', iconColor: GRN}]} />
    </>};
  }],
  /* 19 — Patil opens the phone: one screen */
  ['phone', 53, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[4.5, 2.4, 28.5], [2, 2.0, 24]], [[3.6, 2.2, 27], [1.6, 2.1, 23.6]], 40)}
      <Plant t={t} kind="dusk" />
      <Person p={[2, 0, 24]} ry={0.35} {...PATIL} arm={0.9} />
    </>, ui: <PhoneUI t={t} />,
  })],
  /* 20 — home in time for dinner */
  ['home', 61, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[0.6, 3.0, 7.8], [0.2, 1.7, -0.4]], [[1.6, 2.5, 6.0], [0.4, 1.7, -0.4]], 52)}
      <Home family patilAtTable />
      <Board p={[0, 3.25, -3.6]} w={2.4} scale={popAt(t, L(61) + 0.1)} opts={{bg: '#0b2a17', border: GRN, aspect: 0.4}} rows={[
        {t: '९:०० PM', size: 110, weight: 700, color: '#fff', icon: 'check', iconColor: GRN}]} />
    </>,
  })],
  /* 21 — stop losing lakhs */
  ['stop', 63, ({t, lt, d}) => ({
    world: <>
      {camMove(lt / d, [[28, 6, 40], [4, 6, 10]], [[20, 5, 30], [4, 7, 10]], 42)}
      <Plant t={t} kind="dusk" />
      {Array.from({length: 40}, (_, i) => {
        const tt = lt * (0.6 + rnd(i) * 0.6) + rnd(i * 3) * 4;
        return <Box key={i} p={[-6 + rnd(i * 2) * 22 + Math.sin(tt + i) * 1.5, 14 - (tt * 3 % 14), 8 + rnd(i * 5) * 16]} r={[tt * 1.3, tt * 0.7 + i, tt]} s={[0.5, 0.02, 0.7]} c={i % 2 ? '#fff' : '#fff6c8'} />;
      })}
      <Board p={[3, 9, 12]} face w={8} scale={popAt(t, WT(64, 0))} opts={{...DARK, aspect: 0.42}} rows={[
        {t: 'लाखो रुपये', size: 150, weight: 700, color: Y, align: 'center', lh: 1.15}, {t: 'गमावणं थांबवा', size: 110, weight: 600, color: '#fff', align: 'center'}]} />
    </>,
  })],
  /* 22 — CTA */
  ['cta', 65, ({t, lt}) => ({
    world: <>
      <Cam pos={[Math.sin(lt * 0.12) * 46 + 4, 22, Math.cos(lt * 0.12) * 46 + 4]} look={[0, 4, 4]} fov={42} />
      <Plant t={t} kind="dusk" boom={0.9} />
    </>, ui: <CtaUI t={t} lt={lt} />, noCaps: true,
  })],
];
const STARTS = SHOTS.map(([, li], i) => (i === 0 ? 0 : L(li) - 0.12));

/* ---------- DOM UI pieces (Anek) ---------- */
const T = ({z = 40, w = 600, c = '#fff', s = {}, children}) => <div style={{fontFamily: FONT, fontSize: z, fontWeight: w, color: c, lineHeight: 1.15, whiteSpace: 'nowrap', ...s}}>{children}</div>;
const Glass = ({children, s = {}}) => <div style={{background: 'rgba(12,14,20,0.9)', border: '2px solid rgba(255,255,255,0.14)', borderRadius: 34, boxShadow: '0 30px 80px rgba(0,0,0,0.45)', ...s}}>{children}</div>;
const Pill = ({children, bg = GRN, c = '#fff', z = 34, s = {}}) => <div style={{display: 'inline-flex', alignItems: 'center', gap: 10, padding: '12px 24px 6px', borderRadius: 999, background: bg, color: c, fontFamily: FONT, fontSize: z, fontWeight: 600, whiteSpace: 'nowrap', ...s}}>{children}</div>;
const ICO = {
  clock: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3.5 2" /></>,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
  lock: <><rect x="5" y="11" width="14" height="9.5" rx="2.5" /><path d="M8 11V8a4 4 0 0 1 8 0v3" /></>,
  cam: <><rect x="2.5" y="7" width="19" height="13" rx="3" /><path d="M8 7l1.8-3h4.4L16 7" /><circle cx="12" cy="13.5" r="3.8" /></>,
};
const Ic = ({n, z = 34, c = 'currentColor', sw = 2.6}) => <svg viewBox="0 0 24 24" width={z} height={z} fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={{marginTop: -6}}>{ICO[n]}</svg>;
const rise = (t, t0, d = 0.4) => { const k = eOut((t - t0) / d); return {opacity: clamp01((t - t0) / 0.15), transform: `translateY(${(1 - k) * 60}px) scale(${0.94 + 0.06 * backOut((t - t0) / d)})`}; };
const typed = (str, t, t0, d) => { const g = [...new Intl.Segmenter('mr', {granularity: 'grapheme'}).segment(str)].map((x) => x.segment); return g.slice(0, Math.round(g.length * clamp01((t - t0) / d))).join(''); };

const EntryUI = ({t}) => {
  const a = L(35), sec = Math.min(30, Math.floor(30 * k01(t, WT(36, 0), L(38))));
  const fields = [['गाडी नं.', 'MH12 AB 4521', WT(37, 0)], ['माल', 'खडी २० mm', WT(37, 1)], ['ब्रास', '६', WT(37, 2)], ['ग्राहक', 'शिंदे कन्स्ट्रक्शन', WT(37, 3)]];
  const printed = t > WT(38, 2) - 0.1;
  return <div style={{position: 'absolute', left: 90, top: 300, width: 900, ...rise(t, a + 0.1)}}>
    <Glass s={{padding: '40px 44px 34px'}}>
      <div style={{display: 'flex', alignItems: 'center'}}>
        <T z={50} w={700}>नवीन ट्रिप</T>
        <Pill bg="rgba(255,197,46,0.16)" c={Y} z={34} s={{marginLeft: 'auto', border: `2px solid ${Y}`}}><Ic n="clock" c={Y} /> {mr(sec)} / ३० सेकंद</Pill>
      </div>
      {fields.map(([l, v, ft]) => <div key={l} style={{marginTop: 24, padding: '18px 26px 10px', borderRadius: 20, background: 'rgba(255,255,255,0.06)', border: `2px solid ${t > ft && t < ft + 0.6 ? Y : 'rgba(255,255,255,0.1)'}`}}>
        <T z={28} w={500} c="#9aa3b2">{l}</T><T z={46} w={600} s={{marginTop: 4, minHeight: 52}}>{typed(v, t, ft - 0.1, 0.5)}</T></div>)}
      <div style={{marginTop: 30, height: 96, borderRadius: 24, background: printed ? GRN : '#E8590C', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${printed && t < WT(38, 2) + 0.25 ? 0.96 : 1})`}}>
        <T z={46} w={700}>{printed ? <>स्लिप प्रिंट झाली <Ic n="check" z={44} sw={3.2} /></> : 'सेव्ह + स्लिप प्रिंट'}</T></div>
    </Glass>
  </div>;
};

const PhotoUI = ({t}) => {
  const a = L(41), snap = WT(41, 2);
  const flash = t > snap && t < snap + 0.25 ? 1 - (t - snap) / 0.25 : 0;
  const sig = clamp01((t - L(42) - 0.2) / 0.8);
  return <>
    {/* viewfinder over the truck */}
    {t < L(42) && <div style={{position: 'absolute', left: 300, top: 520, width: 640, height: 640, opacity: clamp01((t - a + 0.3) / 0.2)}}>
      {[[0, 0, '0deg'], [1, 0, '90deg'], [1, 1, '180deg'], [0, 1, '270deg']].map(([x, y, r], i) => <div key={i} style={{position: 'absolute', left: x * 560, top: y * 560, width: 80, height: 80, borderLeft: '8px solid #fff', borderTop: '8px solid #fff', transform: `rotate(${r})`, transformOrigin: '40px 40px'}} />)}
      <Pill bg="rgba(0,0,0,0.6)" z={30} s={{position: 'absolute', left: 0, top: -80}}><span style={{color: RED}}>●</span> MH12 AB 4521 · 2:41 PM</Pill>
    </div>}
    <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: flash * 0.8}} />
    {/* slip card */}
    {t > L(42) - 0.15 && <div style={{position: 'absolute', left: 140, top: 330, width: 800, ...rise(t, L(42) - 0.15)}}>
      <div style={{background: '#fbf6e9', borderRadius: 30, padding: '38px 44px', boxShadow: '0 30px 80px rgba(0,0,0,0.4)'}}>
        <div style={{display: 'flex', alignItems: 'center'}}><T z={46} w={700} c="#2b2116">ट्रिप स्लिप #१२८</T><T z={30} w={500} c="#8a7a60" s={{marginLeft: 'auto'}}>२२ डिसें.</T></div>
        <div style={{marginTop: 20, height: 250, borderRadius: 20, background: 'linear-gradient(160deg,#7aa6d6,#d9c4a6)', position: 'relative', overflow: 'hidden'}}>
          <svg viewBox="0 0 400 160" style={{position: 'absolute', left: 120, top: 50, width: 460}}>
            <rect x="10" y="40" width="250" height="80" rx="6" fill="#f08a1c" /><rect x="260" y="20" width="110" height="100" rx="8" fill="#eee" />
            <rect x="285" y="35" width="70" height="40" rx="4" fill="#1b2a3a" /><circle cx="70" cy="130" r="22" fill="#222" /><circle cx="210" cy="130" r="22" fill="#222" /><circle cx="320" cy="130" r="22" fill="#222" />
          </svg>
          <Pill bg="rgba(0,0,0,0.55)" z={24} s={{position: 'absolute', left: 16, top: 14}}><Ic n="cam" z={26} /> फोटो</Pill>
        </div>
        {[['गाडी', 'MH12 AB 4521'], ['माल', 'खडी २० mm · ६ ब्रास']].map(([l, v]) => <div key={l} style={{display: 'flex', marginTop: 16}}><T z={34} w={500} c="#8a7a60">{l}</T><T z={34} w={600} c="#2b2116" s={{marginLeft: 'auto'}}>{v}</T></div>)}
        <div style={{display: 'flex', alignItems: 'flex-end', marginTop: 14, borderTop: '2px dashed #d8cdb4', paddingTop: 10}}>
          <T z={30} w={500} c="#8a7a60">ड्रायव्हर सही</T>
          <svg viewBox="0 0 300 90" style={{marginLeft: 'auto', width: 300, height: 90}}>
            <path d="M10 60 C40 10, 60 80, 90 40 S140 20, 150 55 S200 70, 220 30 S270 50, 290 40" fill="none" stroke="#1f3d8a" strokeWidth="5" strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - sig} />
          </svg>
        </div>
      </div>
      {t > WT(43, 1) && <Pill bg={GRN} z={40} s={{position: 'absolute', right: -10, top: -30, ...rise(t, WT(43, 1), 0.3)}}><Ic n="check" z={38} sw={3.2} /> सेव्ह</Pill>}
    </div>}
  </>;
};

const StaffUI = ({t}) => {
  const a = L(44);
  const rows = [['MH12 AB 4521', 'खडी २० mm', '६'], ['MH14 CD 7710', 'डस्ट', '५'], ['MH12 EF 1203', 'खडी ४० mm', '७'], ['MH42 GH 9081', 'बोल्डर', '८']];
  const lock = t > L(46) - 0.1;
  return <div style={{position: 'absolute', left: 70, top: 300, width: 940, ...rise(t, a)}}>
    <Glass s={{padding: '36px 40px'}}>
      <div style={{display: 'flex', alignItems: 'center'}}><T z={48} w={700}>आजच्या ट्रिप्स</T><Pill bg="rgba(255,255,255,0.08)" c="#aab3c2" z={28} s={{marginLeft: 'auto'}}>ऑपरेटर लॉगिन</Pill></div>
      <div style={{display: 'flex', marginTop: 26, padding: '0 8px'}}>{['गाडी', 'माल', 'ब्रास', 'रक्कम'].map((h, i) => <T key={h} z={28} w={500} c="#8b94a3" s={{width: [330, 260, 110, 180][i]}}>{h}</T>)}</div>
      {rows.map((r, i) => <div key={i} style={{display: 'flex', alignItems: 'center', marginTop: 14, padding: '16px 8px 8px', borderRadius: 16, background: 'rgba(255,255,255,0.05)', opacity: clamp01((t - a - 0.2 - i * 0.12) / 0.2)}}>
        <T z={34} w={600} s={{width: 330}}>{r[0]}</T><T z={34} w={500} c="#cfd5de" s={{width: 260}}>{r[1]}</T><T z={34} w={600} s={{width: 110}}>{r[2]}</T>
        <T z={34} w={600} c="#6b7280" s={{width: 180, letterSpacing: '0.1em'}}>₹ ••••</T>
      </div>)}
      {lock && <div style={{marginTop: 24, ...rise(t, L(46) - 0.1, 0.3)}}><Pill bg="rgba(255,77,77,0.14)" c="#ff8a8a" z={34} s={{border: `2px solid ${RED}`}}><Ic n="lock" c="#ff8a8a" /> पैशांचा हिशोब फक्त मालकाला</Pill></div>}
    </Glass>
  </div>;
};

const TILES = [['ट्रिप्स', '४०', '#fff', 56], ['रोख', '₹ १,८४,५००', GRN, 57], ['यूपीआय', '₹ ९६,०००', '#6aa8ff', 57], ['खर्च', '₹ २२,४००', '#f0a04b', 58], ['उधारी', '₹ ६०,०००', RED, 58], ['कामगार पगार', '₹ १४,५००', Y, 59]];
const PhoneUI = ({t}) => {
  const a = WT(54, 2) - 0.3;
  if (t < a) return null;
  const k = eOut((t - a) / 0.6);
  const hlT = (li, i) => WT(li, li === 57 || li === 58 ? (i % 2 === 1 ? 0 : 1) : li === 59 ? 2 : 1);
  return <div style={{position: 'absolute', left: 230, top: 260 + (1 - k) * 1300, width: 620, height: 1260, transform: `rotate(${(1 - k) * 8 - 2}deg)`}}>
    <div style={{position: 'absolute', inset: 0, borderRadius: 96, background: '#16181d', boxShadow: '0 40px 120px rgba(0,0,0,0.6), inset 0 0 0 4px #3a3d44'}} />
    <div style={{position: 'absolute', inset: 18, borderRadius: 80, background: '#0d1016', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 220, top: 20, width: 144, height: 40, borderRadius: 20, background: '#000'}} />
      <div style={{position: 'absolute', left: 38, top: 96, right: 38}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{width: 58, height: 58, borderRadius: 16, background: '#E8590C', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><T z={34} w={700}>CD</T></div>
          <T z={36} w={700}>CrusherDesk</T>
          <Pill bg="rgba(47,191,91,0.15)" c={GRN} z={22} s={{marginLeft: 'auto', padding: '8px 14px 3px'}}>● लाईव्ह</Pill>
        </div>
        <T z={50} w={700} s={{marginTop: 30}}>आजचा हिशोब</T>
        <T z={26} w={500} c="#8b94a3" s={{marginTop: 4}}>२२ डिसेंबर · पाटील स्टोन क्रशर</T>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18, marginTop: 28}}>
          {TILES.map(([l, v, c, li], i) => {
            const ht = hlT(li, i), hl = clamp01((t - ht + 0.1) / 0.15) * (1 - clamp01((t - ht - 0.9) / 0.3));
            return <div key={l} style={{height: 170, borderRadius: 26, padding: '22px 22px', boxSizing: 'border-box', background: 'rgba(255,255,255,0.06)',
              border: `3px solid ${hl > 0.05 ? c : 'rgba(255,255,255,0.08)'}`, transform: `scale(${1 + 0.05 * hl})`, opacity: clamp01((t - a - 0.3 - i * 0.07) / 0.2)}}>
              <T z={26} w={500} c="#8b94a3">{l}</T><T z={i === 0 ? 64 : 42} w={700} c={c} s={{marginTop: 16}}>{v}</T></div>;
          })}
        </div>
        <div style={{marginTop: 24, padding: '20px 24px 14px', borderRadius: 24, background: 'rgba(255,255,255,0.06)', display: 'flex', alignItems: 'center'}}>
          <T z={28} w={500} c="#cfd5de">आजचा निव्वळ नफा</T><T z={38} w={700} c={GRN} s={{marginLeft: 'auto'}}>₹ ७८,६००</T></div>
      </div>
    </div>
    {t > WT(55, 0) - 0.1 && <Pill bg={Y} c="#111" z={44} s={{position: 'absolute', left: -150, top: 140, transform: `rotate(-4deg) scale(${backOut((t - WT(55, 0) + 0.1) / 0.35)})`}}><Ic n="clock" c="#111" z={44} /> १ मिनिट</Pill>}
  </div>;
};

const CtaUI = ({t, lt}) => {
  const a = L(65) - 0.1;
  return <>
    <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(5,7,15,0.15) 0%, rgba(5,7,15,0.55) 45%, rgba(5,7,15,0.85) 100%)'}} />
    <div style={{position: 'absolute', left: 0, width: W, top: 520, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={rise(t, a)}><T z={92} w={600}>Demo साठी</T></div>
      <div style={{...rise(t, a + 0.15), marginTop: 6}}><T z={92} w={600}>कमेंट करा</T></div>
      <div style={{marginTop: 34, transform: `scale(${backOut((t - WT(66, 0) + 0.1) / 0.4)}) rotate(-2deg)`}}>
        <div style={{padding: '30px 70px 14px', borderRadius: 32, background: Y, boxShadow: '0 20px 60px rgba(255,197,46,0.35)'}}><T z={150} w={700} c="#111" s={{letterSpacing: '0.02em'}}>CRUSHER</T></div>
      </div>
      <div style={{marginTop: 70, ...rise(t, WT(66, 0) + 0.5)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '22px 40px 16px', borderRadius: 999, background: 'rgba(255,255,255,0.1)', border: '2px solid rgba(255,255,255,0.18)'}}>
          <div style={{width: 70, height: 70, borderRadius: 20, background: '#25D366', display: 'flex', alignItems: 'center', justifyContent: 'center', marginTop: -6}}>
            <svg viewBox="0 0 24 24" width="46" height="46"><path d={WA_D} fill="#fff" /></svg></div>
          <T z={64} w={600}>{PHONE}</T>
        </div>
      </div>
      <div style={{marginTop: 70, display: 'flex', alignItems: 'center', gap: 20, ...rise(t, WT(66, 0) + 0.8)}}>
        <Mark size={64} color="#fff" /><div style={{width: 2, height: 52, background: 'rgba(255,255,255,0.3)'}} /><T z={46} w={600} s={{paddingTop: '0.12em'}}>Outgrid Labs</T>
      </div>
    </div>
  </>;
};

/* ---------- captions: small, low, elegant (keywords in yellow) ---------- */
const Captions = ({f}) => {
  const c = CAPS.find((x) => f >= x.a && f < x.b + 6);
  if (!c) return null;
  const fadeIn = clamp01((f - c.a) / 4);
  return <div style={{position: 'absolute', left: 0, width: W, top: 1528, display: 'flex', justifyContent: 'center', opacity: fadeIn}}>
    <div style={{display: 'flex', columnGap: 14, padding: '14px 30px 6px', borderRadius: 18, background: 'rgba(8,10,16,0.42)', backdropFilter: 'blur(6px)'}}>
      {c.words.map((w, i) => {
        const k = clamp01((f - w.t + 3) / 5);
        return <span key={i} style={{fontFamily: FONT, fontSize: 52, fontWeight: w.hi ? 600 : 500, lineHeight: 1.25, color: w.hi ? Y : '#fff', whiteSpace: 'nowrap',
          opacity: 0.35 + 0.65 * k, transform: `translateY(${(1 - k) * 6}px)`, display: 'inline-block', textShadow: '0 2px 10px rgba(0,0,0,0.45)'}}>{w.w.replace(/[—]/g, '')}</span>;
      })}
    </div>
  </div>;
};

/* ---------- corner labels (reference look, Anek) ---------- */
const Corner = ({children, s}) => <div style={{position: 'absolute', top: 86, display: 'flex', alignItems: 'center', gap: 12, padding: '12px 20px 6px', borderRadius: 14,
  background: 'rgba(8,10,16,0.62)', border: '1.5px solid rgba(255,255,255,0.14)', fontFamily: FONT, fontSize: 30, fontWeight: 600, color: '#fff', whiteSpace: 'nowrap', ...s}}>{children}</div>;

const Reel = ({fx = 'lite'}) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  let i = 0; for (let j = 0; j < SHOTS.length; j++) if (t >= STARTS[j]) i = j;
  const a = STARTS[i], d = (i + 1 < SHOTS.length ? STARTS[i + 1] : TOTAL_S) - a;
  const shot = SHOTS[i][2]({t, lt: t - a, d, a});
  const cut = i === 0 ? 1 : clamp01((t - a) / 0.2);
  return <AbsoluteFill style={{background: '#000', fontFamily: FONT}}>
    <AbsoluteFill style={{transform: `scale(${1.05 - 0.05 * eOut(cut)})`, filter: cut < 1 ? `blur(${(1 - eOut(cut)) * 10}px)` : 'none'}}>
      <ThreeCanvas key={SHOTS[i][0]} width={W} height={H} shadows gl={{antialias: true, preserveDrawingBuffer: true}} dpr={GLS} camera={{near: 0.1, far: 1200}}>
        {shot.world}
        <Env intensity={shot.env ?? 0.45} />
        {fx !== 'none' && <Post {...(shot.post || {})} ao={fx === 'full' ? (shot.post?.ao ?? 1) : 0} />}
      </ThreeCanvas>
    </AbsoluteFill>
    {/* grade: vignette + soft top/bottom */}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 100%)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.45) 100%)'}} />
    {shot.ui}
    {!shot.noCaps && <Captions f={f} />}
    <Corner s={{left: 48}}><Mark size={30} color="#fff" /> Outgrid Labs <span style={{opacity: 0.4}}>·</span> <span style={{color: Y}}>CrusherDesk</span></Corner>
    <Corner s={{right: 48}}><svg viewBox="0 0 24 24" width="30" height="30" style={{marginTop: -4}}><path d={WA_D} fill="#25D366" /></svg> {PHONE}</Corner>
  </AbsoluteFill>;
};

registerRoot(() => <Composition id="Reel" component={Reel} width={W} height={H} fps={FPS} durationInFrames={Math.round(TOTAL_S * FPS)} defaultProps={{fx: 'lite'}} />);
