/*
 * "CrusherDesk — रात्रीचा हिशोब" — Outgrid Labs product reel, ISO style (shared/iso.jsx), 1080x1920.
 * Product screens are real screenshots of the CrusherDesk web app on a phone (public/shots, captured by rec/shots.mjs);
 * highlight boxes come from rec/boxes.mjs. Crusher props from ../crusherdesk/props.jsx.
 * Supervisor/party names, call times and the register photo are illustrative; app numbers are the app's demo data.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Easing, Img, staticFile} from 'remotion';
import {FPS, s, io, pop, abs, Mark, BRAND} from '../../shared/kit.jsx';
import {INK, MUTE, FAINT, GRN, RED, BLUE, LAT, up, popS, vis, Box, Stage, at, Person, Card, Tag, Plate, Dot, Logo, Ico, IsoVideo} from '../../shared/iso.jsx';
import {OR, OR2, YEL, TEAL, STONE10, STONE20, SANDC, Ground, Road, Pile, Dumper, Plant, Flood, Cabin, Gate} from '../crusherdesk/props.jsx';
import {Floor, Desk, Book} from '../business-process-audit/props.jsx';
import {IPhone, StatusBar, SW, SH} from '../../shared/devices.jsx';
import {CAPS} from './captions.js';
import {K, SCENES, OUTRO_AT, TOTAL_S} from './cues.mjs';

const PHONE = '80109 50380';
const TOTAL = s(TOTAL_S);
const ORT = '#E8590C';
const WA_D = '#008069';
const NAVY = '#1E2547';
const sc = (k) => SCENES.find((x) => x[0] === k)[1];
const Center = ({y, children, style = {}}) => <div style={{...abs(0, y), width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>{children}</div>;
const T = ({size = 34, w: wt = 600, color = INK, style = {}, children}) => <div style={{fontSize: size, fontWeight: wt, color, lineHeight: 1.15, whiteSpace: 'nowrap', ...LAT, ...style}}>{children}</div>;
const ease = Easing.inOut(Easing.cubic);
const drive = (F, t0, dur, x0, x1, e = ease) => io(F, s(t0), s(t0 + dur), x0, x1, e);
const typed = (F, t0, dur, str) => { const g = [...new Intl.Segmenter('mr', {granularity: 'grapheme'}).segment(str)].map((x) => x.segment); return g.slice(0, Math.round(io(F, s(t0), s(t0 + dur), 0, g.length, Easing.linear))).join(''); };
const shake = (F, t, d = 0.5, amp = 7) => (F >= s(t) && F < s(t + d) ? Math.sin(F * 1.7) * amp * io(F, s(t), s(t + d), 1, 0) : 0);
const drop = (F, t, d = 10, hgt = 3) => `translate(0 ${-hgt * (1 - io(F, s(t), s(t) + d, 0, 1, Easing.out(Easing.back(1.6))))})`;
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
  phone: <path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16 16 0 0 1 4.5 5.5a2 2 0 0 1 2-2z" />,
  out: <path d="M14 4h6v6M20 4l-8 8" />,
  clock: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7.5V12l3 2" /></>,
  book: <><path d="M5 4.5h11a2 2 0 0 1 2 2V20H7a2 2 0 0 1-2-2z" /><path d="M5 18a2 2 0 0 1 2-2h11M9 8.5h5" /></>,
  cloud: <path d="M7 18.5h10.5a4 4 0 0 0 .4-8 6 6 0 0 0-11.6 1.5A3.3 3.3 0 0 0 7 18.5z" />,
  bolt: <path d="M13 2.5L5 13.5h6l-1 8 8-11h-6z" />,
  rupee: <path d="M7 5h10M7 9h10M7 5h3a4 4 0 0 1 0 8H7l7 7" />,
  layers: <><path d="M12 3.5l8.5 4.5L12 12.5 3.5 8z" /><path d="M3.5 12l8.5 4.5 8.5-4.5M3.5 16l8.5 4.5 8.5-4.5" /></>,
  doc: <><path d="M6 3.5h8l4 4V20.5H6z" /><path d="M14 3.5v4h4M9 12h6M9 15.5h6" /></>,
  search: <><circle cx="10.5" cy="10.5" r="6" /><path d="M15 15l5 5" /></>,
  pin: <><path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21z" /><circle cx="12" cy="9.5" r="2.5" /></>,
  send: <path d="M4 12l16-8-6 16-2.5-6.5z" />,
  bolt2: <path d="M13 2.5L5 13.5h6l-1 8 8-11h-6z" />,
  head: <><circle cx="12" cy="11" r="7" /><path d="M8.5 9.5l2 1.5-2 1.5M15.5 9.5l-2 1.5 2 1.5M9.5 15.5c1.5-1 3.5-1 5 0" /></>,
};
const Sym = ({n, size = 34, color = INK, sw = 2.4, fill = 'none'}) => (
  <svg viewBox="0 0 24 24" width={size} height={size} fill={fill} stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block', flexShrink: 0}}>{I[n]}</svg>
);
const Chip = ({children, color = INK, bg = '#fff', size = 30, style = {}}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: 10, background: bg, color, border: `3px solid ${color === '#fff' ? INK : color}`, borderRadius: 999, padding: `${size * 0.3}px ${size * 0.6}px ${size * 0.14}px`, fontSize: size, fontWeight: 700, whiteSpace: 'nowrap', ...LAT, ...style}}>{children}</div>
);
const Q = ({F, t, size = 110, ch = '?', color = RED, style = {}}) => !vis(F, t) ? null : (
  <div style={{width: size, height: size, borderRadius: size / 2, background: color, color: '#fff', fontSize: size * 0.66, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', paddingTop: size * 0.1, boxSizing: 'border-box',
    border: `4px solid ${INK}`, boxShadow: `5px 6px 0 ${INK}`, ...popS(F, t, 9), ...style}}>{ch}</div>
);
const XMark = ({F, t, size = 120}) => !vis(F, t) ? null : (
  <div style={{width: size, height: size, borderRadius: size / 2, background: RED, border: `4px solid ${INK}`, boxShadow: `5px 6px 0 ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', ...popS(F, t, 8)}}><Sym n="x" size={size * 0.62} color="#fff" sw={3.4} /></div>
);
// CrusherDesk mark: orange tile with a white dumper glyph
const DeskIcon = ({size = 120}) => (
  <div style={{width: size, height: size, borderRadius: size * 0.26, background: OR, border: `${Math.max(3, size * 0.03)}px solid ${INK}`, boxShadow: `${size * 0.05}px ${size * 0.06}px 0 ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
    <svg viewBox="0 0 24 24" width={size * 0.66} height={size * 0.66} fill="none" stroke="#fff" strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round">
      <path d="M2.5 13.5l1.5-6h9l-1 6z" fill="rgba(255,255,255,0.25)" /><path d="M13 9.5h4l3.5 3.5v3h-8" /><path d="M2.5 13.5v2.5h10" /><circle cx="6.5" cy="17" r="1.9" fill={OR} /><circle cx="16.5" cy="17" r="1.9" fill={OR} />
      <path d="M5.5 7.5l1-2.5h4l1 2.5" />
    </svg>
  </div>
);
const Wordmark = ({size = 96}) => <div style={{...BRAND, fontSize: size, fontWeight: 800, letterSpacing: '-0.03em', color: INK}}>Crusher<span style={{color: OR}}>Desk</span></div>;
const Stars = ({F, pts, color = '#fff'}) => pts.map(([x, y], i) => {
  const tw = 0.5 + 0.5 * Math.sin(F / 9 + i * 1.7);
  return <path key={i} d={`M${x} ${y - 10}L${x + 2.5} ${y - 2.5}L${x + 10} ${y}L${x + 2.5} ${y + 2.5}L${x} ${y + 10}L${x - 2.5} ${y + 2.5}L${x - 10} ${y}L${x - 2.5} ${y - 2.5}Z`} fill={color} opacity={0.3 + 0.6 * tw} />;
});
const Moon = ({size = 110}) => <svg viewBox="0 0 24 24" width={size} height={size}><path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z" fill={YEL} stroke={INK} strokeWidth="1.1" /></svg>;

/* ---------- real app screens ---------- */
// One phone screen = full-page screenshot scrolled by y (CSS px), with the app's sticky header and bottom bar from the viewport shot, iOS status bar on top.
const BOX = {
  dash: {trips: [16, 262, 179, 129], brass: [207, 262, 179, 129], sales: [16, 403, 179, 129], udhari: [207, 403, 179, 129], cash: [16, 630, 370, 48], money: [16, 551, 370, 383]},
  stock: {mat: [16, 511, 370, 380], sold: [16, 365, 179, 126]},
  cust: {collect: [16, 145, 180, 125], first: [16, 627, 370, 70]},
  roy: {bal: [16, 227, 370, 168], nopass: [16, 545, 370, 126]},
  trip: {veh: [16, 80, 370, 118], cust: [16, 216, 370, 120], mat: [16, 553, 370, 200], qty: [16, 838, 370, 100]},
};
const SB = 47;
const Screen = ({F, name, y = 0, hl = [], top = 64, bot = 80, time = '9:41', children}) => (
  <div style={{position: 'absolute', inset: 0, background: '#FAFAF9'}}>
    <Img src={staticFile(`shots/${name}.png`)} style={{...abs(0, SB + top - top - y), width: SW}} />
    {hl.map(([b, t0, t1 = 99, c = OR], i) => {
      if (!vis(F, t0) || vis(F, t1)) return null;
      const p = io(F, s(t0), s(t0) + 8, 0, 1, Easing.out(Easing.cubic)), pulse = 0.5 + 0.5 * Math.sin((F - s(t0)) / 5);
      return <div key={i} style={{...abs(b[0] - 5, SB + b[1] - y - 5), width: b[2] + 10, height: b[3] + 10, borderRadius: 18, border: `3.5px solid ${c}`, opacity: p,
        boxShadow: `0 0 0 ${4 + 4 * pulse}px ${c}33`, transform: `scale(${1.08 - 0.08 * p})`}} />;
    })}
    {top > 0 && <div style={{...abs(0, SB), width: SW, height: top, overflow: 'hidden', boxShadow: '0 1px 0 rgba(0,0,0,0.06)'}}><Img src={staticFile(`shots/${name}_v.png`)} style={{...abs(0, 0), width: SW}} /></div>}
    {bot > 0 && <div style={{...abs(0, SH - bot), width: SW, height: bot, overflow: 'hidden'}}><Img src={staticFile(`shots/${name}_v.png`)} style={{...abs(0, -(SH - bot)), width: SW}} /></div>}
    <div style={{...abs(0, 0), width: SW, height: SB, background: '#fff'}}><StatusBar time={time} /></div>
    {children}
  </div>
);
// a highlighted region popped out of the phone as a big card (zoom callout)
const Callout = ({F, t, x, y, w, children, color = OR, rot = 0}) => !vis(F, t) ? null : (
  <div style={{...abs(x, y), width: w, transform: `rotate(${rot}deg)`, ...popS(F, t, 10), transformOrigin: '0% 50%'}}>
    <div style={{background: '#fff', border: `4px solid ${INK}`, borderRadius: 28, boxShadow: `8px 10px 0 ${color}`, padding: '20px 26px 14px'}}>{children}</div>
  </div>
);

/* ================= scenes ================= */

/* 1. every crusher owner, every night */
const HK = {x: 540, y: 1010, k: 46};
const Hook = ({F}) => (
  <AbsoluteFill>
    <svg width={1080} height={700} style={abs(0, 0)}><Stars F={F} pts={[[120, 330], [260, 240], [900, 280], [990, 420], [720, 210], [430, 350], [830, 500], [180, 520]]} color={INK} /></svg>
    <div style={{...abs(800, 190), transform: `translateY(${Math.sin(F / 20) * 6}px)`}}><Moon size={130} /></div>
    <Stage {...HK}>
      <Ground x={-7} y={-6} w={14} d={12} night />
      <Road x={-7} y={2.6} w={14} d={2.6} />
      <Plant x={-3.6} y={-4.2} run={0} F={F} night />
      <Pile x={4.6} y={-3.6} r={1.5} h={2.0} seed={2} />
      <Pile x={4.8} y={-0.4} r={1.2} h={1.5} c={STONE20} seed={5} />
      <Flood x={-6.3} y={1.6} h={5.2} />
      <Flood x={5.8} y={1.6} h={5.2} />
      <Dumper x={-1.4} y={3.05} load={0} lights />
      <Cabin x={2.2} y={0.4} w={1.6} d={1.4} h={1.7} />
      <Person x={1.6} y={1.6} c={'#5B6470'} head="#7A4C33" sc={1.6} />
    </Stage>
    {(() => { const [px, py] = at(HK, 1.6, 1.6, 3.2); return (
      <>
        {vis(F, K.owner - 0.15) && <div style={{...abs(px + 50, py + 30), ...popS(F, K.owner - 0.15, 9), transformOrigin: '0% 50%'}}><Plate size={30} color={INK}>क्रशर मालक</Plate></div>}
        {vis(F, K.ratri - 0.1) && <div style={{...abs(px - 37, py - 90), ...popS(F, K.ratri - 0.1, 9)}}><Dot n="?" size={74} color={RED} style={{border: `3px solid ${INK}`, fontSize: 44}} /></div>}
      </>
    ); })()}
    <div style={{...abs(70, 200)}}><Tag size={40}><Sym n="clock" size={44} color={ORT} />रोज रात्री</Tag></div>
    {vis(F, K.kahani - 0.1) && <div style={{...abs(70, 300), ...popS(F, K.kahani - 0.1, 9)}}><Chip size={34} color="#fff" bg={NAVY} style={{borderColor: INK}}>हीच कहाणी</Chip></div>}
  </AbsoluteFill>
);

/* 2. 9 PM: third call to the supervisor */
const CALLS = [['8:12 PM', 0], ['8:41 PM', 1], ['9:00 PM', 2]];
const PHX = 300, PHW = 480;
const CallSc = ({F}) => {
  const a = sc('call');
  const ring = (F % 24) / 24;
  const quote = '"अरे, आजचा हिशोब अजून का नाही पाठवला?"';
  return (
    <AbsoluteFill>
      <div style={{...abs(70, 200), ...up(F, a + 0.05, 8, 20)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: NAVY, border: `4px solid ${INK}`, borderRadius: 26, padding: '16px 30px 8px', boxShadow: `7px 8px 0 ${INK}`}}>
          <Moon size={54} /><div style={{fontSize: 88, fontWeight: 800, color: '#fff', lineHeight: 1, ...LAT}}>9:00</div><T size={36} w={700} color="rgba(255,255,255,0.7)">PM</T>
        </div>
      </div>
      {vis(F, K.third - 0.15) && <div style={{...abs(720, 210), ...popS(F, K.third - 0.15, 9)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 10, background: RED, border: `4px solid ${INK}`, borderRadius: 24, padding: '14px 24px 6px', boxShadow: `6px 7px 0 ${INK}`}}><Sym n="phone" size={44} color="#fff" /><div style={{fontSize: 64, fontWeight: 800, color: '#fff', lineHeight: 1}}>3रा</div></div>
      </div>}
      {/* call log card */}
      <div style={{...abs(70, 400), ...up(F, a + 0.2, 8, 30)}}>
        <Card x={0} y={0} w={440} h={330} r={26} style={{position: 'relative', padding: '18px 24px'}}>
          <T size={28} w={700} color={MUTE}>कॉल लॉग · आज</T>
          {CALLS.map(([tm, i]) => {
            const on = vis(F, i < 2 ? a + 0.3 + i * 0.2 : K.third - 0.1);
            return <div key={tm} style={{display: 'flex', alignItems: 'center', gap: 14, height: 84, borderBottom: i < 2 ? `2px solid ${FAINT}` : 'none', opacity: on ? 1 : 0}}>
              <div style={{width: 54, height: 54, borderRadius: 27, background: i === 2 ? TEAL : '#EEF0F2', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="user" size={32} color={i === 2 ? '#fff' : MUTE} /></div>
              <div><T size={28} w={700}>सुपरवायझर</T><div style={{display: 'flex', alignItems: 'center', gap: 6}}><Sym n="out" size={20} color={i === 2 ? GRN : RED} /><T size={22} w={500} color={MUTE}>{i === 2 ? 'कॉल चालू…' : 'उचलला नाही'}</T></div></div>
              <T size={24} w={600} color={MUTE} style={{marginLeft: 'auto'}}>{tm}</T>
            </div>;
          })}
        </Card>
      </div>
      {/* calling screen */}
      <div style={{...abs(560, 420), transform: `rotate(3deg) translateY(${io(F, s(a), s(a) + 12, 700, 0, Easing.out(Easing.cubic))}px)`}}>
        <IPhone w={420} dark>
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, #2B3346, #11141B)'}}>
            <StatusBar c="#fff" time="9:00" />
            <div style={{...abs(0, 150), width: SW, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <div style={{position: 'relative', width: 120, height: 120}}>
                <div style={{...abs(60 - 60 * (1 + ring * 0.6), 60 - 60 * (1 + ring * 0.6)), width: 120 * (1 + ring * 0.6), height: 120 * (1 + ring * 0.6), borderRadius: '50%', border: `2px solid ${TEAL}`, opacity: 1 - ring}} />
                <div style={{width: 120, height: 120, borderRadius: 60, background: TEAL, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="user" size={70} color="#fff" /></div>
              </div>
              <T size={34} w={700} color="#fff" style={{marginTop: 26}}>सुपरवायझर</T>
              <T size={20} w={500} color="rgba(255,255,255,0.6)" style={{marginTop: 8}}>कॉल करत आहे…</T>
            </div>
            <div style={{...abs(SW / 2 - 38, 690), width: 76, height: 76, borderRadius: 38, background: RED, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: 'rotate(135deg)'}}><Sym n="phone" size={40} color="#fff" /></div>
          </div>
        </IPhone>
      </div>
      {/* the question */}
      {vis(F, K.quote - 0.15) && <div style={{...abs(70, 800), ...popS(F, K.quote - 0.15, 10), transformOrigin: '80% 0%'}}>
        <div style={{background: '#fff', border: `4px solid ${INK}`, borderRadius: 30, padding: '22px 30px 14px', boxShadow: `8px 10px 0 ${ORT}`, width: 520}}>
          <T size={42} w={700} style={{whiteSpace: 'normal', lineHeight: 1.3}}>{typed(F, K.quote - 0.1, K.quote2 + 0.9 - K.quote, quote)}</T>
        </div>
      </div>}
    </AbsoluteFill>
  );
};

/* 3. half an hour later: a blurry photo of the register on WhatsApp */
const REG = [['MH 12 KT 4521', '20mm', '6'], ['MH 14 GH 2093', 'C.Sand', '5'], ['MH 12 RQ 7710', '10mm', '6 ?'], ['MH 42 B 3307', '20mm', '7'], ['MH 12 PB 6618', '—', '4'], ['पाटील', 'रोख', '?']];
const RegisterPage = ({w = 330, blur = 0, rot = -4}) => (
  <div style={{width: w, height: w * 1.15, background: '#FFFDF2', position: 'relative', overflow: 'hidden', transform: `rotate(${rot}deg)`, filter: `blur(${blur}px) contrast(0.92)`, boxShadow: '0 6px 14px rgba(0,0,0,0.25)'}}>
    <div style={{position: 'absolute', left: w * 0.1, top: 0, bottom: 0, width: 2, background: 'rgba(229,72,77,0.5)'}} />
    {REG.map(([v, m, b], i) => <div key={i} style={{...abs(w * 0.13, 18 + i * w * 0.17), width: w * 0.82, display: 'flex', justifyContent: 'space-between', fontFamily: 'Anek', fontSize: w * 0.068, fontWeight: 500, color: '#1D3A8A', borderBottom: '1.5px solid rgba(59,130,246,0.3)', transform: `rotate(${i % 2 ? 1.2 : -1}deg)`}}><span>{v}</span><span>{m}</span><span>{b}</span></div>)}
  </div>
);
const Photo = ({F}) => {
  const a = sc('photo');
  const blur = vis(F, K.blur) ? io(F, s(K.blur), s(K.blur) + 10, 0.6, 3.2) : 0.6;
  return (
    <AbsoluteFill>
      <div style={{...abs(70, 200), ...up(F, a + 0.05, 8, 20)}}><Tag size={36}><Sym n="clock" size={40} color={ORT} />अर्ध्या तासाने · 9:32 PM</Tag></div>
      <div style={{...abs(290, 300), transform: `translateY(${io(F, s(a), s(a) + 12, 600, 0, Easing.out(Easing.cubic))}px)`}}>
        <IPhone w={500}>
          <div style={{position: 'absolute', inset: 0, background: '#EFE7DD'}}>
            <div style={{...abs(0, 0), width: SW, height: 112, background: WA_D}}><StatusBar c="#fff" time="9:32" /></div>
            <div style={{...abs(14, 56), display: 'flex', alignItems: 'center', gap: 10}}>
              <div style={{width: 40, height: 40, borderRadius: 20, background: TEAL, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="user" size={26} color="#fff" /></div>
              <div><T size={18} w={700} color="#fff">सुपरवायझर</T><T size={12} w={500} color="rgba(255,255,255,0.75)">online</T></div>
              <div style={{marginLeft: 150, width: 34, height: 34, borderRadius: 17, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Logo src="whatsapp.svg" size={26} /></div>
            </div>
            {/* my messages */}
            {[['हिशोब पाठव', 0], ['?', 1]].map(([m, i]) => <div key={i} style={{...abs(SW - 16 - (i ? 70 : 150), 130 + i * 52), background: '#D9FDD3', borderRadius: 12, padding: '8px 12px 4px', ...up(F, a + 0.15 + i * 0.12, 6, 10)}}><T size={16} w={500}>{m}</T><T size={10} w={500} color={MUTE} style={{textAlign: 'right'}}>{i ? '9:05 PM' : '8:12 PM'}</T></div>)}
            {/* the photo */}
            {vis(F, K.wa - 0.1) && <div style={{...abs(16, 250), background: '#fff', borderRadius: 14, padding: 6, ...popS(F, K.wa - 0.1, 10), transformOrigin: '0% 0%'}}>
              <div style={{width: 260, height: 300, overflow: 'hidden', borderRadius: 10, background: '#8C7B62', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                <div style={{transform: 'scale(0.95)'}}><RegisterPage w={240} blur={blur} rot={-7} /></div>
              </div>
              <T size={10} w={500} color={MUTE} style={{textAlign: 'right', marginTop: 4}}>9:32 PM</T>
            </div>}
          </div>
        </IPhone>
      </div>
      {vis(F, K.read - 0.15) && <div style={{...abs(600, 640), ...popS(F, K.read - 0.15, 9)}}>
        <div style={{width: 210, height: 210, borderRadius: 105, border: `8px solid ${INK}`, background: 'rgba(255,255,255,0.35)', backdropFilter: 'blur(2px)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `6px 8px 0 ${INK}`}}>
          <div style={{fontSize: 130, fontWeight: 800, color: RED, lineHeight: 1, paddingTop: 20}}>?</div>
        </div>
        <div style={{...abs(170, 175), width: 110, height: 30, borderRadius: 15, background: INK, transform: 'rotate(45deg)', transformOrigin: '0 50%'}} />
      </div>}
      {vis(F, K.read) && <div style={{...abs(540, 960), ...popS(F, K.read, 9)}}><Chip size={34} color={RED}><Sym n="x" size={34} color={RED} sw={3} />वाचताच येत नाही</Chip></div>}
    </AbsoluteFill>
  );
};

/* 4. how many trips? how much brass of each material? */
const TQ = {x: 540, y: 960, k: 48};
const PILES = [['20 MM', 'm20', -4.2, STONE10], ['10 MM', 'm10', -0.6, STONE20], ['क्रश सँड', 'sand', 3.0, SANDC]];
const Trips = ({F}) => {
  const a = sc('trips');
  const hx = drive(F, a, 1.6, -11, -3.2, Easing.out(Easing.cubic)), dx = drive(F, a + 0.3, 1.6, -12, 1.2, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill>
      <Center y={200} style={up(F, a + 0.05, 8, 20)}><Tag size={36}><Sym n="clock" size={40} color={ORT} />आज एकूण किती?</Tag></Center>
      <Stage {...TQ}>
        <Ground x={-7} y={-5} w={14} d={9} />
        <Road x={-7} y={1.3} w={14} d={2.6} />
        {PILES.map(([l, k, x, c], i) => vis(F, K[k] - 0.2) && <g key={k} transform={drop(F, K[k] - 0.2, 8, 1.2)}><Pile x={x} y={-2.8} r={1.3} h={1.7} c={c} seed={i + 3} /></g>)}
        <Dumper x={hx} y={1.7} load={1} op={io(hx, -11, -9.5)} />
        <Dumper x={dx} y={1.7} load={1} body={TEAL} op={io(dx, -12, -10.5)} />
      </Stage>
      {[['हायवा', 'hyva', -3.2 + 1.3], ['डंपर', 'dumper', 1.2 + 1.3]].map(([l, k, x]) => {
        const [px, py] = at(TQ, x, 2.4, 2.6);
        return vis(F, K[k] - 0.1) && <div key={k} style={{...abs(px - 90, py - 40), width: 180, display: 'flex', justifyContent: 'center', ...popS(F, K[k] - 0.1, 9)}}><Plate size={28} color={INK}>{l}</Plate></div>;
      })}
      {vis(F, K.tripsQ - 0.1) && <div style={{...abs(700, 1120), ...popS(F, K.tripsQ - 0.1, 9)}}><Chip size={34} color={RED}><Sym n="truck" size={36} color={RED} />? ट्रिप्स</Chip></div>}
      {PILES.map(([l, k, x]) => {
        const [px, py] = at(TQ, x + 0.65, -2.8 + 0.65, 2.6);
        return vis(F, K[k] - 0.1) && <div key={k} style={{...abs(px - 110, py - 150), width: 220, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10, ...popS(F, K[k] - 0.1, 9)}}>
          {vis(F, K.brasQ - 0.1) && <div style={popS(F, K.brasQ - 0.1 + PILES.findIndex((p) => p[1] === k) * 0.08, 8)}><Chip size={30} color={RED}>? ब्रास</Chip></div>}
          <Plate size={28} color={INK}>{l}</Plate>
        </div>;
      })}
    </AbsoluteFill>
  );
};

/* 5. who paid cash, who still owes — nothing tallies */
const PARTIES = [['पाटील कन्स्ट्रक्शन', 'रोख', GRN, 'rokh'], ['जाधव बिल्डर्स', 'उधारी', RED, 'udhari'], ['शिंदे इन्फ्रा', '?', MUTE, 'udhari']];
const Money = ({F}) => {
  const a = sc('money');
  return (
    <AbsoluteFill>
      <Center y={200} style={up(F, a + 0.05, 8, 20)}><Tag size={36}><Sym n="rupee" size={40} color={ORT} />कोणी किती दिले?</Tag></Center>
      <div style={{...abs(110, 330), ...up(F, a + 0.15, 10, 30)}}>
        <Card x={0} y={0} w={860} h={560} r={30} style={{position: 'relative', padding: '22px 30px', transform: `rotate(${shake(F, K.talmel, 0.6, 1.5)}deg)`}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}><Sym n="book" size={38} color={ORT} /><T size={34} w={700}>पार्टी · आजचा हिशोब</T></div>
          {PARTIES.map(([p, st, c, k], i) => {
            const on = vis(F, i === 0 ? K.party - 0.1 : i === 1 ? K.udhari - 0.4 : K.udhari);
            const stOn = vis(F, K[k] - 0.1 + (i === 2 ? 0.3 : 0));
            return <div key={p} style={{display: 'flex', alignItems: 'center', gap: 20, height: 132, borderBottom: i < 2 ? `2px solid ${FAINT}` : 'none', opacity: on ? 1 : 0.18}}>
              <div style={{width: 74, height: 74, borderRadius: 37, background: '#F1F2F4', border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="user" size={42} color={MUTE} /></div>
              <T size={38} w={700}>{p}</T>
              <div style={{marginLeft: 'auto'}}>{stOn && <div style={popS(F, K[k] - 0.1 + (i === 2 ? 0.3 : 0), 8)}><Chip size={34} color={c}>{st === 'रोख' && <Sym n="rupee" size={34} color={c} />}{st} ₹ ?</Chip></div>}</div>
            </div>;
          })}
        </Card>
      </div>
      <Center y={960}><Stamp F={F} t={K.talmel} rot={-6} size={70}>ताळमेळ लागत नाही!</Stamp></Center>
    </AbsoluteFill>
  );
};

/* 6. half understood, call again */
const Half = ({F}) => {
  const a = sc('half');
  const ring = (F % 24) / 24;
  return (
    <AbsoluteFill>
      <div style={{...abs(150, 260), ...up(F, a + 0.05, 8, 30)}}>
        <div style={{position: 'relative', width: 560, height: 640}}>
          <div style={{...abs(0, 0), width: 560, height: 640, overflow: 'hidden', borderRadius: 18, border: `4px solid ${INK}`, boxShadow: `8px 10px 0 ${INK}`, background: '#FFFDF2'}}>
            <div style={{transform: 'scale(1.7)', transformOrigin: '0 0'}}><RegisterPage w={330} blur={0} rot={0} /></div>
            {/* right half fogged */}
            <div style={{...abs(280, 0), width: 280, height: 640, background: 'rgba(240,240,240,0.86)', backdropFilter: 'blur(6px)', opacity: io(F, s(K.half2 - 0.2), s(K.half2) + 6)}} />
            <div style={{...abs(280, 0), width: 4, height: 640, background: INK, opacity: io(F, s(K.half2 - 0.2), s(K.half2) + 6)}} />
          </div>
          {vis(F, K.half1 - 0.1) && <div style={{...abs(40, -50), ...popS(F, K.half1 - 0.1, 9)}}><Chip size={30} color={GRN}><Sym n="check" size={32} color={GRN} sw={3} />अर्धं कळलं</Chip></div>}
          {vis(F, K.half2) && <div style={{...abs(330, 260), ...popS(F, K.half2, 9)}}><Q F={F} t={K.half2} size={130} /></div>}
        </div>
      </div>
      {vis(F, K.again - 0.15) && <div style={{...abs(560, 960), ...popS(F, K.again - 0.15, 9)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, background: '#1E2229', border: `4px solid ${INK}`, borderRadius: 30, padding: '18px 28px', boxShadow: `7px 8px 0 ${INK}`}}>
          <div style={{position: 'relative', width: 80, height: 80}}>
            <div style={{...abs(40 - 40 * (1 + ring * 0.5), 40 - 40 * (1 + ring * 0.5)), width: 80 * (1 + ring * 0.5), height: 80 * (1 + ring * 0.5), borderRadius: '50%', border: `3px solid ${TEAL}`, opacity: 1 - ring}} />
            <div style={{width: 80, height: 80, borderRadius: 40, background: TEAL, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="phone" size={44} color="#fff" /></div>
          </div>
          <div><T size={34} w={700} color="#fff">पुन्हा फोन</T><T size={24} w={500} color="rgba(255,255,255,0.6)">सुपरवायझर · 9:40 PM</T></div>
        </div>
      </div>}
    </AbsoluteFill>
  );
};

/* 7. two plants: double the headache */
const PL = {x: 540, y: 820, k: 40};
const Plants = ({F}) => {
  const a = sc('plants');
  const pl = [[-8.6, 'प्लांट 1', K.two - 0.2], [1.6, 'प्लांट 2', K.two + 0.15]];
  return (
    <AbsoluteFill>
      <Stage {...PL}>
        {pl.map(([x, , t], i) => vis(F, t) && <g key={i} transform={drop(F, t, 8, 2)}>
          <Ground x={x} y={-4} w={7.6} d={7.6} />
          <Plant x={x + 1.2} y={-3.4} run={1} F={F} />
          <Pile x={x + 5.6} y={1.6} r={1} h={1.3} seed={i + 4} />
        </g>)}
      </Stage>
      {pl.map(([x, l, t], i) => {
        const [px, py] = at(PL, x + 3.8, 3.6, 0);
        return vis(F, t) && <React.Fragment key={l}>
          <div style={{...abs(px - 110, py + 20), width: 220, display: 'flex', justifyContent: 'center', ...popS(F, t, 9)}}><Plate size={30} color={INK}>{l}</Plate></div>
          {vis(F, K.headache - 0.1 + i * 0.15) && <div style={{...abs(at(PL, x + 2.4, -2.6, 6.4)[0] - 40, at(PL, x + 2.4, -2.6, 6.4)[1] - 60 + Math.sin(F / 6 + i) * 6), ...popS(F, K.headache - 0.1 + i * 0.15, 9)}}>
            <div style={{display: 'flex', gap: -10}}>
              <Dot n="?" size={70} color={RED} style={{border: `3px solid ${INK}`, fontSize: 40}} />
              <div style={{marginLeft: -14, marginTop: 26}}><div style={{width: 58, height: 58, borderRadius: 29, background: '#1E2229', border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="phone" size={30} color="#fff" /></div></div>
            </div>
          </div>}
        </React.Fragment>;
      })}
      {vis(F, K.double - 0.15) && <Center y={1220} style={popS(F, K.double - 0.15, 10)}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, background: '#fff', border: `4px solid ${INK}`, borderRadius: 30, padding: '16px 34px 8px', boxShadow: `8px 10px 0 ${RED}`, transform: `rotate(${shake(F, K.double, 0.5, 3)}deg)`}}>
          <Sym n="head" size={64} color={RED} sw={2.2} /><T size={46} w={800}>डोकेदुखी</T><div style={{fontSize: 80, fontWeight: 800, color: RED, lineHeight: 1}}>×2</div>
        </div>
      </Center>}
    </AbsoluteFill>
  );
};

/* 8. CrusherDesk: the mess stops for good */
const INX = {x: 540, y: 1150, k: 34};
const MESS = [['book', 'रजिस्टर', -300, 380, -12], ['phone', 'फोन', 300, 430, 10], ['doc', 'धूसर फोटो', -260, 700, 8], ['x', 'ताळमेळ?', 280, 740, -9]];
const Intro = ({F}) => {
  const a = sc('intro');
  const t = Math.min(K.desk - 0.15, a + 0.5);
  return (
    <AbsoluteFill>
      <Stage {...INX} style={{opacity: 0.9}}>
        <Ground x={-7} y={-4} w={14} d={8} />
        <Road x={-7} y={1.2} w={14} d={2.4} />
        <Plant x={-4.6} y={-3.6} run={1} F={F} />
        <Pile x={3.4} y={-2.2} r={1.4} h={1.8} seed={7} /><Pile x={5.4} y={-0.4} r={1.1} h={1.3} c={STONE20} seed={8} />
        <Dumper x={drive(F, a, 3.5, -10, 6, Easing.linear)} y={1.6} load={1} />
      </Stage>
      {MESS.map(([ic, l, dx, y, r], i) => {
        const gone = io(F, s(K.band - 0.15), s(K.band) + 8, 0, 1, Easing.in(Easing.cubic));
        return <div key={l} style={{...abs(540 + dx - 120 + dx * gone * 1.6, y - 260 * gone), width: 240, display: 'flex', justifyContent: 'center', opacity: io(F, s(a), s(a) + 6) * (1 - gone), transform: `rotate(${r + 40 * gone}deg)`}}>
          <Chip size={30} color={RED}><Sym n={ic} size={32} color={RED} />{l}</Chip>
        </div>;
      })}
      <Center y={300}><div style={{transform: `scale(${vis(F, t) ? pop(F, t, 12) : 0}) rotate(${io(F, s(t), s(t) + 10, -12, 0)}deg)`}}><DeskIcon size={220} /></div></Center>
      <Center y={560} style={up(F, t + 0.15, 10, 30)}><Wordmark size={112} /></Center>
      {vis(F, K.band - 0.1) && <Center y={720} style={popS(F, K.band - 0.1, 10)}><Chip size={38} color="#fff" bg={GRN} style={{borderColor: INK}}><Sym n="check" size={40} color="#fff" sw={3} />गोंधळ बंद</Chip></Center>}
    </AbsoluteFill>
  );
};

/* 9. gate entry in the real app: vehicle, material, brass, party */
const GT = {x: 760, y: 380, k: 24};
const GPW = 450;
const Gate1 = ({F}) => {
  const a = sc('gate');
  const scroll = io(F, s(K.mat - 0.35), s(K.mat) + 2, 0, 400, ease) * io(F, s(K.party2 - 0.35), s(K.party2) + 2, 1, 0);
  const x1 = drive(F, a, 1.4, -9, -1.8, Easing.out(Easing.cubic));
  const LAB = [['veh', 'डंपर नंबर', 'MH 14 MS 8962', 0], ['mat', 'मालाचा प्रकार', '20 mm', 1], ['bras', 'ब्रास', '4.5 ब्रास', 2], ['party2', 'पार्टीचं नाव', 'Patil Constructions', 3]];
  const save = K.party2 + 0.9;
  return (
    <AbsoluteFill>
      <Stage {...GT}>
        <Ground x={-6} y={-3.4} w={12} d={6.4} />
        <Road x={-6} y={-1.3} w={12} d={3} />
        <Cabin x={-0.6} y={-3.3} w={1.8} d={1.6} h={1.9} />
        <Dumper x={x1} y={-0.9} load={1} op={io(x1, -9, -7.5)} />
        <Gate x={0.8} y={-1.9} open={io(F, s(save), s(save) + 8, 0, 1, ease)} len={3.5} />
      </Stage>
      {vis(F, K.entry - 0.1) && <div style={{...abs(560, 560), ...popS(F, K.entry - 0.1, 9)}}><Plate size={30} color={INK}><Sym n="pin" size={30} color="#fff" />गेट एन्ट्री</Plate></div>}
      <div style={{...abs(70, 250), transform: `translateY(${io(F, s(a), s(a) + 12, 900, 0, Easing.out(Easing.cubic))}px) rotate(-2deg)`}}>
        <IPhone w={GPW}>
          <Screen F={F} name="trip" y={scroll} top={64} bot={84} time="2:41"
            hl={[[BOX.trip.veh, K.veh - 0.1, K.mat - 0.3], [BOX.trip.mat, K.mat - 0.05, K.bras - 0.1], [BOX.trip.qty, K.bras - 0.05, K.party2 - 0.3], [BOX.trip.cust, K.party2 + 0.15]]} />
        </IPhone>
      </div>
      {LAB.map(([k, l, v, i]) => vis(F, K[k] - 0.1) && <div key={k} style={{...abs(560, 690 + i * 150), ...up(F, K[k] - 0.1, 7, 20)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: '#fff', border: `3px solid ${INK}`, borderRadius: 22, padding: '12px 20px 8px', boxShadow: `5px 6px 0 ${vis(F, K[k] + 0.3) ? GRN : OR}`, width: 420, boxSizing: 'border-box'}}>
          <Dot n={vis(F, K[k] + 0.3) ? '✓' : i + 1} size={46} color={vis(F, K[k] + 0.3) ? GRN : OR} style={{fontSize: 24}} />
          <div><T size={24} w={600} color={MUTE}>{l}</T><T size={32} w={700}>{v}</T></div>
        </div>
      </div>)}
      {vis(F, save) && <div style={{...abs(600, 1290), ...popS(F, save, 9)}}><Chip size={28} color={GRN}><Sym n="check" size={30} color={GRN} sw={3} />सेव्ह · गेट उघडलं</Chip></div>}
    </AbsoluteFill>
  );
};

/* 10. over the internet, straight to the owner's phone */
const Sync = ({F}) => {
  const a = sc('sync');
  const fly = io(F, s(K.lagech - 0.3), s(K.lagech) + 12, 0, 1, Easing.inOut(Easing.quad));
  const bx = 250 + (700 - 250) * fly, by = 640 - Math.sin(fly * Math.PI) * 260 + (520 - 640) * fly;
  const newRow = vis(F, K.dashb - 0.4);
  return (
    <AbsoluteFill>
      {/* gate phone (small) */}
      <div style={{...abs(60, 470), transform: 'rotate(-4deg)', ...up(F, a + 0.05, 8, 30)}}>
        <IPhone w={300}><Screen F={F} name="trip" y={0} top={64} bot={84} time="2:41" /></IPhone>
        <div style={{...abs(40, -70)}}><Plate size={26} color={INK}>गेट</Plate></div>
      </div>
      {/* internet arc */}
      <svg width={1080} height={1920} style={abs(0, 0)}>
        <path d="M 300 620 C 420 300, 640 300, 760 560" fill="none" stroke={INK} strokeWidth={4} strokeDasharray="10 12" strokeDashoffset={-F * 2} opacity={io(F, s(a + 0.2), s(a) + 14)} />
      </svg>
      <div style={{...abs(470, 300), ...popS(F, Math.min(K.net - 0.1, a + 0.3), 9)}}>
        <div style={{width: 130, height: 130, borderRadius: 65, background: BLUE, border: `4px solid ${INK}`, boxShadow: `5px 6px 0 ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="cloud" size={80} color="#fff" sw={2.2} /></div>
      </div>
      {vis(F, K.net) && <div style={{...abs(420, 450), ...popS(F, K.net, 9)}}><Chip size={28}>इंटरनेटवर</Chip></div>}
      {fly > 0 && fly < 1 && <div style={{...abs(bx - 34, by - 34), width: 68, height: 68, borderRadius: 20, background: OR, border: `3px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `4px 5px 0 ${INK}`}}><Sym n="truck" size={40} color="#fff" /></div>}
      {vis(F, K.lagech - 0.1) && <div style={{...abs(90, 230), ...popS(F, K.lagech - 0.1, 9)}}><Chip size={36} color="#fff" bg={OR} style={{borderColor: INK}}><Sym n="bolt" size={38} color="#fff" fill="#fff" sw={1.5} />लगेच</Chip></div>}
      {/* owner's phone with the dashboard */}
      <div style={{...abs(560, 470), transform: `rotate(3deg) translateY(${io(F, s(K.mobile - 0.5), s(K.mobile) + 8, 900, 0, Easing.out(Easing.cubic))}px)`}}>
        <IPhone w={440}>
          <Screen F={F} name="dash" y={0} time="2:41" hl={[[BOX.dash.trips, K.dashb - 0.2]]}>
            {newRow && <div style={{...abs(16, 130), width: SW - 32, background: INK, borderRadius: 16, padding: '12px 14px', display: 'flex', alignItems: 'center', gap: 10, boxShadow: '0 10px 24px rgba(0,0,0,0.3)', ...up(F, K.dashb - 0.4, 6, -30)}}>
              <div style={{width: 34, height: 34, borderRadius: 10, background: OR, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="truck" size={22} color="#fff" sw={2} /></div>
              <div style={{fontFamily: 'MaiUI, Anek', color: '#fff'}}><div style={{fontSize: 14, fontWeight: 700}}>New trip · MH 14 MS 8962</div><div style={{fontSize: 12, opacity: 0.7}}>Patil Constructions · 20 mm · 4.5 brass</div></div>
            </div>}
          </Screen>
        </IPhone>
      </div>
      {vis(F, K.dashb) && <div style={{...abs(640, 380), ...popS(F, K.dashb, 9)}}><Plate size={26} color={INK}>मालकाचा मोबाईल</Plate></div>}
    </AbsoluteFill>
  );
};

/* 11. the dashboard: trips, brass by material, cash, udhari, royalty (real screens) */
const DPW = 500, DPX = 60, DPY = 230;
const Dash = ({F}) => {
  const a = sc('dash');
  // screen sequence inside the phone
  const scr = [['dash', a - 1, 0], ['stock', K.mal - 0.35, 330], ['dash', K.rokh2 - 0.35, 470], ['cust', K.udh2 - 0.35, 0], ['roy', K.roy - 0.35, 60]];
  const cur = scr.filter(([, t]) => vis(F, t)).length - 1;
  const [name, t0, y] = scr[Math.max(0, cur)];
  const prev = cur > 0 ? scr[cur - 1] : null;
  const p = io(F, s(t0), s(t0) + 8, 0, 1, Easing.out(Easing.cubic));
  const yy = name === 'dash' && cur === 2 ? io(F, s(t0), s(t0) + 10, 0, y, ease) : y;
  const HL = {dash: cur === 2 ? [[BOX.dash.cash, K.rokh2 - 0.05]] : [[BOX.dash.trips, K.trips2 - 0.1]], stock: [[BOX.stock.mat, K.bras2 - 0.15]], cust: [[BOX.cust.collect, K.udh2 - 0.05]], roy: [[BOX.roy.bal, K.roy - 0.05]]};
  const CO = [
    [K.trips2 - 0.05, 'आजच्या ट्रिप्स', '34', 'truck', OR],
    [K.bras2 - 0.05, 'मालाप्रमाणे ब्रास', '20mm · 10mm · सँड', 'layers', TEAL],
    [K.rokh2 - 0.05, 'आजची रोख आवक', '₹1,37,211', 'rupee', GRN],
    [K.udh2 - 0.05, 'एकूण उधारी', '₹26,20,101', 'user', RED],
    [K.roy - 0.05, 'रॉयल्टी शिल्लक', '72 ब्रास', 'doc', BLUE],
  ];
  return (
    <AbsoluteFill>
      <div style={{...abs(DPX, DPY), transform: 'rotate(-1.5deg)'}}>
        <IPhone w={DPW}>
          {prev && p < 1 && <div style={{position: 'absolute', inset: 0, transform: `translateX(${-SW * 0.3 * p}px)`, opacity: 1 - p}}><Screen F={F} name={prev[0]} y={prev[2]} time="9:00" /></div>}
          <div style={{position: 'absolute', inset: 0, transform: cur > 0 && name !== (prev && prev[0]) ? `translateX(${SW * (1 - p)}px)` : 'none', boxShadow: p < 1 ? '-10px 0 30px rgba(0,0,0,0.15)' : 'none'}}>
            <Screen F={F} name={name} y={yy} time="9:00" hl={HL[name]} />
          </div>
        </IPhone>
      </div>
      {CO.map(([t, l, v, ic, c], i) => vis(F, t) && <div key={l} style={{...abs(600, 260 + i * 210), ...up(F, t, 7, 30)}}>
        <div style={{width: 420, background: '#fff', border: `4px solid ${INK}`, borderRadius: 26, boxShadow: `7px 8px 0 ${c}`, padding: '16px 22px 10px', boxSizing: 'border-box', transform: `scale(${1 + 0.05 * io(F, s(t), s(t) + 4) * io(F, s(t) + 4, s(t) + 10, 1, 0)})`, transformOrigin: '0 50%'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}><div style={{width: 48, height: 48, borderRadius: 14, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n={ic} size={30} color="#fff" /></div><T size={28} w={600} color={MUTE}>{l}</T></div>
          <T size={v.length > 12 ? 40 : 54} w={800} style={{marginTop: 6}}>{v}</T>
        </div>
      </div>)}
    </AbsoluteFill>
  );
};

/* 12. all of it on one screen */
const ONE = [['ट्रिप्स', 'truck', OR, -1], ['ब्रास', 'layers', TEAL, 1], ['रोख', 'rupee', GRN, -1], ['उधारी', 'user', RED, 1], ['रॉयल्टी', 'doc', BLUE, -1]];
const One = ({F}) => {
  const a = sc('one');
  return (
    <AbsoluteFill>
      <div style={{...abs(300, 200), ...up(F, a + 0.05, 8, 40)}}>
        <IPhone w={480}><Screen F={F} name="dash" y={0} time="9:00" hl={[[BOX.dash.trips, K.ekach - 0.1], [BOX.dash.brass, K.ekach - 0.05], [BOX.dash.sales, K.ekach], [BOX.dash.udhari, K.ekach + 0.05], [[16, 171, 370, 71], K.ekach + 0.1]]} /></IPhone>
      </div>
      {ONE.map(([l, ic, c, side], i) => {
        const t = K.sagla + i * 0.12;
        const x = side < 0 ? 60 : 790, y = 360 + i * 190;
        return vis(F, t) && <div key={l} style={{...abs(x, y + Math.sin(F / 14 + i) * 5), ...popS(F, t, 9)}}><Chip size={32} color={c}><Sym n={ic} size={34} color={c} />{l}</Chip></div>;
      })}
      {vis(F, K.ekach - 0.1) && <Center y={1235} style={popS(F, K.ekach - 0.1, 10)}><Chip size={40} color="#fff" bg={INK}>एकाच स्क्रीनवर · क्लिअर</Chip></Center>}
    </AbsoluteFill>
  );
};

/* 13. no more register photos, no more calls at night */
const NoMore = ({F}) => {
  const a = sc('nomore');
  const ring = (F % 24) / 24;
  return (
    <AbsoluteFill>
      <div style={{...abs(100, 260), ...up(F, a + 0.05, 8, 30)}}>
        <Card x={0} y={0} w={420} h={480} r={30} style={{position: 'relative', overflow: 'hidden', padding: 30}}>
          <div style={{display: 'flex', justifyContent: 'center', opacity: vis(F, K.photo2) ? 0.45 : 1}}><RegisterPage w={300} blur={2.4} rot={-5} /></div>
        </Card>
        <Center y={500} style={{width: 420}}><T size={34} w={700}>रजिस्टरचे फोटो</T></Center>
        <div style={{...abs(300, -40)}}><XMark F={F} t={K.photo2 - 0.05} size={120} /></div>
      </div>
      <div style={{...abs(560, 420), ...up(F, Math.min(K.ratri2 - 0.3, a + 0.4), 8, 30)}}>
        <Card x={0} y={0} w={420} h={480} r={30} style={{position: 'relative', background: '#1E2229', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 20, opacity: vis(F, K.call2) ? 0.55 : 1}}>
          <div style={{position: 'relative', width: 140, height: 140}}>
            <div style={{...abs(70 - 70 * (1 + ring * 0.5), 70 - 70 * (1 + ring * 0.5)), width: 140 * (1 + ring * 0.5), height: 140 * (1 + ring * 0.5), borderRadius: '50%', border: `3px solid ${TEAL}`, opacity: vis(F, K.call2) ? 0 : 1 - ring}} />
            <div style={{width: 140, height: 140, borderRadius: 70, background: TEAL, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="phone" size={76} color="#fff" /></div>
          </div>
          <T size={36} w={700} color="#fff">सुपरवायझर</T>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}><Moon size={40} /><T size={28} w={500} color="rgba(255,255,255,0.6)">रात्री · परत परत</T></div>
        </Card>
        <Center y={500} style={{width: 420}}><T size={34} w={700}>रात्रीचे फोन</T></Center>
        <div style={{...abs(300, -40)}}><XMark F={F} t={K.call2 - 0.05} size={120} /></div>
      </div>
    </AbsoluteFill>
  );
};

/* 14. not a general billing app: made for stone crushers */
const SP = {x: 540, y: 1120, k: 32};
const MODS = [['गेट एन्ट्री', 'truck'], ['ब्रास', 'layers'], ['रॉयल्टी पास', 'doc'], ['उधारी', 'user'], ['रोख', 'rupee']];
const Special = ({F}) => {
  const a = sc('special');
  return (
    <AbsoluteFill>
      <div style={{...abs(250, 200), ...up(F, a + 0.05, 8, 30)}}>
        <Card x={0} y={0} w={580} h={220} r={28} style={{position: 'relative', padding: '26px 30px', display: 'flex', alignItems: 'center', gap: 24, opacity: vis(F, K.nahi) ? 0.6 : 1}}>
          <div style={{width: 110, height: 130, borderRadius: 14, border: `3px solid ${INK}`, background: '#F4F4F5', padding: 14, boxSizing: 'border-box'}}>
            {[0, 1, 2, 3].map((i) => <div key={i} style={{height: 8, borderRadius: 4, background: FAINT, marginBottom: 14, width: i % 2 ? '60%' : '100%'}} />)}
          </div>
          <div><T size={30} w={600} color={MUTE}>साधं</T><T size={40} w={700}>General billing app</T></div>
        </Card>
        {vis(F, K.nahi) && <svg width={640} height={260} style={abs(-30, -20)}><path d="M20 240L610 20" stroke={RED} strokeWidth={10} strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - io(F, s(K.nahi - 0.1), s(K.nahi) + 6)} /></svg>}
        <div style={{...abs(480, -40)}}><XMark F={F} t={K.nahi} size={110} /></div>
      </div>
      <Stage {...SP}>
        <Ground x={-7} y={-4} w={14} d={8} />
        <Road x={-7} y={1.2} w={14} d={2.4} />
        <Plant x={-4.4} y={-3.4} run={1} F={F} />
        <Pile x={3.4} y={-2.4} r={1.4} h={1.8} seed={9} /><Pile x={5.4} y={-0.2} r={1.1} h={1.3} c={SANDC} seed={2} />
        <Dumper x={drive(F, a, 4, -10, 6, Easing.linear)} y={1.6} load={1} />
      </Stage>
      {vis(F, K.stone - 0.15) && <Center y={500} style={popS(F, K.stone - 0.15, 10)}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, background: '#fff', border: `4px solid ${INK}`, borderRadius: 30, padding: '16px 30px', boxShadow: `8px 10px 0 ${OR}`}}><DeskIcon size={84} /><div><T size={26} w={600} color={MUTE}>खास</T><T size={44} w={800}>स्टोन क्रशरसाठी</T></div></div>
      </Center>}
      {MODS.map(([l, ic], i) => {
        const t = K.biz - 0.1 + i * 0.14;
        return vis(F, t) && <div key={l} style={{...abs([70, 400, 730, 230, 570][i], i < 3 ? 690 : 790), ...popS(F, t, 9)}}><Chip size={28} color={OR}><Sym n={ic} size={30} color={OR} />{l}</Chip></div>;
      })}
    </AbsoluteFill>
  );
};

/* 15. CTA: comment CRUSHER */
const Cta = ({F}) => {
  const a = sc('cta');
  const word = 'CRUSHER';
  return (
    <AbsoluteFill>
      <div style={{...abs(60, 240), transform: `rotate(-4deg) translateY(${io(F, s(a), s(a) + 12, 900, 0, Easing.out(Easing.cubic))}px)`}}>
        <IPhone w={420}><Screen F={F} name="dash" y={0} time="9:00" /></IPhone>
      </div>
      {vis(F, K.achuk - 0.15) && <div style={{...abs(520, 300), ...popS(F, K.achuk - 0.15, 9)}}><Chip size={34} color={GRN}><Sym n="check" size={36} color={GRN} sw={3} />अचूक हिशोब</Chip></div>}
      {vis(F, K.mob - 0.15) && <div style={{...abs(540, 420), ...popS(F, K.mob - 0.15, 9)}}><Chip size={34} color="#fff" bg={OR} style={{borderColor: INK}}><Sym n="phone" size={34} color="#fff" />थेट मोबाईलवर</Chip></div>}
      {vis(F, K.comment - 0.3) && <div style={{...abs(110, 1000), width: 860, ...up(F, K.comment - 0.3, 8, 40)}}>
        <div style={{background: '#fff', border: `4px solid ${INK}`, borderRadius: 34, boxShadow: `10px 12px 0 ${OR}`, padding: '22px 26px', display: 'flex', alignItems: 'center', gap: 20}}>
          <div style={{width: 76, height: 76, borderRadius: 38, background: '#EEF0F2', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym n="user" size={44} color={MUTE} /></div>
          <div style={{flex: 1}}>
            <T size={26} w={600} color={MUTE}>कमेंट करा</T>
            <div style={{display: 'flex', alignItems: 'center', ...BRAND, fontSize: 76, fontWeight: 800, color: INK, letterSpacing: '0.02em'}}>{typed(F, K.crusher - 0.2, 0.6, word)}<span style={{width: 5, height: 64, background: OR, marginLeft: 6, opacity: Math.floor(F / 8) % 2 ? 1 : 0.2}} /></div>
          </div>
          <div style={{width: 92, height: 92, borderRadius: 46, background: vis(F, K.crusher + 0.5) ? OR : FAINT, display: 'flex', alignItems: 'center', justifyContent: 'center', border: `3px solid ${INK}`, transform: `scale(${1 + 0.12 * io(F, s(K.crusher + 0.5), s(K.crusher + 0.5) + 3) * io(F, s(K.crusher + 0.5) + 3, s(K.crusher + 0.5) + 9, 1, 0)})`}}><Sym n="send" size={48} color="#fff" fill="#fff" sw={1.6} /></div>
        </div>
      </div>}
      {vis(F, K.comment - 0.1) && <div style={{...abs(630, 880), ...popS(F, K.comment - 0.1, 9)}}><svg viewBox="0 0 24 24" width={100} height={100}><path d="M12 20V6M6 12l6-6 6 6" fill="none" stroke={INK} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" transform="rotate(180 12 12)" /></svg></div>}
    </AbsoluteFill>
  );
};

const Outro = ({F}) => (
  <AbsoluteFill>
    <Center y={340}><div style={{transform: `scale(${pop(F, OUTRO_AT + 0.05, 11)})`}}><DeskIcon size={220} /></div></Center>
    <Center y={620} style={up(F, OUTRO_AT + 0.25, 12, 30)}><Wordmark size={120} /></Center>
    <Center y={780} style={up(F, OUTRO_AT + 0.45, 12, 30)}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}><Mark size={44} color={INK} /><div style={{...BRAND, fontSize: 40, fontWeight: 600, color: MUTE}}>by Outgrid Labs</div></div>
    </Center>
    <Center y={920} style={up(F, OUTRO_AT + 0.65, 12, 30)}><Chip size={42} color="#fff" bg={OR} style={{borderColor: INK}}>कमेंट करा “CRUSHER”</Chip></Center>
    <Center y={1050} style={up(F, OUTRO_AT + 0.85, 12, 30)}><Chip size={38}><Logo src="whatsapp.svg" size={44} />{PHONE}</Chip></Center>
  </AbsoluteFill>
);

/* ---------- main ---------- */
const COMPS = {hook: Hook, call: CallSc, photo: Photo, trips: Trips, money: Money, half: Half, plants: Plants, intro: Intro, gate: Gate1, sync: Sync, dash: Dash, one: One, nomore: NoMore, special: Special, cta: Cta, outro: Outro};
const LABELS = {hook: '// every night', call: '// 9:00 pm', photo: '// the register photo', trips: '// trips & brass', money: '// cash & udhari', half: '// half the story', plants: '// two plants',
  intro: '// crusherdesk', gate: '// gate entry', sync: '// live', dash: '// owner dashboard', one: '// one screen', nomore: '// no more', special: '// built for crushers', cta: '// comment'};
const Video = () => <IsoVideo scenes={SCENES} comps={COMPS} labels={LABELS} chunks={CAPS} total={TOTAL} outroAt={OUTRO_AT} hi={ORT} />;
const Root = () => <Composition id="Reel" component={Video} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
registerRoot(Root);
