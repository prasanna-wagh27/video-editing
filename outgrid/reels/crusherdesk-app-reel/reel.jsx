/*
 * "CrusherDesk app reel": short Marathi reel built on the real app screen recording (public/scr/*.jpg, see build/extract.sh).
 * Everything on the phone, and every piece lifted out of it, is cut from the recording. Timing: cues.mjs. Captions: captions_raw.js.
 * Drawn here: the night desk hook (its slips and chat lines are illustrative), truck, chips, end card.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Audio, Img, Easing, staticFile, useCurrentFrame} from 'remotion';
import {FPS, s, io, pop, abs, Mark, BRAND, InstagramLogo} from '../../shared/kit.jsx';
import {INK, LAT, Stage, Box, FaceT, Person, Logo, Ico} from '../../shared/iso.jsx';
import {Floor, Desk, Book} from '../business-process-audit/props.jsx';
import {CAPS} from './captions_raw.js';
import {TOTAL_S, srcFrame, fx} from './cues.mjs';

const TOTAL = s(TOTAL_S);
const PHONE = '8010950380';
const OR = '#FF6B1A', ORT = '#E8590C', YEL = '#FFC53A', NIGHT = '#131A2E', PAPER = '#F1EFE8', GRN = '#14803C', RED = '#E5484D';
const ease = Easing.inOut(Easing.cubic), outC = Easing.out(Easing.cubic), inC = Easing.in(Easing.cubic);
const on = (F, a, b) => F >= s(a) && F < s(b);
const mix = (a, b, k) => a + (b - a) * k;

/* ---------- backgrounds: a new colour sweeps in on each chapter ---------- */
const BGS = [[0, NIGHT], [18.55, OR], [24.0, NIGHT], [29.35, PAPER], [37.2, OR], [42.4, PAPER], [45.05, OR]];
const TRUCK = [8.0, 9.35]; // the truck wipes night -> paper
// text theme on a background colour: 'n' night, 'o' orange, 'p' paper
const kindOf = (c) => (c === NIGHT ? 'n' : c === OR ? 'o' : 'p');
const sweepK = (F, t) => io(F, s(t), s(t) + 14, 0, 1, ease) * 150;
// [kind, clip-path] layers for header and captions, so their colour changes exactly at the moving edge
const themes = (F) => {
  if (on(F, TRUCK[0], TRUCK[1])) { const e = Math.min(1080, Math.max(0, truckX(F) + TW * 0.35)); return [['n', `inset(0 0 0 ${e}px)`], ['p', `inset(0 ${1080 - e}px 0 0)`]]; }
  if (F < s(TRUCK[1])) return [['n']];
  const i = BGS.findLastIndex(([t], k) => k > 0 && F >= s(t));
  if (i < 1) return [['p']];
  const cur = kindOf(BGS[i][1]), prev = i === 1 ? 'p' : kindOf(BGS[i - 1][1]), k = sweepK(F, BGS[i][0]);
  if (k >= 150) return [[cur]];
  return [[prev, `polygon(${k}% 0, 300% 0, 300% 100%, ${k - 40}% 100%)`], [cur, `polygon(-100% 0, ${k}% 0, ${k - 40}% 100%, -100% 100%)`]];
};
const Dots = ({c}) => <AbsoluteFill style={{backgroundImage: `radial-gradient(${c} 1.3px, transparent 1.8px)`, backgroundSize: '14px 14px'}} />;
const Bg = ({F}) => (
  <AbsoluteFill style={{background: PAPER}}>
    <Dots c="rgba(20,20,20,0.10)" />
    {BGS.slice(1).map(([t, c], i) => {
      if (F < s(t) || (BGS[i + 2] && F > s(BGS[i + 2][0]) + 20)) return null;
      const k = sweepK(F, t);
      return (
        <AbsoluteFill key={i} style={{background: c, clipPath: `polygon(0 0, ${k}% 0, ${k - 40}% 100%, 0 100%)`}}>
          <Dots c={c === PAPER ? 'rgba(20,20,20,0.10)' : c === NIGHT ? 'rgba(255,255,255,0.07)' : 'rgba(255,255,255,0.16)'} />
        </AbsoluteFill>
      );
    })}
  </AbsoluteFill>
);

/* ---------- chrome: brand + contact number, on screen from the first to the last frame ---------- */
const DeskIcon = ({size = 56}) => (
  <div style={{width: size, height: size, borderRadius: size * 0.26, background: OR, border: `${Math.max(2.5, size * 0.03)}px solid #fff`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
    <svg viewBox="0 0 24 24" width={size * 0.68} height={size * 0.68} fill="none" stroke="#fff" strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round">
      <path d="M2.5 13.5l1.5-6h9l-1 6z" fill="rgba(255,255,255,0.25)" /><path d="M13 9.5h4l3.5 3.5v3h-8" /><path d="M2.5 13.5v2.5h10" /><circle cx="6.5" cy="17" r="1.9" fill={OR} /><circle cx="16.5" cy="17" r="1.9" fill={OR} /><path d="M5.5 7.5l1-2.5h4l1 2.5" />
    </svg>
  </div>
);
const Word = ({size, color, desk}) => <div style={{...BRAND, fontSize: size, fontWeight: 800, letterSpacing: '-0.03em', color, lineHeight: 1, whiteSpace: 'nowrap'}}>Crusher<span style={{color: desk}}>Desk</span></div>;
const Header = ({F, th}) => {
  const d = th !== 'p', org = th === 'o';
  const beat = 1 + 0.045 * Math.max(0, Math.sin((F / FPS) * Math.PI * 0.8)) ** 12;
  return (
    <div style={{...abs(56, 126), width: 968, height: 76, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14}}><DeskIcon size={60} /><Word size={42} color={d ? '#fff' : INK} desk={org ? '#FFE3A3' : OR} /></div>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, background: '#fff', borderRadius: 999, height: 74, padding: '0 28px 0 12px', boxShadow: '0 6px 22px rgba(0,0,0,0.20)', transform: `scale(${beat})`}}>
        <Logo src="whatsapp.svg" size={52} /><div style={{fontSize: 44, fontWeight: 700, color: INK, ...LAT, lineHeight: 1, paddingTop: 8, fontVariantNumeric: 'tabular-nums'}}>{PHONE}</div>
      </div>
    </div>
  );
};

/* ---------- captions ---------- */
const HI = new Set(['कागदी', 'व्हॉट्सॲप', 'अनेक', 'एकाच', 'विक्री,', 'रोख,', 'यूपीआय,', 'ब्रास', 'ट्रिप्स.', 'तीस', 'सेकंदात', 'नेटवर्क', 'बदलली,', 'कारण', 'नोंद', 'मालकाला', 'उधारी', 'आपोआप', 'कमी', 'कॅश', 'बुकमध्येही', 'डिझेल,', 'खर्च,', 'हजेरी', 'पगार', 'ॲपमध्ये', 'सात', 'दिवसांची', "'डेमो'", 'डीएम']);
const CH = CAPS.filter((c) => c.a >= s(5));
const Captions = ({F, th}) => {
  const c = CH.find((k, i) => F >= k.a && F < (CH[i + 1] ? CH[i + 1].a : k.b + 8));
  if (!c) return null;
  const d = th !== 'p', org = th === 'o';
  return (
    <div style={{...abs(60, 1412), width: 960, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 17px'}}>
      {c.words.map((w, i) => {
        const p = io(F, w.t - 1, w.t + 5), lit = F >= w.t - 1, hi = HI.has(w.w);
        return <span key={i} style={{fontSize: 68, lineHeight: 1.3, fontWeight: 700, ...LAT, display: 'inline-block', whiteSpace: 'nowrap', opacity: lit ? 1 : 0.34, transform: `scale(${hi ? 0.95 + 0.05 * p : 1})`,
          color: hi && lit ? (org ? '#FFE9A8' : d ? YEL : ORT) : d ? '#fff' : INK}}>{w.w.replace(/'/g, '')}</span>;
      })}
    </div>
  );
};

/* ---------- the phone ---------- */
const scr = (n) => staticFile(`scr/${n}.jpg`);
const W = 726, H = 1622;
const Phone = ({n, dim = 0, children}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H}}>
    <div style={{...abs(-15, -15), width: W + 30, height: H + 30, borderRadius: 112, background: '#15171B', boxShadow: '0 0 0 3px #3A3E45, 0 50px 90px rgba(0,0,0,0.38), 0 12px 28px rgba(0,0,0,0.24)'}} />
    <div style={{...abs(0, 0), width: W, height: H, borderRadius: 98, overflow: 'hidden', background: '#F7F9F9'}}>
      <Img src={scr(n)} style={{width: W, height: H, display: 'block'}} />
      <div style={{...abs(0, 0), width: W, height: H, background: '#0B1020', opacity: dim}} />
    </div>
    {children}
  </div>
);
// a piece of the recorded screen, lifted off the phone. r = [x, y, w, h] on the 726x1622 screen
const Piece = ({n, r, rad = 26, style = {}, ring = OR}) => (
  <div style={{width: r[2], height: r[3], borderRadius: rad, overflow: 'hidden', position: 'relative', background: '#fff', boxShadow: `0 0 0 5px ${ring}, 0 26px 50px rgba(0,0,0,0.34)`, ...style}}>
    <Img src={scr(n)} style={{position: 'absolute', left: -r[0], top: -r[1], width: W, height: H, maxWidth: 'none'}} />
  </div>
);
const Lift = ({F, t, end, n, r, k = 1.12, dx = 0, dy = 0, rot = 0, rad, ring}) => {
  if (!on(F, t, end + 0.2)) return null;
  const p = pop(F, t, 13) * io(F, s(end), s(end) + 6, 1, 0, ease);
  return (
    <div style={{...abs(r[0] + dx * p, r[1] + dy * p), transform: `scale(${1 + (k - 1) * p}) rotate(${rot * p}deg)`, opacity: Math.min(1, p * 4), zIndex: 5}}>
      <Piece n={n} r={r} rad={rad} ring={ring} />
    </div>
  );
};
// camera keys: [t, move_s, screen point y shown at stage centre, zoom, rotY, rotX, rotZ, dx]
const CAM = [
  [8.5, 0.01, -1500, 0.7, 24, 10, -4, 0], [8.72, 0.75, 811, 0.7, -7, 4, 0, 0],
  [10.25, 0.6, 470, 1.1, 5, 2, 0, 40], [12.0, 0.5, 811, 0.7, -6, 3, 0, 0],
  [14.35, 0.5, 640, 1.16, 0, 0, 0, 0],
  [18.55, 0.45, 800, 0.72, 9, 3, 0, 60], [20.1, 0.5, 900, 0.86, 5, 2, 0, 60], [21.75, 0.5, 1130, 1.02, -3, 2, 0, 0],
  [24.0, 0.45, 811, 0.71, -9, 3, 0, 0], [24.85, 0.45, 760, 1.08, 4, 2, 0, 0], [26.2, 0.45, 1010, 1.08, -4, 2, 0, 0], [27.45, 0.5, 850, 0.74, 0, 0, 0, 0],
  [29.35, 0.45, 811, 0.71, 8, 3, 0, 0], [30.1, 0.5, 640, 1.12, -3, 1, 0, 0], [31.4, 0.5, 1090, 1.12, 3, 1, 0, 0],
  [32.25, 0.45, 720, 0.98, -5, 2, 0, 0], [33.6, 0.45, 930, 1.12, 0, 0, 0, 0], [35.1, 0.45, 811, 0.72, 7, 3, 0, 0], [35.75, 0.5, 850, 1.1, -2, 1, 0, 0],
  [37.0, 0.45, 811, 0.7, 0, 0, 0, 0],
];
const cam = (F) => CAM.slice(1).reduce((v, [t, d, ...to]) => { const k = io(F, s(t), s(t + d), 0, 1, ease); return k <= 0 ? v : v.map((a, i) => mix(a, to[i], k)); }, CAM[0].slice(2));
const CY = 800;
const Rig = ({F, v, children, op = 1}) => {
  const [y, z, ry, rx, rz, dx] = v, fl = Math.sin(F / 26) * 5;
  return (
    <div style={{...abs(540, CY), width: 0, height: 0, perspective: 2600, opacity: op}}>
      <div style={{position: 'absolute', left: -W / 2, top: -H / 2, width: W, height: H, transformStyle: 'preserve-3d', transform: `translate(${dx}px, ${(H / 2 - y) * z + fl}px) scale(${z}) rotateY(${ry + Math.sin(F / 40) * 1.2}deg) rotateX(${rx}deg) rotateZ(${rz}deg)`}}>{children}</div>
    </div>
  );
};
const MASK = 'linear-gradient(to bottom, transparent 216px, #000 256px, #000 1330px, transparent 1396px)';
const Tilt = ({children}) => <AbsoluteFill style={{WebkitMaskImage: MASK, maskImage: MASK}}>{children}</AbsoluteFill>;

const Main = ({F}) => {
  if (!on(F, 8.5, 37.75)) return null;
  const DIM = [[10.5, 12.0], [14.6, 18.5], [22.9, 23.95], [26.75, 27.4], [27.9, 29.25], [30.25, 31.3], [31.45, 32.2], [33.75, 35.05], [35.85, 37.0]];
  const dim = Math.max(...DIM.map(([a, b]) => Math.min(io(F, s(a), s(a) + 6, 0, 1, ease), io(F, s(b) - 2, s(b) + 4, 1, 0, ease)))) * 0.42;
  const L = (p) => <Lift F={F} {...p} />;
  const swap = F >= s(34.25);
  const flip = io(F, s(34.12), s(34.25), 0, 90, inC) + (swap ? io(F, s(34.25), s(34.42), 0, 90, outC) : 0);
  return (
    <Tilt>
      <Rig F={F} v={cam(F)}>
        <Phone n={srcFrame('main', F)} dim={dim}>
          {/* one or many plants */}
          {L({t: 10.62, end: 12.0, n: fx('plants'), r: [24, 206, 510, 428], k: 1.1, dx: 70, dy: 20, rad: 30})}
          {/* sale, cash, UPI, brass, trips: each lifts as it is spoken */}
          {L({t: 14.62, end: 15.36, n: fx('day'), r: [30, 384, 420, 165], k: 1.42, dx: 60, dy: 20})}
          {L({t: 15.38, end: 16.04, n: fx('day'), r: [34, 562, 208, 118], k: 1.6, dx: 60, dy: -8})}
          {L({t: 16.06, end: 16.86, n: fx('day'), r: [256, 562, 208, 118], k: 1.6, dx: 6, dy: -8})}
          {L({t: 17.2, end: 18.45, n: fx('day'), r: [28, 718, 326, 206], k: 1.12, dx: 10, dy: 26, rot: -2})}
          {L({t: 17.95, end: 18.45, n: fx('day'), r: [374, 718, 326, 206], k: 1.12, dx: -4, dy: 26, rot: 2})}
          {/* saved trip */}
          {L({t: 23.0, end: 23.95, n: fx('saved'), r: [16, 1296, 694, 128], k: 1.06, dy: -70})}
          {/* reason */}
          {L({t: 26.76, end: 27.4, n: fx('reason'), r: [370, 1000, 332, 88], k: 1.4, dx: -60, dy: 20, rad: 24})}
          {/* dues */}
          {L({t: 30.3, end: 31.3, n: fx('dues'), r: [28, 480, 336, 218], k: 1.4, dx: 150, dy: 10})}
          {[[1000, 104], [1142, 104], [1284, 104]].map(([y, h], i) => <React.Fragment key={y}>{L({t: 31.42 + i * 0.13, end: 32.15, n: fx('dues'), r: [16, y, 694, h], k: 1.05, dx: i % 2 ? 8 : -8, dy: (i - 1) * 16, rad: 24})}</React.Fragment>)}
          {/* balance 64,000 -> 44,000 */}
          {on(F, 33.72, 35.25) && (
            <div style={{...abs(251, 868), transform: `scale(${1 + 0.95 * pop(F, 33.74, 13) * io(F, s(35.0), s(35.2), 1, 0, ease)}) rotateX(${swap ? flip - 180 : flip}deg)`, zIndex: 6}}>
              <Piece n={swap ? fx('after') : fx('before')} r={[486, 870, 224, 196]} ring={swap ? GRN : OR} />
            </div>
          )}
          {/* cash book */}
          {L({t: 35.9, end: 37.0, n: fx('cash'), r: [14, 878, 700, 112], k: 1.07, dy: -10, rad: 24, ring: GRN})}
        </Phone>
      </Rig>
    </Tilt>
  );
};

/* ---------- small overlays ---------- */
// time taken in the recording from opening the form to the saved message
const Timer = ({F}) => {
  if (!on(F, 18.75, 24.1)) return null;
  const p = pop(F, 18.8, 12) * io(F, s(23.85), s(24.05), 1, 0, ease);
  const sec = Math.min(16, Math.max(0, srcFrame('main', F) / 30 - 22.9)), done = F >= s(21.85), R = 92, C = 2 * Math.PI * R;
  return (
    <div style={{...abs(62, 330), width: 232, height: 232, transform: `scale(${p * (done ? 1 + 0.1 * Math.max(0, 1 - (F - s(21.85)) / 10) : 1)})`}}>
      <svg width={232} height={232} style={abs(0, 0)}>
        <circle cx={116} cy={116} r={112} fill="#fff" /><circle cx={116} cy={116} r={R} fill="none" stroke="#ECE8DF" strokeWidth={15} />
        <circle cx={116} cy={116} r={R} fill="none" stroke={done ? GRN : OR} strokeWidth={15} strokeLinecap="round" strokeDasharray={`${(C * sec) / 30} ${C}`} transform="rotate(-90 116 116)" />
      </svg>
      <div style={{...abs(0, 62), width: 232, textAlign: 'center', fontSize: 86, fontWeight: 800, color: done ? GRN : INK, lineHeight: 1, ...LAT, fontVariantNumeric: 'tabular-nums'}}>{Math.floor(sec)}</div>
      <div style={{...abs(0, 142), width: 232, textAlign: 'center', fontSize: 34, fontWeight: 600, color: '#5B574E', lineHeight: 1}}>सेकंद</div>
    </div>
  );
};
const NoNet = ({F}) => {
  if (!on(F, 22.2, 24.1)) return null;
  const p = pop(F, 22.3, 12) * io(F, s(23.85), s(24.05), 1, 0, ease), cut = io(F, s(22.72), s(23.0), 0, 1, outC);
  return (
    <div style={{...abs(716, 330), width: 232, height: 232, borderRadius: 116, background: '#fff', transform: `scale(${p})`}}>
      <svg viewBox="0 0 232 232" width={232} height={232}>
        {[0, 1, 2, 3].map((i) => <rect key={i} x={66 + i * 27} y={134 - 20 - i * 18} width={18} height={20 + i * 18} rx={6} fill={cut > i / 4 ? '#CFCBC1' : INK} />)}
        <path d="M66 138L166 46" stroke="#fff" strokeWidth={22} strokeLinecap="round" pathLength="1" strokeDasharray={`${cut} 2`} opacity={cut > 0 ? 1 : 0} />
        <path d="M66 138L166 46" stroke={RED} strokeWidth={11} strokeLinecap="round" pathLength="1" strokeDasharray={`${cut} 2`} opacity={cut > 0 ? 1 : 0} />
      </svg>
      <div style={{...abs(0, 160), width: 232, textAlign: 'center', fontSize: 32, fontWeight: 700, color: RED, lineHeight: 1}}>नेटवर्क नाही</div>
    </div>
  );
};
// old line, new line and reason, all cut from the recording, handed to the owner
const Owner = ({F}) => {
  if (!on(F, 27.75, 29.5)) return null;
  const out = io(F, s(29.3), s(29.45), 1, 0, ease), k = 1.24;
  const it = (t, y, node) => { const p = pop(F, t, 14); return <div style={{...abs(540, y), transform: `translate(-50%, ${(1 - p) * 120}px)`, opacity: Math.min(1, p * 2) * out}}>{node}</div>; };
  const eye = pop(F, 28.42, 11), st = io(F, s(28.05), s(28.3), 0, 1, outC);
  const row = (n, ring) => <div style={{width: 690 * k, height: 86 * k}}><div style={{transform: `scale(${k})`, transformOrigin: '0 0'}}><Piece n={n} r={[18, 842, 690, 86]} ring={ring} rad={22} /></div></div>;
  return (
    <AbsoluteFill>
      {it(27.82, 640, <div style={{position: 'relative'}}>{row(fx('d4'), '#9BA1AE')}<div style={{...abs(455, 54), width: 370 * st, height: 7, borderRadius: 4, background: RED}} /></div>)}
      {it(27.98, 790, row(fx('d5'), GRN))}
      {it(28.14, 940, <div style={{width: 332 * k, height: 88 * k}}><div style={{transform: `scale(${k})`, transformOrigin: '0 0'}}><Piece n={fx('reason')} r={[370, 1000, 332, 88]} rad={22} ring={YEL} /></div></div>)}
      <div style={{...abs(540, 400), transform: `translate(-50%, 0) scale(${eye * out})`, display: 'flex', alignItems: 'center', gap: 20, background: YEL, borderRadius: 999, padding: '20px 44px 20px 30px', boxShadow: '0 20px 44px rgba(0,0,0,0.35)'}}>
        <Ico size={84} color={INK} sw={1.9} d={<><circle cx="12" cy="8" r="4" /><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" /></>} />
        <div style={{fontSize: 72, fontWeight: 800, color: INK, lineHeight: 1, paddingTop: 12}}>मालक</div>
        <Ico size={72} color={INK} sw={2} d={<><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z" /><circle cx="12" cy="12" r="3" fill={INK} /></>} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------- diesel, expenses, attendance, pay: a row of phones, then all of them fold into one ---------- */
const ROW = [['main', 37.2], ['diesel', 38.0, [14, 884, 700, 110]], ['kharch', 39.35, [14, 880, 700, 116]], ['hajeri', 40.65, [16, 722, 690, 206]], ['pagar', 41.95, [14, 456, 700, 60]]];
const Row = ({F}) => {
  if (!on(F, 37.15, 45.15)) return null;
  const pos = ROW.slice(1).reduce((v, [, t]) => v + io(F, s(t) - 7, s(t) + 6, 0, 1, ease), 0);
  const wide = io(F, s(42.35), s(42.95), 0, 1, ease), fold = io(F, s(43.25), s(43.8), 0, 1, Easing.in(Easing.back(1.2))), big = pop(F, 43.75, 12);
  const out = io(F, s(44.95), s(45.12), 0, 1, inC);
  const order = [1, 2, 3, 4, 0];
  return (
    <AbsoluteFill style={{transform: `translateX(${out * 1300}px)`}}>
      {order.map((i) => {
        const [tr] = ROW[i], slot = [2, 0, 1, 3, 4][i], isMain = i === 0;
        const x1 = (i - pos) * 700, z1 = 0.7 - 0.06 * Math.min(1, Math.abs(i - pos));
        const x2 = (slot - 2) * 205, z2 = isMain ? 0.34 : 0.27;
        const x = mix(mix(x1, x2, wide), 0, fold), z = mix(mix(z1, z2, wide), isMain ? 0.34 : 0.1, fold) + (isMain ? big * 0.36 : 0);
        const ry = mix(Math.max(-32, Math.min(32, (i - pos) * -30)), 0, wide);
        if (Math.abs(x) > 1100 || (fold >= 1 && !isMain)) return null;
        const r = ROW[i][2], t = ROW[i][1];
        const n = isMain && F < s(42.4) ? srcFrame('main', F) : srcFrame(tr, F);
        const lt = {diesel: 38.72, kharch: 40.0, hajeri: 41.3, pagar: 42.12}[tr];
        return (
          <div key={i} style={{position: 'absolute', inset: 0, zIndex: isMain ? 3 : 2}}>
            <Rig F={F + i * 20} v={[811, z, ry, 2, mix(0, (slot - 2) * 3 * (1 - fold), wide), x]}>
              <Phone n={n}>{r && lt && <Lift F={F} t={lt} end={t + (tr === 'pagar' ? 0.42 : 1.12)} n={n} r={r} k={1.14} rad={24} ring={INK} />}</Phone>
            </Rig>
          </div>
        );
      })}
      {on(F, 43.75, 44.5) && Array.from({length: 14}, (_, i) => { const a = (i / 14) * Math.PI * 2, d = io(F, s(43.75), s(44.35), 180, 560, outC); return <div key={i} style={{...abs(540 + Math.cos(a) * d - 8, 800 + Math.sin(a) * d * 1.15 - 8), width: 16, height: 16, borderRadius: i % 2 ? 8 : 3, background: i % 3 ? OR : YEL, opacity: io(F, s(44.05), s(44.4), 1, 0)}} />; })}
    </AbsoluteFill>
  );
};

/* ---------- hook: late night, slips and messages ---------- */
const SlipP = ({w = 250, children, rot = 0}) => (
  <div style={{width: w, background: '#FFFBEF', transform: `rotate(${rot}deg)`, borderRadius: 8, padding: '14px 18px 12px', boxSizing: 'border-box', boxShadow: '0 12px 26px rgba(0,0,0,0.35)', borderTop: `9px solid ${OR}`, color: '#1D3A8A', fontSize: 31, fontWeight: 600, lineHeight: 1.28, whiteSpace: 'nowrap', ...LAT}}>{children}</div>
);
const Wa = ({children, w = 300, time}) => (
  <div style={{width: w, background: '#D9FDD3', borderRadius: '20px 20px 4px 20px', padding: '16px 20px 10px', boxSizing: 'border-box', boxShadow: '0 12px 26px rgba(0,0,0,0.35)', color: '#111B21', fontSize: 32, fontWeight: 500, lineHeight: 1.25, whiteSpace: 'nowrap', ...LAT}}>{children}<div style={{textAlign: 'right', fontSize: 21, color: '#667781'}}>{time}</div></div>
);
// [kind, land time, x, y, rot, content...]
const BITS = [
  ['s', -0.4, 80, 1080, -9, 'जाधव', '4 ब्रास'], ['s', -0.2, 770, 1130, 8, 'डिझेल', '60 लि.'],
  ['s', 0.45, 250, 1190, 5, 'पाटील', 'बाकी?'], ['w', 0.95, 716, 720, 3, 'ट्रिप टाकली का?', '9:42 PM'],
  ['s', 1.5, 560, 1215, -6, 'MH-12', '5 ब्रास'], ['w', 2.0, 52, 740, -3, 'हिशोब पाठवा', '10:15 PM'],
  ['s', 3.0, 40, 1235, 12, 'खर्च', '₹350'], ['s', 3.5, 800, 1240, -11, 'रोख', '₹10,200'], ['w', 4.1, 690, 895, -4, 'आकडा जुळत नाही', '12:03 AM'],
  ['s', 5.45, 400, 1060, -5, 'स्लिप बुक', 'पान 48'], ['s', 5.7, 150, 960, 8, 'गायकवाड', '₹17,000'], ['s', 5.95, 640, 1040, 10, 'पवार', '6 ब्रास'],
  ['w', 6.95, 150, 560, 4, 'फोटो पाठवला', '10:48 PM'], ['w', 7.2, 560, 520, -4, 'कोणती गाडी?', '11:20 PM'], ['w', 7.5, 330, 760, 2, 'उद्या बघू', '11:56 PM'],
];
const Truck = ({w, F}) => (
  <svg width={w} height={(w * 80) / 138} viewBox="0 0 138 80" style={{overflow: 'visible', display: 'block'}}>
    <path d="M4 20H88L82 54H16Z" fill={OR} stroke={INK} strokeWidth={2} strokeLinejoin="round" /><path d="M28 21l5 32M48 21l1 32M68 21l-3 32" stroke={INK} strokeWidth={2} opacity=".3" />
    <path d="M92 24H114L128 42V62H92Z" fill={YEL} stroke={INK} strokeWidth={2} strokeLinejoin="round" /><path d="M99 30H111L120 43H99Z" fill="#DDF1F7" stroke={INK} strokeWidth={1.8} strokeLinejoin="round" />
    <rect x="12" y="55" width="118" height="8" rx="2" fill={INK} />
    {[30, 58, 110].map((x) => <g key={x} transform={`rotate(${F * 14} ${x} 66)`}><circle cx={x} cy={66} r={12} fill="#26282B" stroke={INK} strokeWidth={1.5} /><circle cx={x} cy={66} r={5.4} fill="#D9DBDD" /><path d={`M${x - 9} 66h18M${x} 57v18`} stroke="#5A5E64" strokeWidth={1.4} /></g>)}
  </svg>
);
const TW = 900, truckX = (F) => io(F, s(TRUCK[0]), s(TRUCK[1]), -TW - 60, 1240, Easing.inOut(Easing.quad));
const Clock = ({F}) => {
  const m = 21 * 60 + io(F, 0, s(4.9), 0, 185, Easing.linear), hh = ((m / 60) % 12) * 30, mm = (m % 60) * 6;
  return (
    <svg width={250} height={250} viewBox="0 0 250 250" style={abs(415, 585)}>
      <circle cx={125} cy={125} r={118} fill="#fff" stroke={OR} strokeWidth={12} />
      {Array.from({length: 12}, (_, i) => <rect key={i} x={121} y={24} width={8} height={i % 3 ? 12 : 22} rx={3} fill={INK} transform={`rotate(${i * 30} 125 125)`} />)}
      <rect x={119} y={66} width={12} height={66} rx={6} fill={INK} transform={`rotate(${hh} 125 125)`} /><rect x={121} y={40} width={8} height={92} rx={4} fill={RED} transform={`rotate(${mm} 125 125)`} /><circle cx={125} cy={125} r={11} fill={INK} />
    </svg>
  );
};
const Hook = ({F}) => {
  if (F >= s(TRUCK[1])) return null;
  const tx = truckX(F), edge = Math.max(0, tx + TW * 0.35), txt = io(F, s(5.0), s(5.25), 1, 0, ease), push = 1 + 0.05 * io(F, 0, s(8), 0, 1, Easing.linear);
  const ln = (t0, t1, size, color, words) => (
    <div style={{display: 'flex', justifyContent: 'center', gap: size * 0.26, height: size * 1.12}}>{words.map(([w, t], i) => { const p = t <= 0 ? 1 : pop(F, t, 14), l = F >= s(t); return <span key={i} style={{fontSize: size, fontWeight: 800, color, lineHeight: 1.2, whiteSpace: 'nowrap', ...LAT, opacity: l ? 1 : 0.42, display: 'inline-block', transform: l ? `scale(${0.9 + 0.1 * p})` : 'scale(.9)'}}>{w}</span>; })}</div>
  );
  return (
    <AbsoluteFill style={{background: NIGHT, clipPath: `inset(0 0 0 ${edge}px)`}}>
      <Dots c="rgba(255,255,255,0.07)" />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 620px 560px at 540px 1010px, rgba(255,190,90,0.34), transparent 70%)'}} />
      <AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: '540px 1000px'}}>
        <div style={{opacity: txt}}><Clock F={F} /></div>
        <Stage x={540} y={1130} k={118}>
          <Desk x={-1.5} y={-1.0} w={3} d={1.8} laptop={false} paper={4} />
          <Person x={-0.1} y={-1.5} z={0.3} sc={1.5} c={OR} />
          <Box x={-0.35} y={-0.45} z={0.82} w={1.1} d={0.75} h={0.09} c="#B4432F" top="#FFFBEF" />
        </Stage>
        {BITS.map(([k, t, x, y, r, a, b], i) => {
          if (F < s(t) - 8) return null;
          const p = io(F, s(t) - 8, s(t) + 2, 0, 1, outC), sq = 1 + 0.07 * Math.max(0, 1 - Math.abs(F - s(t) - 2) / 4);
          const reach = s(TRUCK[0]) + 4 + (x / 1080) * 14, g = io(F, reach, reach + 11, 0, 1, ease); // hop into the passing bed
          const px = mix(x, tx + 210 + (i % 4) * 70, g), py = mix(mix(y - (k === 's' ? 700 : 0), y, k === 's' ? p : 1), 900 + (i % 3) * 26, g) - Math.sin(g * Math.PI) * 200;
          return <div key={i} style={{...abs(px, py), transform: `scale(${(k === 's' ? sq : p * sq) * mix(1, 0.62, g)}) rotate(${mix(r + (1 - p) * 40, r * 2, g)}deg)`, opacity: g > 0.98 ? 0 : 1}}>{k === 's' ? <SlipP w={210}>{a}<br />{b}</SlipP> : <Wa w={a.length > 13 ? 330 : 280} time={b}>{a}</Wa>}</div>;
        })}
      </AbsoluteFill>
      <div style={{...abs(0, 262), width: 1080, opacity: txt, transform: `translateY(${(1 - txt) * -40}px)`}}>
        {ln(0, 0, 92, '#fff', [['रोजचा', 0], ['हिशोब', 0], ['जुळवायला', 1.75]])}
        {ln(0, 0, 168, YEL, [['रात्री', 2.9], ['2-3', 3.28], ['तास?', 4.08]])}
      </div>
    </AbsoluteFill>
  );
};
const TruckPass = ({F}) => {
  if (!on(F, TRUCK[0], TRUCK[1] + 0.05)) return null;
  const x = truckX(F), y = 840 + Math.sin(F * 1.3) * 4;
  return (
    <AbsoluteFill>
      {Array.from({length: 9}, (_, i) => { const a = (F * 1.4 + i * 7) % 40; return <div key={i} style={{...abs(x - 40 - a * 7 + (i % 3) * 60, 1310 - a * 3 - (i % 4) * 18), width: 50 + a * 3, height: 50 + a * 3, borderRadius: 200, background: '#C9B99A', opacity: 0.55 * (1 - a / 40)}} />; })}
      <div style={{...abs(x + 60, y - 60), width: TW * 0.5, height: 260}}>{[0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{...abs(20 + i * 66, 60 + (i % 2) * 26), width: 120, height: 150, background: i % 3 === 1 ? '#D9FDD3' : '#FFFBEF', borderRadius: 10, border: `3px solid ${INK}`, transform: `rotate(${[-14, 9, -5, 15, -10, 7][i]}deg)`, opacity: x > -200 + i * 120 ? 1 : 0}} />)}</div>
      <div style={abs(x, y)}><Truck w={TW} F={F} /></div>
    </AbsoluteFill>
  );
};

/* ---------- ending ---------- */
const typed = (F, t, d, str) => { const g = [...new Intl.Segmenter('mr', {granularity: 'grapheme'}).segment(str)].map((x) => x.segment); return g.slice(0, Math.round(io(F, s(t), s(t + d), 0, g.length, Easing.linear))).join(''); };
const Cta = ({F}) => {
  if (F < s(45.05)) return null;
  const up = (t) => { const p = pop(F, t, 14); return {opacity: Math.min(1, p * 2), transform: `translateY(${(1 - p) * 110}px)`}; };
  const card = {background: '#fff', borderRadius: 44, boxShadow: '0 24px 50px rgba(90,30,0,0.30)', boxSizing: 'border-box'};
  const sent = F >= s(49.5), dm = pop(F, 45.55, 12) * (1 + 0.14 * Math.sin(Math.PI * io(F, s(50.8), s(51.2), 0, 1, Easing.linear))), ring = ((F - s(50.8)) % 40) / 40;
  const press = 1 - 0.12 * Math.max(0, 1 - Math.abs(F - s(49.5)) / 4);
  return (
    <AbsoluteFill>
      {/* 7-day trial */}
      <div style={{...abs(90, 262), width: 900, height: 330, ...card, ...up(45.12), padding: '34px 44px'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
          <div style={{fontSize: 172, fontWeight: 800, color: ORT, lineHeight: 0.9, height: 146, ...LAT, transform: `scale(${F < s(46.1) ? 0.85 : 0.85 + 0.15 * pop(F, 46.1, 9)})`}}>7</div>
          <div style={{fontSize: 80, fontWeight: 800, color: INK, lineHeight: 1.12, whiteSpace: 'nowrap', paddingTop: 14, ...LAT}}>दिवसांची ट्रायल</div>
        </div>
        <div style={{display: 'flex', gap: 15, marginTop: 22}}>
          {Array.from({length: 7}, (_, i) => { const p = pop(F, 46.25 + i * 0.13, 10); return <div key={i} style={{width: 103, height: 78, borderRadius: 20, background: '#F1EFE8', position: 'relative'}}><div style={{position: 'absolute', inset: 0, borderRadius: 20, background: GRN, transform: `scale(${F < s(46.25 + i * 0.13) ? 0 : p})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico size={52} color="#fff" sw={3.2} d={<path d="M5 12.5l4.6 4.6L19 7.5" />} /></div></div>; })}
        </div>
      </div>
      {/* comment, DM */}
      <div style={{...abs(90, 630), width: 640, height: 150, ...card, borderRadius: 75, ...up(45.42), display: 'flex', alignItems: 'center', padding: '0 24px 0 28px', gap: 22}}>
        <InstagramLogo size={92} />
        <div style={{flex: 1, fontSize: 76, fontWeight: 800, color: INK, lineHeight: 1, paddingTop: 14, whiteSpace: 'nowrap'}}>{F < s(48.78) ? <span style={{color: '#A8A396', fontWeight: 600, fontSize: 56}}>कमेंट करा</span> : typed(F, 48.75, 0.45, 'डेमो')}{!sent && F >= s(48.78) && <span style={{opacity: (F >> 3) % 2, fontWeight: 300, color: ORT}}>|</span>}</div>
        <div style={{width: 104, height: 104, borderRadius: 52, background: sent ? GRN : ORT, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${press})`}}>
          <Ico size={58} color="#fff" sw={sent ? 3 : 2.3} d={sent ? <path d="M5 12.5l4.6 4.6L19 7.5" /> : <path d="M12 19V5M5.5 11.5L12 5l6.5 6.5" />} />
        </div>
      </div>
      <div style={{...abs(760, 630), width: 230, height: 150, borderRadius: 75, background: INK, opacity: Math.min(1, dm * 2), transform: `scale(${dm})`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, boxShadow: '0 24px 50px rgba(90,30,0,0.30)'}}>
        <Ico size={66} color="#fff" sw={2} d={<path d="M21 3L10.5 13.5M21 3l-6.8 18-3.7-7.5L3 9.8z" />} /><div style={{fontSize: 66, fontWeight: 800, color: '#fff', lineHeight: 1, paddingTop: 12, ...LAT}}>DM</div>
      </div>
      {/* contact number */}
      <div style={{...abs(90, 822), width: 900, height: 290, ...card, background: INK, ...up(45.6), display: 'flex', alignItems: 'center', gap: 34, padding: '0 44px'}}>
        <div style={{position: 'relative', width: 150, height: 150, flexShrink: 0}}>
          {F > s(50.8) && <div style={{position: 'absolute', inset: -30 * ring, borderRadius: 110, border: '5px solid #25D366', opacity: 1 - ring}} />}
          <Logo src="whatsapp.svg" size={150} />
        </div>
        <div>
          <div style={{fontSize: 42, fontWeight: 600, color: '#CFCBC1', lineHeight: 1.1}}>कॉल किंवा व्हॉट्सॲप</div>
          <div style={{fontSize: 102, fontWeight: 800, color: '#fff', lineHeight: 1.16, letterSpacing: '-0.01em', paddingTop: 6, fontVariantNumeric: 'tabular-nums'}}>{PHONE}</div>
        </div>
      </div>
      {/* brand */}
      <div style={{...abs(0, 1160), width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20, ...up(45.85)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 26}}><DeskIcon size={118} /><Word size={104} color="#fff" desk={INK} /></div>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}><Mark size={34} color="#fff" /><div style={{...BRAND, fontSize: 32, fontWeight: 600, color: '#fff'}}>Outgrid Labs</div></div>
      </div>
    </AbsoluteFill>
  );
};

const Reel = () => {
  const F = useCurrentFrame();
  return (
    <AbsoluteFill style={{fontFamily: 'Anek', overflow: 'hidden'}}>
      {/* the whole picture is its own layer, rebuilt every frame (key): otherwise headless Chrome can leave bits of the previous frame behind */}
      <AbsoluteFill key={F} style={{willChange: 'transform'}}>
      <Bg F={F} />
      <Hook F={F} />
      <Main F={F} />
      <Row F={F} />
      <Owner F={F} />
      <TruckPass F={F} />
      <Timer F={F} /><NoNet F={F} />
      <Cta F={F} />
      {themes(F).map(([th, clip]) => <AbsoluteFill key={th} style={{clipPath: clip}}><Header F={F} th={th} /><Captions F={F} th={th} /></AbsoluteFill>)}
      </AbsoluteFill>
      <Audio src={staticFile('vo.mp3')} />
    </AbsoluteFill>
  );
};
registerRoot(() => <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />);
