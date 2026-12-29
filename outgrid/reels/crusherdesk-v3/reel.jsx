/*
 * "CrusherDesk v3" — Outgrid Labs product reel (paper receipts → Marathi offline app), ISO style (shared/iso.jsx), 1080x1920.
 * Builds on reels/crusherdesk (crusher props, DeskIcon, gate entry) + realistic iPhone from ../mai-chatgpt-settings/iphone.jsx.
 * Truck numbers, party names, amounts and dates are illustrative.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Easing} from 'remotion';
import {FPS, s, io, pop, abs, Mark, BRAND, InstagramLogo} from '../../shared/kit.jsx';
import {INK, MUTE, FAINT, GRN, RED, BLUE, LAT, up, popS, vis, Box, FaceT, Stage, at, Person, Card, Tag, Plate, Dot, Logo, Ico, IsoVideo} from '../../shared/iso.jsx';
import {OR, OR2, YEL, TEAL, STONE20, Ground, Road, Pile, Dumper, Plant, Cabin, Gate, Shed} from '../crusherdesk/props.jsx';
import {Floor, Desk, Book} from '../business-process-audit/props.jsx';
import {IPhone, StatusBar, SW} from '../mai-chatgpt-settings/iphone.jsx';
import {CAPS} from './captions.js';
import {K, SCENES, OUTRO_AT, TOTAL_S} from './cues.mjs';

const PHONE = '+91 80109 50380';
const TOTAL = s(TOTAL_S);
const ORT = '#E8590C';
const WA_D = '#008069';
const sc = (k) => SCENES.find((x) => x[0] === k)[1];
const Center = ({y, children, style = {}}) => <div style={{...abs(0, y), width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>{children}</div>;
const T = ({size = 34, w: wt = 600, color = INK, style = {}, children}) => <div style={{fontSize: size, fontWeight: wt, color, lineHeight: 1.15, whiteSpace: 'nowrap', ...LAT, ...style}}>{children}</div>;
const ease = Easing.inOut(Easing.cubic);
const drive = (F, t0, dur, x0, x1, e = ease) => io(F, s(t0), s(t0 + dur), x0, x1, e);
const typed = (F, t0, dur, str) => { const g = [...new Intl.Segmenter('mr', {granularity: 'grapheme'}).segment(str)].map((x) => x.segment); return g.slice(0, Math.round(io(F, s(t0), s(t0 + dur), 0, g.length, Easing.linear))).join(''); };
const fmt = (n) => Math.round(n).toLocaleString('en-IN');
const shake = (F, t, d = 0.5, amp = 7) => (F >= s(t) && F < s(t + d) ? Math.sin(F * 1.7) * amp * io(F, s(t), s(t + d), 1, 0) : 0);
const Stamp = ({F, t, children, color = RED, rot = -10, size = 60, style = {}}) => !vis(F, t) ? null : (
  <div style={{display: 'inline-block', transform: `rotate(${rot}deg) scale(${io(F, s(t), s(t) + 6, 1.8, 1, Easing.out(Easing.cubic))})`, opacity: io(F, s(t), s(t) + 4),
    border: `6px solid ${color}`, color, borderRadius: 14, padding: '14px 28px 6px', fontSize: size, fontWeight: 800, letterSpacing: '0.02em', background: 'rgba(255,255,255,0.92)', whiteSpace: 'nowrap', ...style}}>{children}</div>
);

/* icons (24 grid) */
const I = {
  truck: <><path d="M2.5 6.5h11v9h-11z" /><path d="M13.5 9.5h4l3 3.2v2.8h-7" /><circle cx="6.5" cy="17" r="1.8" /><circle cx="16.5" cy="17" r="1.8" /></>,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
  x: <path d="M6.5 6.5l11 11M17.5 6.5l-11 11" />,
  user: <><circle cx="12" cy="8" r="3.6" /><path d="M5 20c0-4 3.2-6.5 7-6.5s7 2.5 7 6.5" /></>,
  sun: <><circle cx="12" cy="14" r="4" /><path d="M3 18h18M12 5v2.5M5.5 8l1.6 1.6M18.5 8l-1.6 1.6M2.5 14H5M19 14h2.5" /></>,
  book: <><path d="M5 4.5h11a2 2 0 0 1 2 2V20H7a2 2 0 0 1-2-2z" /><path d="M5 18a2 2 0 0 1 2-2h11M9 8.5h5" /></>,
  wifiOff: <><path d="M3 9a14 14 0 0 1 18 0M6 12.5a9 9 0 0 1 12 0M9 16a4 4 0 0 1 6 0" /><circle cx="12" cy="19.2" r="0.8" /><path d="M3.5 3.5l17 17" /></>,
  pin: <><path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21z" /><circle cx="12" cy="9.5" r="2.5" /></>,
  home: <><path d="M4 11l8-6.5 8 6.5" /><path d="M6 9.5V20h12V9.5M10 20v-5h4v5" /></>,
  cal: <><rect x="4" y="5.5" width="16" height="14.5" rx="2.5" /><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4" /></>,
  rupee: <path d="M7 5h10M7 9h10M7 5h3a4 4 0 0 1 0 8H7l7 7" />,
  fuel: <><path d="M5 20V5.5A1.5 1.5 0 0 1 6.5 4h7A1.5 1.5 0 0 1 15 5.5V20M3.5 20h13M7.5 8h5" /><path d="M15 9.5h1.5a1.5 1.5 0 0 1 1.5 1.5v5a1.2 1.2 0 0 0 2.4 0V8.5L18 6" /></>,
  rock: <path d="M3.5 18l2.5-7 5-4 5.5 2 4 5-1.5 4z" />,
  eye: <><path d="M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z" /><circle cx="12" cy="12" r="2.8" /></>,
  eyeOff: <><path d="M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z" /><path d="M4 4l16 16" /></>,
  printer: <><path d="M7 9V3.5h10V9" /><rect x="3.5" y="9" width="17" height="8" rx="2" /><path d="M7 14.5h10V21H7z" /></>,
  clock: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7v5l3.5 2" /></>,
  pen: <><path d="M15.5 4.5l4 4L9 19H5v-4z" /><path d="M13.5 6.5l4 4" /></>,
  plus: <path d="M12 5v14M5 12h14" />,
  doc: <><path d="M6 3.5h8l4 4V20.5H6z" /><path d="M14 3.5v4h4M9 12h6M9 15.5h6" /></>,
  send: <path d="M4 12l16-7.5-5.5 16-3-6.5z" />,
  cursor: <path d="M5 3l14 7.5-6 1.8L10 19z" />,
  lock: <><rect x="5" y="11" width="14" height="9.5" rx="2.5" /><path d="M8 11V8a4 4 0 0 1 8 0v3" /></>,
};
const Sym = ({n, size = 34, color = INK, sw = 2.4}) => <Ico d={I[n]} size={size} color={color} sw={sw} />;
const Chip = ({children, color = INK, bg = '#fff', size = 30, style = {}}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: 10, background: bg, color, border: `3px solid ${color === '#fff' ? INK : color}`, borderRadius: 999, padding: `${size * 0.3}px ${size * 0.6}px ${size * 0.14}px`, fontSize: size, fontWeight: 700, whiteSpace: 'nowrap', ...LAT, ...style}}>{children}</div>
);
const Q = ({F, t, size = 110, ch = '?', style = {}}) => !vis(F, t) ? null : (
  <div style={{width: size, height: size, borderRadius: size / 2, background: RED, color: '#fff', fontSize: size * 0.66, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', paddingTop: size * 0.1, boxSizing: 'border-box',
    border: `4px solid ${INK}`, boxShadow: `5px 6px 0 ${INK}`, ...popS(F, t, 9), ...style}}>{ch}</div>
);
const DeskIcon = ({size = 120}) => (
  <div style={{width: size, height: size, borderRadius: size * 0.26, background: OR, border: `${Math.max(3, size * 0.03)}px solid ${INK}`, boxShadow: `${size * 0.05}px ${size * 0.06}px 0 ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
    <svg viewBox="0 0 24 24" width={size * 0.66} height={size * 0.66} fill="none" stroke="#fff" strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round">
      <path d="M2.5 13.5l1.5-6h9l-1 6z" fill="rgba(255,255,255,0.25)" /><path d="M13 9.5h4l3.5 3.5v3h-8" /><path d="M2.5 13.5v2.5h10" /><circle cx="6.5" cy="17" r="1.9" fill={OR} /><circle cx="16.5" cy="17" r="1.9" fill={OR} />
      <path d="M5.5 7.5l1-2.5h4l1 2.5" />
    </svg>
  </div>
);
const Wordmark = ({size = 96}) => <div style={{...BRAND, fontSize: size, fontWeight: 800, letterSpacing: '-0.03em', color: INK}}>Crusher<span style={{color: OR}}>Desk</span></div>;
// handwritten-looking ruled paper
const PAPER_BG = {background: '#FFFDF6', backgroundImage: 'repeating-linear-gradient(180deg, transparent 0 61px, rgba(59,130,246,0.22) 61px 63px)'};
const HAND = {color: '#1D3A8A', fontWeight: 600};
// tear-off paper slip (zig-zag bottom)
const Slip = ({w = 300, children, style = {}, rot = 0}) => (
  <div style={{position: 'relative', width: w, transform: `rotate(${rot}deg)`, filter: `drop-shadow(5px 6px 0 ${INK})`, ...style}}>
    <div style={{background: '#FFFDF6', border: `3px solid ${INK}`, borderBottom: 'none', borderRadius: '14px 14px 0 0', padding: '16px 22px 10px'}}>{children}</div>
    <svg width={w} height={16} viewBox={`0 0 ${w} 16`} style={{display: 'block'}} preserveAspectRatio="none">
      <path d={`M0 0 ${Array.from({length: Math.ceil(w / 20)}, (_, i) => `L${i * 20 + 10} 14 L${Math.min(w, i * 20 + 20)} 0`).join(' ')} V0 Z`} fill="#FFFDF6" stroke={INK} strokeWidth={3} strokeLinejoin="round" />
      <path d={`M1.5 0 V0`} stroke={INK} />
    </svg>
  </div>
);
const Tap = ({F, t, x, y}) => {
  if (!vis(F, t - 0.25) || F > s(t) + 14) return null;
  const r = io(F, s(t), s(t) + 12, 0, 1);
  return (
    <div style={{...abs(x - 60, y - 60), width: 120, height: 120, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', inset: 60 - 60 * r, borderRadius: '50%', border: `4px solid ${INK}`, opacity: 1 - r}} />
      <div style={{position: 'absolute', left: 38, top: 38, width: 44, height: 44, borderRadius: 22, background: 'rgba(20,20,20,0.35)', transform: `scale(${F < s(t) ? 1.2 : 1 - 0.2 * r})`, opacity: io(F, s(t - 0.25), s(t - 0.25) + 4) * io(F, s(t) + 8, s(t) + 14, 1, 0)}} />
    </div>
  );
};

/* ================= scenes ================= */

/* 1. hook: is your stone crusher still run on paper receipts and a notebook? */
const HK = {x: 560, y: 1000, k: 42};
const Hook = ({F}) => {
  const dx = drive(F, 0, 3.2, -11, 4, Easing.inOut(Easing.quad));
  return (
    <AbsoluteFill>
      <Stage {...HK}>
        <Ground x={-6.5} y={-6.5} w={13} d={13} />
        <Road x={-6.5} y={1.4} w={13} d={2.6} />
        <Plant x={-3.6} y={-5.6} run={1} F={F} />
        <Pile x={3.4} y={-0.4} r={1.3} h={1.6} seed={3} />
        <Cabin x={3.6} y={-5.8} w={1.8} d={1.6} h={1.9} />
        <Dumper x={dx} y={1.7} load={1} op={Math.min(io(dx, -11, -9.5), io(dx, 3, 4, 1, 0))} />
      </Stage>
      <div style={{...abs(70, 200), ...up(F, 0, 6, 10)}}><Plate size={32} color={INK}><Sym n="pin" size={32} color="#fff" />स्टोन क्रशर प्लांट</Plate></div>
      {vis(F, K.paavti - 0.15) && <div style={{...abs(80, 330), ...popS(F, K.paavti - 0.15, 9)}}>
        <Slip w={380} rot={-6}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}><T size={34} w={800}>पावती</T><T size={26} w={600} color={RED}>नं. 0457</T></div>
          <div style={{height: 3, background: INK, margin: '8px 0 6px'}} />
          {[['गाडी', 'MH 12 KT 4521'], ['माल', '20 MM'], ['ब्रास', '6'], ['रक्कम', '₹ 19,200']].map(([a, b]) => <div key={a} style={{display: 'flex', justifyContent: 'space-between', height: 46, alignItems: 'center', borderBottom: '2px dashed rgba(20,20,20,0.18)'}}>
            <T size={24} w={600} color={MUTE}>{a}</T><T size={28} style={HAND}>{b}</T></div>)}
        </Slip>
      </div>}
      {vis(F, K.vahi - 0.15) && <div style={{...abs(560, 300), ...popS(F, K.vahi - 0.15, 9)}}>
        <div style={{width: 430, height: 400, transform: 'rotate(5deg)', borderRadius: 18, border: `3px solid ${INK}`, boxShadow: `8px 9px 0 ${INK}`, overflow: 'hidden', position: 'relative', ...PAPER_BG}}>
          <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 34, background: '#C2410C', borderRight: `3px solid ${INK}`}} />
          <div style={{position: 'absolute', left: 74, top: 0, bottom: 0, width: 3, background: 'rgba(229,72,77,0.45)'}} />
          <div style={{padding: '14px 20px 0 94px'}}>
            <T size={32} w={800} style={{height: 63}}>वही · 16/12</T>
            {['पाटील — 3 ट्रिप', 'शिंदे — उधार ₹8,000', 'डिझेल — ?', 'जाधव — 2 ब्रास'].map((l, i) => <div key={i} style={{height: 63, display: 'flex', alignItems: 'center', fontSize: 28, transform: `rotate(${i % 2 ? 0.8 : -0.6}deg)`, textDecoration: i === 2 ? 'line-through' : 'none', ...HAND, ...LAT, whiteSpace: 'nowrap'}}>{l}</div>)}
          </div>
        </div>
      </div>}
      <div style={{...abs(860, 240)}}><Q F={F} t={K.ka - 0.1} size={120} /></div>
    </AbsoluteFill>
  );
};

/* 2. trucks out, brass sold, credit pending: all question marks */
const DY = {x: 540, y: 1060, k: 40};
const DAY = [['गाड्या', 'truck', 'gadya', OR], ['ब्रास', 'rock', 'bras', TEAL], ['उधारी', 'rupee', 'udhari', RED]];
const Day = ({F}) => {
  const a = sc('day');
  const trucks = [0, 1, 2].map((i) => -11 + (((F - s(a)) / 30 * 4.2 + i * 6.5) % 20));
  return (
    <AbsoluteFill>
      <Stage {...DY}>
        <Ground x={-8} y={-3} w={16} d={6} />
        <Road x={-8} y={-1.3} w={16} d={2.6} />
        <Pile x={-3} y={-4.4} r={1.4} h={1.6} seed={5} /><Pile x={2.2} y={-4.2} r={1.1} h={1.3} c={STONE20} seed={6} />
        {trucks.map((x, i) => <Dumper key={i} x={x} y={-0.85} load={1} body={i === 1 ? OR2 : OR} op={Math.min(io(x, -11, -9.5), io(x, 7, 8.5, 1, 0))} />)}
      </Stage>
      {DAY.map(([l, ic, k, c], i) => {
        const t = K[k] - 0.15, on = vis(F, t);
        const settle = s(t) + 14;
        const flick = F < settle ? String(10 + ((F * 7 + i * 13) % 89)) : '?';
        return on && <div key={k} style={{...abs(70 + i * 320, 230), ...popS(F, t, 9)}}>
          <div style={{width: 300, background: '#fff', border: `4px solid ${INK}`, borderRadius: 28, boxShadow: `7px 8px 0 ${c}`, padding: '18px 0 10px', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <div style={{width: 76, height: 76, borderRadius: 20, background: c, border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n={ic} size={46} color="#fff" /></div>
            <div style={{fontSize: 108, fontWeight: 800, color: F < settle ? INK : RED, lineHeight: 1.05, marginTop: 8, ...LAT}}>{flick}</div>
            <T size={34} w={700}>{l}</T>
          </div>
        </div>;
      })}
      {vis(F, K.udhari + 0.3) && <div style={{...abs(250, 640), ...popS(F, K.udhari + 0.3, 9)}}><Chip size={34} color={RED}><Sym n="cal" size={36} color={RED} />दिवसभराचा हिशोब?</Chip></div>}
    </AbsoluteFill>
  );
};

/* 3. the evening total never matches */
const REG = [['गाड्या', '46', '48 ?'], ['ब्रास', '262', '275 ?'], ['रोख', '₹1,62,000', '₹1,48,500 ?'], ['उधारी', '₹4,10,000', '?']];
const Wrong = ({F}) => {
  const a = sc('wrong');
  return (
    <AbsoluteFill>
      <div style={{...abs(90, 190), ...popS(F, a + 0.05, 9)}}><Tag size={32}><Sym n="sun" size={36} color={ORT} />संध्याकाळी · 7:30</Tag></div>
      <div style={{...abs(110, 320), transform: `rotate(-2deg) translateX(${shake(F, K.chukto, 0.45, 8)}px)`, ...up(F, a + 0.1, 9, 40)}}>
        <div style={{width: 860, height: 640, borderRadius: 22, border: `3px solid ${INK}`, boxShadow: `9px 11px 0 ${INK}`, overflow: 'hidden', position: 'relative', ...PAPER_BG, backgroundPosition: '0 30px'}}>
          <div style={{position: 'absolute', left: 90, top: 0, bottom: 0, width: 3, background: 'rgba(229,72,77,0.45)'}} />
          <div style={{padding: '24px 40px 0 120px'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12, height: 80}}><Sym n="book" size={40} color="#C2410C" /><T size={40} w={800}>आजचा हिशोब</T></div>
            <div style={{display: 'flex', height: 54, alignItems: 'center'}}><T size={24} w={600} color={MUTE} style={{width: 190}}> </T><T size={24} w={700} color={MUTE} style={{width: 230}}>वहीत</T><T size={24} w={700} color={MUTE}>पावत्यांत</T></div>
            {REG.map(([l, v1, v2], i) => {
              const t = a + 0.35 + i * 0.28;
              return <div key={l} style={{display: 'flex', height: 100, alignItems: 'center', borderBottom: '2px solid rgba(59,130,246,0.25)', opacity: io(F, s(t), s(t) + 5)}}>
                <T size={34} w={700} style={{width: 190}}>{l}</T>
                <T size={38} style={{width: 230, ...HAND, transform: 'rotate(-1deg)'}}>{v1}</T>
                <T size={38} style={{...HAND, color: '#B42318', transform: 'rotate(1deg)'}}>{v2}</T>
              </div>;
            })}
          </div>
        </div>
      </div>
      <Center y={1050}><Stamp F={F} t={K.chukto} rot={-7} size={72}>हिशोब चुकला!</Stamp></Center>
    </AbsoluteFill>
  );
};

/* 4. no network at the gate */
const GN = {x: 540, y: 900, k: 44};
const Net = ({F}) => {
  const a = sc('net');
  const spin = (F * 12) % 360;
  const [ox, oy] = at(GN, 0.6, 1.4, 2.6);
  return (
    <AbsoluteFill>
      <Stage {...GN}>
        <Ground x={-6} y={-4.4} w={12} d={8.4} />
        <Road x={-6} y={-1.3} w={12} d={3} />
        <Cabin x={-1.0} y={-4.3} w={1.8} d={1.6} h={1.9} />
        <Dumper x={drive(F, a, 1.4, -10, -4, Easing.out(Easing.cubic))} y={-0.9} load={1} />
        <Gate x={0.8} y={-1.9} open={0} len={3.5} />
        <Person x={0.6} y={2.4} c={TEAL} hat={YEL} sc={1.8} head="#7A4C33" />
      </Stage>
      {vis(F, a + 0.1) && <div style={{...abs(ox + 40, oy - 360), ...up(F, a + 0.1, 9, 30)}}>
        <Card x={0} y={0} w={330} h={300} r={30} style={{position: 'relative', background: '#1E2229', padding: '22px 24px'}}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
            <T size={22} w={600} color="rgba(255,255,255,0.7)">9:41</T>
            <svg width={60} height={22} viewBox="0 0 30 11">{[0, 1, 2, 3].map((i) => <rect key={i} x={i * 5} y={8 - i * 2.4} width={3.4} height={3 + i * 2.4} rx={0.8} fill={i === 0 ? RED : 'rgba(255,255,255,0.22)'} />)}</svg>
          </div>
          <div style={{display: 'flex', justifyContent: 'center', marginTop: 30}}>
            <svg width={84} height={84} viewBox="0 0 40 40" style={{transform: `rotate(${spin}deg)`}}><circle cx="20" cy="20" r="16" fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth="5" /><path d="M20 4a16 16 0 0 1 16 16" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" /></svg>
          </div>
          <T size={28} w={600} color="#fff" style={{textAlign: 'center', marginTop: 20}}>लोड होत आहे…</T>
        </Card>
      </div>}
      {vis(F, K.network - 0.1) && <Center y={230} style={popS(F, K.network - 0.1, 9)}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: '#fff', border: `4px solid ${RED}`, borderRadius: 999, padding: '14px 34px 6px', boxShadow: `6px 7px 0 ${RED}`, transform: `rotate(${shake(F, K.nasta, 0.5, 3)}deg)`}}>
          <Sym n="wifiOff" size={58} color={RED} sw={2.6} /><T size={46} w={800} color={RED}>नेटवर्क नाही</T>
        </div>
      </Center>}
    </AbsoluteFill>
  );
};

/* 5. difficult English software */
const EN_F = [['Consignee GSTIN', ''], ['HSN / SAC Code', ''], ['Tare Weight (MT)', ''], ['Royalty Pass No.', '']];
const English = ({F}) => {
  const a = sc('english');
  const [px, py] = [170, 1180];
  return (
    <AbsoluteFill>
      <div style={{...abs(90, 230), ...up(F, a + 0.05, 9, 40), transform: `rotate(-1.5deg) translateY(${io(F, s(a + 0.05), s(a + 0.05) + 9, 40, 0)}px)`}}>
        <Card x={0} y={0} w={900} h={760} r={20} style={{position: 'relative', overflow: 'hidden', fontFamily: 'Anek, sans-serif'}}>
          <div style={{height: 70, background: '#2B3A55', display: 'flex', alignItems: 'center', gap: 12, padding: '0 22px', borderBottom: `3px solid ${INK}`}}>
            {[RED, YEL, GRN].map((c) => <div key={c} style={{width: 18, height: 18, borderRadius: 9, background: c}} />)}
            <T size={26} w={600} color="#fff" style={{marginLeft: 14}}>Dispatch Challan Entry — v2.3</T>
          </div>
          <div style={{height: 54, background: '#EEF1F6', display: 'flex', gap: 30, alignItems: 'center', padding: '4px 24px 0', borderBottom: '2px solid #C9D1DE'}}>
            {['File', 'Masters', 'Transactions', 'GST Reports', 'Utilities'].map((m) => <T key={m} size={22} w={500} color="#334">{m}</T>)}
          </div>
          <div style={{padding: '26px 34px 0'}}>
            {EN_F.map(([l], i) => {
              const t = K.english - 0.3 + i * 0.18;
              return <div key={l} style={{display: 'flex', alignItems: 'center', height: 92, opacity: io(F, s(t), s(t) + 5)}}>
                <T size={28} w={600} color="#334" style={{width: 330}}>{l} <span style={{color: RED}}>*</span></T>
                <div style={{flex: 1, height: 58, border: `2px solid ${vis(F, K.jamat) && i === 1 ? RED : '#AAB4C3'}`, borderRadius: 8, background: vis(F, K.jamat) && i === 1 ? '#FFF0F0' : '#fff'}} />
              </div>;
            })}
            <div style={{display: 'flex', gap: 18, justifyContent: 'flex-end', marginTop: 24}}>
              {['Validate', 'Post Voucher', 'Submit'].map((b, i) => <div key={b} style={{padding: '12px 26px 6px', borderRadius: 8, border: '2px solid #2B3A55', background: i === 2 ? '#2B3A55' : '#fff', color: i === 2 ? '#fff' : '#2B3A55', fontSize: 24, fontWeight: 600}}>{b}</div>)}
            </div>
          </div>
          {vis(F, K.jamat) && <div style={{position: 'absolute', left: 120, right: 120, top: 330, ...popS(F, K.jamat, 8)}}>
            <div style={{background: '#fff', border: `3px solid ${RED}`, borderRadius: 14, boxShadow: `6px 7px 0 ${RED}`, padding: '18px 26px 10px', display: 'flex', alignItems: 'center', gap: 18}}>
              <Dot n="!" size={56} color={RED} style={{fontSize: 34}} />
              <div><T size={28} w={700} color={RED}>Error 0x4F2</T><T size={24} w={500} color="#334">Invalid HSN code. Please re-enter.</T></div>
            </div>
          </div>}
        </Card>
      </div>
      <Stage x={px} y={py} k={60}><Person x={0} y={0} c={TEAL} hat={YEL} sc={2.2} head="#7A4C33" /></Stage>
      {[0, 1, 2].map((i) => <div key={i} style={{...abs(250 + i * 120, 1060 - (i % 2) * 50)}}><Q F={F} t={K.jamat - 0.05 + i * 0.12} size={86 - i * 8} /></div>)}
      {vis(F, K.operator - 0.1) && <div style={{...abs(640, 1080), ...popS(F, K.operator - 0.1, 9)}}><Plate size={30} color={INK}><Sym n="user" size={32} color="#fff" />ऑपरेटर</Plate></div>}
    </AbsoluteFill>
  );
};

/* 6. diesel and small expense notes slip away */
const SLIPS = [['डिझेल', '₹3,500', -8, 120, 300], ['टायर पंक्चर', '₹400', 6, 600, 260], ['JCB भाडे', '₹1,200', -4, 560, 620], ['चहा-नाश्ता', '₹250', 7, 110, 700], ['ग्रीस / ऑइल', '₹650', -6, 340, 960]];
const Diesel = ({F}) => {
  const a = sc('diesel');
  const ts = [K.diesel - 0.15, K.kharch - 0.15, K.kharch + 0.15, K.nondi - 0.1, K.nondi + 0.2];
  const lost = Math.round(io(F, s(K.sutat), s(K.sutat) + 24, 0, 6000, Easing.out(Easing.cubic)));
  return (
    <AbsoluteFill>
      {SLIPS.map(([l, v, r, x, y], i) => {
        const t = ts[i];
        if (!vis(F, t)) return null;
        const fly = io(F, s(K.sutat) + i * 3, s(K.sutat) + i * 3 + 26, 0, 1, Easing.in(Easing.quad));
        return <div key={l} style={{...abs(x + fly * (i % 2 ? 700 : -700), y - fly * 300), opacity: 1 - fly, ...popS(F, t, 9)}}>
          <Slip w={360} rot={r + fly * (i % 2 ? 40 : -40)}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <div style={{width: 54, height: 54, borderRadius: 14, background: i === 0 ? OR : '#F1EEE6', border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n={i === 0 ? 'fuel' : 'doc'} size={32} color={i === 0 ? '#fff' : INK} /></div>
              <div><T size={30} w={700}>{l}</T><T size={34} style={HAND}>{v}</T></div>
            </div>
          </Slip>
        </div>;
      })}
      {vis(F, K.sutat) && <Center y={1130} style={popS(F, K.sutat, 9)}>
        <div style={{background: '#fff', border: `4px solid ${INK}`, borderRadius: 30, padding: '18px 36px 10px', boxShadow: `9px 11px 0 ${RED}`, textAlign: 'center'}}>
          <T size={28} w={600} color={MUTE}>रोज सुटलेल्या नोंदी (उदा.)</T>
          <div style={{fontSize: 84, fontWeight: 800, color: RED, lineHeight: 1.05, ...LAT}}>−₹ {fmt(lost)}</div>
        </div>
      </Center>}
    </AbsoluteFill>
  );
};

/* 7. made for Maharashtra's crusher owners: CrusherDesk */
const INX = {x: 540, y: 1100, k: 36};
const Intro = ({F}) => {
  const a = sc('intro');
  const t = K.desk - 0.15;
  return (
    <AbsoluteFill>
      <Stage {...INX} style={{opacity: 0.9}}>
        <Ground x={-7} y={-4} w={14} d={8} />
        <Road x={-7} y={1.2} w={14} d={2.4} />
        <Plant x={-4.6} y={-3.6} run={1} F={F} />
        <Pile x={3.4} y={-2.2} r={1.4} h={1.8} seed={7} /><Pile x={5.4} y={-0.4} r={1.1} h={1.3} c={STONE20} seed={8} />
        <Dumper x={drive(F, a, 4, -10, 6, Easing.linear)} y={1.6} load={1} />
        {[-2.2, 0, 2.2].map((y, i) => <Person key={i} x={5.2} y={y + 3} c={['#5B6470', OR, BLUE][i]} head="#7A4C33" sc={1.7} />)}
      </Stage>
      {vis(F, K.maha - 0.15) && !vis(F, t) && <Center y={360} style={popS(F, K.maha - 0.15, 9)}>
        <Plate size={44} color={INK}><Sym n="pin" size={44} color="#fff" />महाराष्ट्रातील</Plate>
        <div style={{marginTop: 26, ...popS(F, K.malak - 0.1, 9)}}><Tag size={52}>क्रशर मालकांसाठी</Tag></div>
      </Center>}
      {vis(F, t) && <>
        <Center y={230}><div style={{transform: `scale(${pop(F, t, 12)}) rotate(${io(F, s(t), s(t) + 10, -12, 0)}deg)`}}><DeskIcon size={230} /></div></Center>
        <Center y={510} style={up(F, t + 0.12, 10, 30)}><Wordmark size={118} /></Center>
        <Center y={660} style={up(F, t + 0.35, 10, 20)}><T size={34} w={500} color={MUTE}>by Outgrid Labs</T></Center>
      </>}
    </AbsoluteFill>
  );
};

/* ---------- the CrusherDesk phone app (pt units inside IPhone) ---------- */
const UIF = 'MaiUI, Anek, sans-serif';
const Ux = ({z = 16, w = 500, c = INK, children, style = {}}) => <div style={{fontFamily: UIF, fontSize: z, fontWeight: w, color: c, lineHeight: 1.25, whiteSpace: 'nowrap', ...style}}>{children}</div>;
const AppTop = ({title = 'CrusherDesk', right}) => (
  <div style={{...abs(20, 62), width: SW - 40, display: 'flex', alignItems: 'center', gap: 10}}>
    <div style={{transform: 'scale(0.4)', transformOrigin: '0 0', width: 44, height: 44}}><DeskIcon size={110} /></div>
    <Ux z={22} w={700}>{title}</Ux>
    <div style={{marginLeft: 'auto'}}>{right}</div>
  </div>
);

/* 8. fully in Marathi, simple app */
const HOME_BTN = [['नवीन एन्ट्री', 'plus', OR, '#fff'], ['आजच्या गाड्या', 'truck', '#fff', INK], ['उधारी', 'rupee', '#fff', INK], ['खर्च / डिझेल', 'fuel', '#fff', INK]];
const Marathi = ({F}) => {
  const a = sc('marathi');
  const slide = io(F, s(a), s(a) + 14, 1, 0, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill>
      <div style={{...abs(290, 210 + slide * 900), transform: `rotate(${-2 + 3 * slide}deg)`}}>
        <IPhone w={500}>
          <div style={{position: 'absolute', inset: 0, background: '#F4F2EE'}}>
            <StatusBar />
            <AppTop right={<div style={{padding: '4px 10px 1px', borderRadius: 8, background: '#E9F7EE', border: `1.5px solid ${GRN}`}}><Ux z={13} w={700} c={GRN}>मराठी</Ux></div>} />
            <Ux z={28} w={700} style={{...abs(20, 128)}}>नमस्कार, पाटील साहेब</Ux>
            <Ux z={16} w={500} c={MUTE} style={{...abs(20, 168)}}>आज काय करायचं?</Ux>
            {HOME_BTN.map(([l, ic, bg, fg], i) => {
              const hl = vis(F, K.sadha) ? io(F, s(K.sadha) + i * 3, s(K.sadha) + i * 3 + 5) * io(F, s(K.sadha) + i * 3 + 9, s(K.sadha) + i * 3 + 16, 1, 0) : 0;
              return <div key={l} style={{...abs(16 + (i % 2) * 189, 210 + Math.floor(i / 2) * 196), width: 181, height: 182, borderRadius: 24, background: bg, border: `2px solid ${i === 0 ? OR : 'rgba(20,20,20,0.08)'}`,
                boxShadow: '0 2px 6px rgba(0,0,0,0.06)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 14, transform: `scale(${1 + 0.06 * hl})`}}>
                <div style={{width: 70, height: 70, borderRadius: 20, background: i === 0 ? 'rgba(255,255,255,0.25)' : '#FFF1E6', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n={ic} size={40} color={i === 0 ? '#fff' : ORT} sw={2.2} /></div>
                <Ux z={19} w={700} c={fg}>{l}</Ux>
              </div>;
            })}
            <Ux z={17} w={700} style={{...abs(20, 616)}}>आजचा सारांश</Ux>
            {[['गाड्या', '48'], ['ब्रास', '286'], ['रोख', '₹1,84,500']].map(([l, v], i) => <div key={l} style={{...abs(16 + i * 126, 650), width: 118, height: 84, borderRadius: 16, background: '#fff', padding: '12px 12px', boxSizing: 'border-box'}}>
              <Ux z={13} w={600} c={MUTE}>{l}</Ux><Ux z={i === 2 ? 17 : 24} w={700} style={{marginTop: 6}}>{v}</Ux></div>)}
          </div>
        </IPhone>
      </div>
      {vis(F, K.marathit - 0.15) && <div style={{...abs(60, 300), ...popS(F, K.marathit - 0.15, 9)}}>
        <div style={{background: '#fff', border: `4px solid ${INK}`, borderRadius: 26, boxShadow: `7px 8px 0 ${GRN}`, padding: '16px 26px 8px', textAlign: 'center'}}>
          <div style={{fontSize: 76, fontWeight: 800, color: GRN, lineHeight: 1}}>१००%</div><T size={36} w={700}>मराठी</T>
        </div>
      </div>}
      {vis(F, K.marathit + 0.1) && <div style={{...abs(60, 560), ...popS(F, K.marathit + 0.1, 9)}}><Chip size={28} color={RED} style={{textDecoration: 'line-through'}}>English</Chip></div>}
      {vis(F, K.sadha - 0.1) && <div style={{...abs(640, 1180), ...popS(F, K.sadha - 0.1, 9)}}><Chip size={32} color="#fff" bg={OR}><Sym n="check" size={34} color="#fff" sw={3} />साधं · मोठी बटणं</Chip></div>}
    </AbsoluteFill>
  );
};

/* 9 + 10. gate entry in 10 seconds; works offline */
const GT = {x: 540, y: 580, k: 40};
const FIELDS = [['गाडी नंबर', 'MH 12 KT 4521', 'gaadi'], ['ग्राहक', 'पाटील कन्स्ट्रक्शन', 'grahak'], ['ब्रास', '6 ब्रास · 20 MM', 'bras21']];
const GateScene = ({F, offline}) => {
  const a = sc(offline ? 'offline' : 'entry');
  const saveT = K.entry + 0.3;
  const open = offline ? 1 : io(F, s(saveT), s(saveT) + 8, 0, 1, ease);
  const x1 = offline ? -3 + ((F - s(a)) / 30) * 6 : F < s(saveT + 0.2) ? drive(F, a, 1.3, -10, -3.8, Easing.out(Easing.cubic)) : drive(F, saveT + 0.15, 1.4, -3.8, 8, Easing.in(Easing.quad));
  const x2 = offline ? drive(F, a + 0.6, 1.6, -11, -3.8, Easing.out(Easing.cubic)) : -20;
  return (
    <Stage {...GT}>
      <Ground x={-6} y={-4.4} w={12} d={8.4} />
      <Road x={-6} y={-1.3} w={12} d={3} />
      <Cabin x={-1.0} y={-4.3} w={1.8} d={1.6} h={1.9} />
      {x1 > -10 && x1 < 8 && <Dumper x={x1} y={-0.9} load={1} op={Math.min(io(x1, -10, -8.5), io(x1, 5, 7.5, 1, 0))} />}
      {offline && x2 > -11 && <Dumper x={x2} y={-0.9} load={1} body={OR2} op={io(x2, -11, -9.5)} />}
      <Gate x={0.8} y={-1.9} open={open} len={3.5} />
    </Stage>
  );
};
const EntryCard = ({children, head, y = 850, h = 510}) => (
  <div style={{...abs(110, y)}}>
    <Card x={0} y={0} w={860} h={h} r={30} style={{position: 'relative', overflow: 'hidden'}}>
      <div style={{height: 92, background: INK, display: 'flex', alignItems: 'center', gap: 16, padding: '0 24px'}}>
        <DeskIcon size={58} /><T size={34} w={700} color="#fff">गेट एन्ट्री</T>{head}
      </div>
      {children}
    </Card>
  </div>
);
const Entry = ({F}) => {
  const a = sc('entry');
  const saveT = K.entry + 0.3;
  const sec = Math.min(10, Math.max(0, (F - s(K.das - 0.1)) / 30 * (10 / Math.max(0.5, saveT - K.das + 0.1))));
  return (
    <AbsoluteFill>
      <GateScene F={F} />
      {vis(F, K.das - 0.15) && <div style={{...abs(700, 200), ...popS(F, K.das - 0.15, 9)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, background: OR, border: `4px solid ${INK}`, borderRadius: 24, padding: '12px 26px 4px', boxShadow: `6px 7px 0 ${INK}`}}>
          <Sym n="clock" size={54} color="#fff" sw={2.6} /><div style={{fontSize: 70, fontWeight: 800, color: '#fff', lineHeight: 1, ...LAT}}>{Math.floor(sec)}<span style={{fontSize: 34}}> सेकंद</span></div>
        </div>
      </div>}
      <div style={up(F, a + 0.15, 10, 40)}>
        <EntryCard head={<Chip size={24} color="#fff" bg="transparent" style={{marginLeft: 'auto', border: '3px solid #fff'}}>#1049</Chip>}>
          <div style={{padding: '22px 30px 0'}}>
            {FIELDS.map(([l, v, k]) => {
              const on = vis(F, K[k] - 0.1), done = vis(F, K[k] + 0.3);
              return <div key={k} style={{display: 'flex', alignItems: 'center', gap: 20, height: 92, borderBottom: `2px solid ${FAINT}`}}>
                <T size={30} w={600} color={MUTE} style={{width: 190}}>{l}</T>
                <div style={{flex: 1, height: 66, borderRadius: 14, border: `3px solid ${on && !done ? OR : on ? INK : FAINT}`, display: 'flex', alignItems: 'center', padding: '4px 18px 0', background: on && !done ? '#FFF4EC' : '#fff'}}>
                  <T size={34} w={700}>{on ? typed(F, K[k] - 0.1, 0.35, v) : ''}</T>
                </div>
                <div style={{width: 44}}>{done && <div style={popS(F, K[k] + 0.3, 6)}><Dot n="✓" size={44} color={GRN} style={{fontSize: 24}} /></div>}</div>
              </div>;
            })}
          </div>
          <div style={{position: 'absolute', right: 30, bottom: 24, display: 'flex', alignItems: 'center', gap: 16}}>
            {vis(F, saveT + 0.1) && <div style={popS(F, saveT + 0.1, 8)}><Chip size={26} color={GRN}><Sym n="check" size={28} color={GRN} sw={3} />एन्ट्री सेव्ह · गेट उघडलं</Chip></div>}
            <div style={{height: 66, padding: '6px 40px 0', borderRadius: 16, background: vis(F, saveT) ? GRN : OR, border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', transform: `scale(${vis(F, saveT) ? 1 + 0.08 * io(F, s(saveT), s(saveT) + 3, 1, 0) : 1})`}}><T size={32} w={700} color="#fff">सेव्ह</T></div>
          </div>
        </EntryCard>
      </div>
    </AbsoluteFill>
  );
};

const LIST = [['MH 12 KT 4521', 'पाटील कन्स्ट्रक्शन', '6'], ['MH 14 GH 2093', 'शिंदे बिल्डर्स', '5'], ['MH 12 RQ 7710', 'जाधव ट्रान्सपोर्ट', '6'], ['MH 42 B 3307', 'साई डेव्हलपर्स', '7']];
const Offline = ({F}) => {
  const a = sc('offline');
  const n = 2 + LIST.slice(2).filter((_, i) => vis(F, K.offline - 0.3 + i * 0.35)).length;
  const [tx, ty] = at(GT, 0.3, -3.2, 3.2);
  const t0 = Math.min(K.internet - 0.1, a + 0.2);
  return (
    <AbsoluteFill>
      <GateScene F={F} offline />
      {vis(F, t0) && <div style={{...abs(tx - 150, ty - 150), ...popS(F, t0, 9)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, background: '#fff', border: `4px solid ${RED}`, borderRadius: 999, padding: '10px 26px 4px', boxShadow: `5px 6px 0 ${RED}`}}><Sym n="wifiOff" size={46} color={RED} sw={2.6} /><T size={34} w={700} color={RED}>इंटरनेट नाही</T></div>
      </div>}
      <EntryCard head={<Chip size={24} color="#fff" bg={vis(F, K.offline - 0.1) ? GRN : RED} style={{marginLeft: 'auto', borderColor: vis(F, K.offline - 0.1) ? GRN : RED}}>ऑफलाईन मोड</Chip>}>
        <div style={{padding: '14px 30px 0'}}>
          {LIST.slice(0, n).map(([v, m, b], i) => <div key={v} style={{display: 'flex', alignItems: 'center', gap: 18, height: 84, borderBottom: `2px solid ${FAINT}`, ...(i >= 2 ? up(F, K.offline - 0.3 + (i - 2) * 0.35, 6, 20) : {})}}>
            <div style={{width: 56, height: 56, borderRadius: 14, background: '#FFF1E6', border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="truck" size={34} color={ORT} /></div>
            <T size={28} w={700} style={{width: 250}}>{v}</T><T size={26} w={500} color={MUTE} style={{width: 260}}>{m}</T><T size={26} w={600}>{b} ब्रास</T>
            <div style={{marginLeft: 'auto'}}><Dot n="✓" size={42} color={GRN} style={{fontSize: 22}} /></div>
          </div>)}
        </div>
        {vis(F, K.offline) && <div style={{position: 'absolute', left: 30, bottom: 22, ...popS(F, K.offline, 8)}}><Chip size={28} color={GRN}><Sym n="check" size={30} color={GRN} sw={3} />नेट नसतानाही अ‍ॅप चालू</Chip></div>}
      </EntryCard>
    </AbsoluteFill>
  );
};

/* 11. receipt → WhatsApp or print */
const RC = [['तारीख', '16/12 · 2:41 PM'], ['गाडी', 'MH 12 KT 4521'], ['ग्राहक', 'पाटील कन्स्ट्रक्शन'], ['माल', '20 MM खडी · 6 ब्रास'], ['दर', '₹ 3,200 / ब्रास']];
const Receipt = ({F}) => {
  const a = sc('receipt');
  const t0 = Math.min(K.save - 0.1, a + 0.15);
  const feed = io(F, s(K.print - 0.1), s(K.print) + 30, 0, 1, Easing.linear);
  return (
    <AbsoluteFill>
      {vis(F, t0) && <div style={{...abs(250, 190), ...popS(F, t0, 10)}}>
        <Slip w={580} rot={-2}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14}}><DeskIcon size={64} /><div><T size={34} w={800}>पावती #1049</T><T size={22} w={500} color={MUTE}>CrusherDesk · श्री गणेश स्टोन क्रशर</T></div></div>
          <div style={{height: 3, background: INK, margin: '12px 0 4px'}} />
          {RC.map(([l, v]) => <div key={l} style={{display: 'flex', justifyContent: 'space-between', height: 50, alignItems: 'center', borderBottom: '2px dashed rgba(20,20,20,0.16)'}}><T size={24} w={600} color={MUTE}>{l}</T><T size={26} w={700}>{v}</T></div>)}
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 70}}><T size={30} w={800}>एकूण</T><T size={42} w={800} color={GRN}>₹ 19,200</T></div>
        </Slip>
      </div>}
      {vis(F, K.wa - 0.2) && <div style={{...abs(60, 830), ...up(F, K.wa - 0.2, 8, 40)}}>
        <Card x={0} y={0} w={500} h={440} r={26} style={{position: 'relative', overflow: 'hidden', transform: 'rotate(-2deg)'}}>
          <div style={{height: 84, background: WA_D, display: 'flex', alignItems: 'center', gap: 14, padding: '0 20px', borderBottom: `3px solid ${INK}`}}>
            <div style={{width: 52, height: 52, borderRadius: 26, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Logo src="whatsapp.svg" size={38} /></div>
            <T size={28} w={700} color="#fff">पाटील कन्स्ट्रक्शन</T>
          </div>
          <div style={{position: 'absolute', left: 0, right: 0, top: 87, bottom: 0, background: '#EFE7DD', padding: '22px 20px'}}>
            <div style={{marginLeft: 'auto', width: 360, background: '#D9FDD3', borderRadius: 18, padding: 12, boxShadow: '0 2px 0 rgba(0,0,0,0.12)', ...popS(F, K.wa + 0.1, 9), transformOrigin: '100% 0'}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 12, background: 'rgba(255,255,255,0.7)', borderRadius: 12, padding: '12px 14px 8px'}}>
                <div style={{width: 54, height: 64, borderRadius: 8, background: RED, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><T size={18} w={800} color="#fff">PDF</T></div>
                <div><T size={24} w={700}>पावती #1049</T><T size={20} w={500} color={MUTE}>₹ 19,200 · 6 ब्रास</T></div>
              </div>
              <div style={{display: 'flex', justifyContent: 'flex-end', gap: 6, marginTop: 6}}><T size={18} w={500} color={MUTE}>2:41 PM</T><T size={20} w={700} color="#34B7F1">✓✓</T></div>
            </div>
          </div>
        </Card>
      </div>}
      {vis(F, K.print - 0.3) && <div style={{...abs(600, 900), ...up(F, K.print - 0.3, 8, 40)}}>
        <div style={{position: 'relative', width: 400, height: 420}}>
          {/* slip feeding out (drawn first, emerges from the slot) */}
          <div style={{position: 'absolute', left: 80, top: 150, width: 240, height: 260 * feed, overflow: 'hidden'}}>
            <div style={{width: 240, height: 260, background: '#fff', border: `3px solid ${INK}`, borderTop: 'none', padding: '12px 18px', boxSizing: 'border-box'}}>
              <T size={22} w={800}>पावती #1049</T>
              {[0, 1, 2, 3].map((i) => <div key={i} style={{height: 8, borderRadius: 4, background: FAINT, margin: '14px 0', width: [170, 140, 180, 120][i]}} />)}
              <T size={24} w={800} color={GRN}>₹ 19,200</T>
            </div>
          </div>
          <div style={{position: 'absolute', left: 0, top: 0, width: 400, height: 160, background: '#3B414B', border: `3px solid ${INK}`, borderRadius: 26, boxShadow: `7px 8px 0 ${INK}`, display: 'flex', alignItems: 'center', gap: 16, padding: '0 24px', boxSizing: 'border-box'}}>
            <Sym n="printer" size={56} color="#fff" /><T size={32} w={700} color="#fff">प्रिंट</T>
            <div style={{marginLeft: 'auto', width: 18, height: 18, borderRadius: 9, background: Math.floor(F / 6) % 2 ? GRN : '#2a6b3d'}} />
            <div style={{position: 'absolute', left: 70, right: 70, bottom: 14, height: 10, borderRadius: 5, background: '#14171c'}} />
          </div>
        </div>
      </div>}
    </AbsoluteFill>
  );
};

/* 12 + 14. owner dashboard: credit, cash, boulder inward, diesel; operator can hide amounts */
const TILES = [['पार्टी उधारी', 485200, '₹', 'udhari28', RED, 'rupee'], ['जमा रोख', 184500, '₹', 'rokh', GRN, 'rupee'], ['बोल्डर आवक', 38, '', 'boulder', TEAL, 'rock'], ['डिझेल', 42300, '₹', 'diesel31', OR, 'fuel']];
const PARTIES = [['पाटील कन्स्ट्रक्शन', 120000], ['शिंदे बिल्डर्स', 86500], ['जाधव ट्रान्सपोर्ट', 54000]];
const Dash = ({F, hide = 0, hlOn = true, toggle, tapT}) => {
  const dots = (pre) => <span style={{letterSpacing: '0.12em'}}>{pre}••••</span>;
  return (
    <div style={{position: 'absolute', inset: 0, background: '#F4F2EE'}}>
      <StatusBar />
      <AppTop right={toggle} />
      <Ux z={30} w={700} style={{...abs(20, 122)}}>आजचा हिशोब</Ux>
      <Ux z={15} w={500} c={MUTE} style={{...abs(20, 162)}}>16 डिसेंबर · लाईव्ह <span style={{color: GRN}}>●</span></Ux>
      {TILES.map(([l, v, pre, k, c, ic], i) => {
        const hl = hlOn ? io(F, s(K[k]) - 3, s(K[k]) + 2) * io(F, s(K[k]) + 16, s(K[k]) + 26, 1, 0) : 0;
        const val = hlOn ? io(F, s(K[k]) - 4, s(K[k]) + 12, 0, v, Easing.out(Easing.cubic)) : v;
        const isMoney = pre === '₹';
        return <div key={k} style={{...abs(16 + (i % 2) * 189, 196 + Math.floor(i / 2) * 142), width: 181, height: 130, borderRadius: 20, background: '#fff', border: `2px solid ${hl > 0.05 ? c : 'rgba(20,20,20,0.08)'}`,
          boxShadow: hl > 0.05 ? `0 0 0 ${4 * hl}px ${c}33` : '0 1px 2px rgba(0,0,0,0.06)', padding: '14px 16px', boxSizing: 'border-box', transform: `scale(${1 + 0.05 * hl})`}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 6}}><Sym n={ic} size={18} color={c} sw={2.4} /><Ux z={15} w={600} c={MUTE}>{l}</Ux></div>
          <div style={{position: 'relative', height: 46, marginTop: 12}}>
            <Ux z={isMoney ? 27 : 34} w={700} c={c} style={{position: 'absolute', opacity: isMoney ? 1 - hide : 1}}>{pre}{isMoney ? fmt(val) : Math.round(val)}{isMoney ? '' : <span style={{fontSize: 15, color: MUTE}}> गाड्या</span>}</Ux>
            {isMoney && hide > 0 && <Ux z={27} w={700} c={MUTE} style={{position: 'absolute', opacity: hide}}>{dots('₹')}</Ux>}
          </div>
        </div>;
      })}
      <Ux z={17} w={700} style={{...abs(20, 488)}}>पार्टीनुसार उधारी</Ux>
      {PARTIES.map(([p, v], i) => <div key={p} style={{...abs(16, 520 + i * 70), width: SW - 32, height: 62, borderRadius: 14, background: '#fff', display: 'flex', alignItems: 'center', gap: 12, padding: '0 14px', boxSizing: 'border-box'}}>
        <div style={{width: 36, height: 36, borderRadius: 18, background: ['#FFE4D4', '#D7F3EF', '#E0E7FF'][i], display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ux z={16} w={700}>{p[0]}</Ux></div>
        <Ux z={15} w={700}>{p}</Ux>
        <div style={{marginLeft: 'auto', position: 'relative', width: 100, height: 22}}>
          <Ux z={16} w={700} c={RED} style={{position: 'absolute', right: 0, opacity: 1 - hide}}>₹{fmt(v)}</Ux>
          {hide > 0 && <Ux z={16} w={700} c={MUTE} style={{position: 'absolute', right: 0, opacity: hide}}>{dots('₹')}</Ux>}
        </div>
      </div>)}
      <Ux z={17} w={700} style={{...abs(20, 740)}}>ताज्या एन्ट्री</Ux>
      {LIST.slice(0, 1).map(([v, m, b]) => <div key={v} style={{...abs(16, 772), width: SW - 32, height: 62, borderRadius: 14, background: '#fff', display: 'flex', alignItems: 'center', gap: 12, padding: '0 14px', boxSizing: 'border-box'}}>
        <div style={{width: 36, height: 36, borderRadius: 10, background: '#FFF1E6', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="truck" size={22} color={ORT} sw={2} /></div>
        <div><Ux z={15} w={700}>{v}</Ux><Ux z={13} w={500} c={MUTE}>{m} · {b} ब्रास</Ux></div>
        <Ux z={13} w={500} c={MUTE} style={{marginLeft: 'auto'}}>2:41 PM</Ux>
      </div>)}
    </div>
  );
};
const PW = 500;
const Ledger = ({F}) => {
  const a = sc('ledger');
  const slide = io(F, s(a), s(a) + 14, 1, 0, Easing.out(Easing.cubic));
  const side = [['उधारी', 'udhari28', RED, 'rupee'], ['रोख', 'rokh', GRN, 'rupee'], ['बोल्डर', 'boulder', TEAL, 'rock'], ['डिझेल', 'diesel31', OR, 'fuel']];
  return (
    <AbsoluteFill>
      <div style={{...abs(470, 200 + slide * 900), transform: `rotate(${2 + 3 * slide}deg)`}}><IPhone w={PW}><Dash F={F} /></IPhone></div>
      {side.map(([l, k, c, ic], i) => vis(F, K[k] - 0.15) && <div key={k} style={{...abs(60, 300 + i * 230), ...popS(F, K[k] - 0.15, 9)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, background: '#fff', border: `3px solid ${INK}`, borderRadius: 26, padding: '14px 26px 10px 14px', boxShadow: `6px 7px 0 ${c}`}}>
          <div style={{width: 72, height: 72, borderRadius: 20, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n={ic} size={44} color="#fff" /></div>
          <T size={38} w={700}>{l}</T>
        </div>
      </div>)}
    </AbsoluteFill>
  );
};

/* 13. from home, on your phone */
const HM = {x: 520, y: 1060, k: 34};
const Home = ({F}) => {
  const a = sc('home');
  const [hx, hy] = at(HM, -5.2, 2.6, 3.4);
  const [px, py] = at(HM, 3.2, -4.6, 4.4);
  const pkt = (i) => ((F - s(a)) / 26 + i / 3) % 1;
  return (
    <AbsoluteFill>
      <Stage {...HM}>
        <Ground x={-8} y={-8} w={16} d={16} top="#E7E1CF" />
        <Plant x={2.2} y={-6.6} run={1} F={F} />
        <Pile x={6.4} y={-2.4} r={1.1} h={1.3} seed={2} />
        <Shed x={-7} y={1} w={3.4} d={3} h={2.2} c="#FFFFFF" roof={TEAL} />
        <Person x={-3} y={4.6} c={'#5B6470'} head="#7A4C33" sc={2.1} />
      </Stage>
      <svg width={1080} height={1920} style={abs(0, 0)}>
        <path id="arc" d={`M ${px} ${py} Q ${(px + hx) / 2 + 40} ${Math.min(py, hy) - 380} ${hx} ${hy}`} fill="none" stroke={INK} strokeWidth={4} strokeDasharray="10 12" strokeDashoffset={-F} opacity={io(F, s(a), s(a) + 8)} />
        {[0, 1, 2].map((i) => { const t = pkt(i); const mx = (px + hx) / 2 + 40, my = Math.min(py, hy) - 380; const x = (1 - t) ** 2 * px + 2 * (1 - t) * t * mx + t * t * hx, y = (1 - t) ** 2 * py + 2 * (1 - t) * t * my + t * t * hy;
          return <rect key={i} x={x - 16} y={y - 16} width={32} height={32} rx={8} fill={[OR, GRN, TEAL][i]} stroke={INK} strokeWidth={3} opacity={io(F, s(a), s(a) + 8)} />; })}
      </svg>
      {vis(F, K.ghar - 0.15) && <div style={{...abs(60, 220), ...popS(F, K.ghar - 0.15, 9)}}><Tag size={40}><Sym n="home" size={44} color={TEAL} />घरबसल्या</Tag></div>}
      {vis(F, K.phone - 0.2) && <div style={{...abs(560, 260), ...up(F, K.phone - 0.2, 9, 60), transform: `rotate(4deg) translateY(${io(F, s(K.phone - 0.2), s(K.phone - 0.2) + 9, 60, 0)}px)`}}>
        <IPhone w={330}><Dash F={F} hlOn={false} /></IPhone>
      </div>}
    </AbsoluteFill>
  );
};

/* 14. operator mode: hide the money in one click */
const Hide = ({F}) => {
  const a = sc('hide');
  const hide = io(F, s(K.click) + 2, s(K.click) + 10, 0, 1);
  const on = hide > 0.5;
  // toggle position on screen: phone at (290, 200), w 500 -> px per pt ≈ 1.15; toggle near top-right of the screen
  const k = (500 - 2 * 500 * 0.034) / SW;
  const tgX = 290 + 500 * 0.034 + (SW - 70) * k, tgY = 200 + 500 * 0.034 + 76 * k;
  const toggle = (
    <div style={{display: 'flex', alignItems: 'center', gap: 6, padding: '5px 10px 3px', borderRadius: 999, background: on ? INK : '#fff', border: `1.5px solid ${INK}`}}>
      <Sym n={on ? 'eyeOff' : 'eye'} size={18} color={on ? '#fff' : INK} sw={2.4} /><Ux z={13} w={700} c={on ? '#fff' : INK}>{on ? 'लपवले' : 'रक्कम'}</Ux>
    </div>
  );
  return (
    <AbsoluteFill>
      <div style={{...abs(290, 200), ...up(F, a + 0.05, 9, 40)}}><IPhone w={500}><Dash F={F} hlOn={false} hide={hide} toggle={toggle} /></IPhone></div>
      <Tap F={F} t={K.click} x={tgX} y={tgY} />
      {vis(F, K.operator34 - 0.15) && <div style={{...abs(40, 300), ...popS(F, K.operator34 - 0.15, 9)}}><Plate size={32} color={INK}><Sym n="user" size={34} color="#fff" />ऑपरेटर मोड</Plate></div>}
      {vis(F, K.click - 0.1) && <div style={{...abs(40, 1180), ...popS(F, K.click - 0.1, 9)}}><Chip size={32}><Sym n="cursor" size={34} />1 क्लिक</Chip></div>}
      {vis(F, K.lapav) && <div style={{...abs(560, 1180), ...popS(F, K.lapav, 9)}}><Chip size={32} color="#fff" bg={INK}><Sym n="lock" size={34} color="#fff" />रक्कम लपवली</Chip></div>}
    </AbsoluteFill>
  );
};


/* 15. drop the notebook and pen, make the plant simple */
const Simple = ({F}) => {
  const a = sc('simple');
  return (
    <AbsoluteFill>
      <div style={{...abs(80, 330), ...up(F, a + 0.05, 9, 30)}}>
        <div style={{position: 'relative', width: 400, height: 470, transform: `rotate(-5deg) translateX(${io(F, s(K.soda), s(K.soda) + 14, 0, -40)}px)`, opacity: io(F, s(K.soda), s(K.soda) + 14, 1, 0.45)}}>
          <div style={{width: 400, height: 470, borderRadius: 18, border: `3px solid ${INK}`, boxShadow: `8px 9px 0 ${INK}`, overflow: 'hidden', position: 'relative', ...PAPER_BG}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 34, background: '#C2410C', borderRight: `3px solid ${INK}`}} />
            <div style={{padding: '14px 20px 0 70px'}}>
              <T size={32} w={800} style={{height: 63}}>वही</T>
              {['पाटील 3 ट्रिप', 'शिंदे ₹8,000', 'डिझेल ?', 'जाधव 2 ब्रास', '???'].map((l, i) => <div key={i} style={{height: 63, display: 'flex', alignItems: 'center', fontSize: 28, ...HAND, ...LAT, whiteSpace: 'nowrap'}}>{l}</div>)}
            </div>
          </div>
          <div style={{position: 'absolute', right: -40, top: 140, transform: 'rotate(35deg)'}}><Sym n="pen" size={150} color="#1D3A8A" sw={1.8} /></div>
        </div>
        <div style={{position: 'absolute', left: 90, top: 150}}><Stamp F={F} t={K.vahipen} rot={-12} size={60}>बंद!</Stamp></div>
      </div>
      {vis(F, K.soda + 0.1) && <svg width={1080} height={1920} style={abs(0, 0)}><path d="M 500 620 C 560 560, 600 560, 650 600" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - io(F, s(K.soda + 0.1), s(K.soda + 0.1) + 10)} /><path d="M 632 576 L 652 602 L 622 610" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" opacity={io(F, s(K.soda + 0.1) + 8, s(K.soda + 0.1) + 11)} /></svg>}
      {vis(F, K.soda + 0.2) && <div style={{...abs(640, 280), ...up(F, K.soda + 0.2, 9, 40), transform: `rotate(4deg) translateY(${io(F, s(K.soda + 0.2), s(K.soda + 0.2) + 9, 40, 0)}px)`}}>
        <IPhone w={340}><Dash F={F} hlOn={false} /></IPhone>
      </div>}
      {vis(F, K.sopa - 0.1) && <Center y={1080} style={popS(F, K.sopa - 0.1, 9)}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: GRN, border: `4px solid ${INK}`, borderRadius: 999, padding: '16px 40px 8px', boxShadow: `7px 8px 0 ${INK}`}}>
          <Sym n="check" size={56} color="#fff" sw={3.2} /><T size={52} w={800} color="#fff">प्लांट सोपा</T>
        </div>
      </Center>}
    </AbsoluteFill>
  );
};

/* 16. CTA: comment CRUSHER or DM */
const CT = {x: 540, y: 1270, k: 28};
const Cta = ({F}) => {
  const a = sc('cta');
  const btn = (on, color) => ({background: '#fff', border: `4px solid ${INK}`, borderRadius: 30, boxShadow: `9px 11px 0 ${on ? color : INK}`, padding: '26px 34px', display: 'flex', alignItems: 'center', gap: 24});
  const word = typed(F, K.crusherW - 0.2, 0.45, 'CRUSHER');
  return (
    <AbsoluteFill>
      <Stage {...CT} style={{opacity: 0.9}}>
        <Ground x={-9} y={-2} w={18} d={4} />
        <Road x={-9} y={-1.3} w={18} d={2.6} />
        <Dumper x={drive(F, a, 4, -12, 8, Easing.linear)} y={-0.85} load={1} />
      </Stage>
      <Center y={210} style={up(F, a + 0.05, 10, 30)}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}><DeskIcon size={110} /><Wordmark size={84} /></div>
        {vis(F, K.demo - 0.15) && <div style={{marginTop: 30, ...popS(F, K.demo - 0.15, 9)}}><Chip size={38} color="#fff" bg={OR}>डेमो बघायचा असेल तर</Chip></div>}
      </Center>
      {vis(F, K.crusherW - 0.4) && <div style={{...abs(110, 560), width: 860, ...popS(F, K.crusherW - 0.4, 10)}}>
        <div style={btn(vis(F, K.comment), YEL)}>
          <div style={{width: 96, height: 96, borderRadius: 26, background: YEL, border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <svg viewBox="0 0 24 24" width={60} height={60} fill="none" stroke={INK} strokeWidth={2.2} strokeLinejoin="round"><path d="M4 5.5h16v10H10l-4.5 4v-4H4z" /></svg>
          </div>
          <div style={{flex: 1}}>
            <T size={30} w={600} color={MUTE}>खाली कमेंट करा</T>
            <div style={{display: 'flex', alignItems: 'center', gap: 6, marginTop: 6}}><div style={{...BRAND, fontSize: 70, fontWeight: 800, color: INK, letterSpacing: '0.02em'}}>“{word}{word.length < 7 && Math.floor(F / 8) % 2 ? '|' : ''}{word.length === 7 ? '”' : ''}</div></div>
          </div>
          {vis(F, K.comment) && <div style={popS(F, K.comment, 8)}><Sym n="send" size={56} color={GRN} sw={2.6} /></div>}
        </div>
      </div>}
      {vis(F, K.dm - 0.35) && <div style={{...abs(110, 850), width: 860, ...popS(F, K.dm - 0.35, 10)}}>
        <div style={btn(vis(F, K.dm), '#DD2A7B')}>
          <InstagramLogo size={96} />
          <div><T size={52} w={800}>आत्ताच DM करा</T><div style={{...BRAND, fontSize: 34, fontWeight: 600, color: MUTE, marginTop: 6}}>@outgridlabs</div></div>
        </div>
      </div>}
    </AbsoluteFill>
  );
};

const Outro = ({F}) => (
  <AbsoluteFill>
    <Center y={360}><div style={{transform: `scale(${pop(F, OUTRO_AT + 0.05, 11)})`}}><DeskIcon size={220} /></div></Center>
    <Center y={640} style={up(F, OUTRO_AT + 0.25, 12, 30)}><Wordmark size={120} /></Center>
    <Center y={800} style={up(F, OUTRO_AT + 0.45, 12, 30)}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}><Mark size={44} color={INK} /><div style={{...BRAND, fontSize: 40, fontWeight: 600, color: MUTE}}>by Outgrid Labs</div></div>
    </Center>
    <Center y={950} style={up(F, OUTRO_AT + 0.65, 12, 30)}><Chip size={40} color={INK} bg={YEL}>कमेंट करा “CRUSHER”</Chip></Center>
    <Center y={1070} style={up(F, OUTRO_AT + 0.8, 12, 30)}><Chip size={34}><Logo src="whatsapp.svg" size={40} />{PHONE}</Chip></Center>
  </AbsoluteFill>
);

/* ---------- main ---------- */
const COMPS = {hook: Hook, day: Day, wrong: Wrong, net: Net, english: English, diesel: Diesel, intro: Intro, marathi: Marathi, entry: Entry, offline: Offline,
  receipt: Receipt, ledger: Ledger, home: Home, hide: Hide, simple: Simple, cta: Cta, outro: Outro};
const LABELS = {hook: '// still on paper?', day: '// every day', wrong: '// evening hisheb', net: '// no network', english: '// english software', diesel: '// small expenses',
  intro: '// crusherdesk', marathi: '// in marathi', entry: '// 10-second entry', offline: '// works offline', receipt: '// whatsapp + print',
  ledger: '// full hisheb', home: '// from home', hide: '// operator mode', simple: '// no more vahi', cta: '// book a demo'};
const Video = () => <IsoVideo scenes={SCENES} comps={COMPS} labels={LABELS} chunks={CAPS} total={TOTAL} outroAt={OUTRO_AT} hi={ORT} />;
const Root = () => <Composition id="Reel" component={Video} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
registerRoot(Root);
