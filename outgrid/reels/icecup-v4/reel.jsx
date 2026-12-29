/*
 * icecup franchise reel v4: new VO + script (as v3), v1's vector/graphic design brought back ~20% lighter
 * (fewer elements, cards ~85-90% size, lighter shading), on v3's footage edit (whip/zoom transitions, light leaks).
 * public/footage.mp4 = hard link to ../icecup-franchise/public/footage.mp4 (gitignored proxy). Times are VO seconds.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, OffthreadVideo, Audio, Sequence, Img, useCurrentFrame, interpolate, spring, Easing, staticFile, delayRender, continueRender} from 'remotion';
import {CAPS} from './captions.js';

const FPS = 30;
const s = (t) => Math.round(t * FPS);
const TOTAL_S = 40.9;
const TOTAL = s(TOTAL_S);

/* ---------- fonts ---------- */
const fontHandle = delayRender('fonts', {timeoutInMilliseconds: 120000});
const FONTS = [['Poppins', 'fonts/Poppins-SemiBold.ttf', '600'], ['Poppins', 'fonts/Poppins-Bold.ttf', '700'], ['Poppins', 'fonts/Poppins-ExtraBold.ttf', '800'], ['Poppins', 'fonts/Poppins-Black.ttf', '900']];
const safety = setTimeout(() => continueRender(fontHandle), 30000);
Promise.all(FONTS.map(([n, f, w]) => new FontFace(n, `url(${staticFile(f)})`, {weight: w}).load().then((ff) => document.fonts.add(ff))))
  .then(() => { clearTimeout(safety); continueRender(fontHandle); })
  .catch(() => { clearTimeout(safety); continueRender(fontHandle); });

/* ---------- tokens ---------- */
const YEL = '#FFE11A';     // bright caption yellow
const LIME = '#9BE32F';    // icecup green (poster boxes)
const LIME_D = '#4E8F12';
const PINK = '#FF3E9A';
const INK = '#0E1210';
const WHITE = '#FFFFFF';
const FONT = 'Poppins, sans-serif';
const STROKE = (w = 6, c = 'rgba(0,0,0,0.92)') => ({WebkitTextStroke: `${w}px ${c}`, paintOrder: 'stroke fill'});
const SHADOW = '0 6px 18px rgba(0,0,0,0.45)';

/* ---------- motion helpers ---------- */
const io = (F, a, b, from = 0, to = 1, ease = Easing.out(Easing.exp)) => interpolate(F, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
const pop = (F, t, damping = 11, stiffness = 170) => spring({frame: F - s(t), fps: FPS, config: {damping, stiffness, mass: 0.7}});
const vis = (F, a, b = 1e9) => F >= s(a) && F < s(b);
const fadeOut = (F, b, d = 5) => io(F, s(b) - d, s(b), 1, 0, Easing.linear);
const up = (F, t, dy = 50) => ({opacity: io(F, s(t), s(t) + 8), transform: `translateY(${io(F, s(t), s(t) + 12, dy, 0)}px)`});
const bob = (F, sp = 14, amp = 8, ph = 0) => Math.sin(F / sp + ph) * amp;
const abs = (x, y, extra = {}) => ({position: 'absolute', left: x, top: y, ...extra});
const fmtIN = (n) => Math.round(n).toLocaleString('en-IN');

/* ---------- edit: timeline second -> source second (same as v3) ---------- */
// [key, timeline start, timeline end, source start, playback rate, zoom from, zoom to, focus-y%]
const CLIPS = [
  ['hook', 0.00, 6.68, 3.05, 0.55, 1.10, 1.18, 40],    // glowing icecup sign, slow-mo
  ['enter', 6.68, 7.90, 6.40, 1.50, 1.04, 1.16, 50],   // through the glass door ("चला, पाहूया")
  ['reveal', 7.90, 9.30, 15.10, 0.80, 1.16, 1.06, 50], // counter with icecup logo
  ['space', 9.30, 13.74, 8.30, 1.25, 1.03, 1.12, 50],  // seating, walls
  ['flavour', 13.74, 19.20, 16.70, 0.60, 1.02, 1.12, 52], // counter slow-mo
  ['invest', 19.20, 23.95, 22.40, 1.20, 1.04, 1.12, 50],  // entrance, decor walls
  ['support', 23.95, 28.32, 30.40, 1.00, 1.03, 1.12, 50], // behind the counter: freezers
  ['legal', 28.32, 31.20, 20.00, 0.80, 1.04, 1.12, 50],  // "Melt your worries" plant wall
  ['legal2', 31.20, 34.30, 13.60, 0.50, 1.03, 1.10, 50], // slow walk up to the counter
  ['back', 34.30, 36.10, 41.95, 0.80, 1.05, 1.12, 50],   // walking back into the shop
  ['cta', 36.10, TOTAL_S, 3.70, 0.40, 1.08, 1.20, 30],  // the sign again
];
const TRANS = [null, 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'whipR', 'zoom'];
const FootageClean = ({F}) => (
  <>
    <svg width="0" height="0" style={{position: 'absolute'}}>
      <defs>
        {CLIPS.map(([key], i) => {
          const from = s(CLIPS[i][1]), dur = s(CLIPS[i][2]) - from, lf = F - from;
          const tin = TRANS[i], tout = TRANS[i + 1];
          const a = tin && tin.startsWith('whip') ? io(lf, 0, 6, 1, 0, Easing.out(Easing.cubic)) : 0;
          const b = tout && tout.startsWith('whip') ? io(lf, dur - 5, dur, 0, 1, Easing.in(Easing.cubic)) : 0;
          const bx = 34 * Math.max(a, b);
          return <filter key={key} id={`hb-${key}`} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={`${bx.toFixed(2)} 0`} /></filter>;
        })}
      </defs>
    </svg>
    {CLIPS.map(([key, a, b, src, rate, z0, z1, fy], i) => {
      const from = s(a), dur = s(b) - s(a);
      if (F < from - 1 || F >= from + dur + 1) return null;
      const lf = F - from;
      const tin = TRANS[i], tout = TRANS[i + 1];
      const kIn = tin ? io(lf, 0, 6, 1, 0, Easing.out(Easing.cubic)) : 0;
      const kOut = tout ? io(lf, dur - 5, dur, 0, 1, Easing.in(Easing.cubic)) : 0;
      // gentle push only (max ~4%) so the upscaled footage stays crisp
      const kb = interpolate(lf, [0, dur], [1 + (z0 - 1) * 0.3, 1 + (z1 - 1) * 0.3], {easing: Easing.inOut(Easing.sin)});
      let sc = kb, tx = 0, css = '';
      if (tin === 'zoom') { sc *= 1 + 0.16 * kIn; css += kIn > 0.01 ? `blur(${(10 * kIn).toFixed(2)}px) ` : ''; }
      if (tout === 'zoom') { sc *= 1 + 0.18 * kOut; css += kOut > 0.01 ? `blur(${(12 * kOut).toFixed(2)}px) ` : ''; }
      const whipIn = tin && tin.startsWith('whip'), whipOut = tout && tout.startsWith('whip');
      if (whipIn) { tx += (tin === 'whipL' ? 1 : -1) * 150 * kIn; sc *= 1 + 0.45 * kIn; }
      if (whipOut) { tx += (tout === 'whipL' ? -1 : 1) * 150 * kOut; sc *= 1 + 0.45 * kOut; }
      const useHB = (whipIn && kIn > 0.01) || (whipOut && kOut > 0.01);
      if (useHB) css += `url(#hb-${key}) `;
      return (
        <Sequence key={key} from={from} durationInFrames={dur} layout="none">
          <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
            <AbsoluteFill style={{transform: `translateX(${tx}px) scale(${sc})`, transformOrigin: `50% ${fy}%`, filter: css.trim() || undefined}}>
              <OffthreadVideo src={staticFile('footage.mp4')} startFrom={Math.round(src * FPS)} playbackRate={rate} muted style={{width: 1080, height: 1920}} />
            </AbsoluteFill>
          </AbsoluteFill>
        </Sequence>
      );
    })}
  </>
);

/* warm light leak that drifts across on each cut */
const LightLeak = ({F}) => {
  let o = 0, x = 0, warm = 0;
  CLIPS.slice(1).forEach(([, a], i) => { const d = F - s(a); if (d >= -4 && d < 12) { const k = d < 0 ? (d + 4) / 4 : 1 - d / 12; if (k > o) { o = k; x = d; warm = i % 2; } } });
  if (o <= 0) return null;
  const cx = warm ? 20 + x * 4 : 80 - x * 4;
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.55 * o, background: `radial-gradient(ellipse 70% 55% at ${cx}% 40%, ${warm ? 'rgba(255,170,70,0.9)' : 'rgba(255,214,120,0.85)'} 0%, rgba(255,120,60,0.25) 45%, rgba(0,0,0,0) 75%)`}} />;
};


/* light sweep across the frame (the "clean" moment) */
const Shine = ({F, t, d = 0.7}) => {
  if (!vis(F, t, t + d)) return null;
  const x = io(F, s(t), s(t + d), -900, 1500, Easing.inOut(Easing.cubic));
  return <AbsoluteFill style={{overflow: 'hidden', mixBlendMode: 'screen', pointerEvents: 'none'}}>
    <div style={{...abs(x, -400), width: 260, height: 2800, transform: 'rotate(18deg)', background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0))'}} />
  </AbsoluteFill>;
};

/* light shading so overlays + captions read (lighter than v1) */
const Shade = () => <>
  <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.3) 0%, rgba(0,0,0,0.12) 30%, rgba(0,0,0,0) 50%)'}} />
  <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0.25) 22%, rgba(0,0,0,0) 38%)'}} />
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.3) 100%)'}} />
</>;

/* ---------- vectors ---------- */
const Sparkle = ({x, y, size = 40, F, t, color = '#fff', ph = 0}) => {
  if (F < s(t)) return null;
  const k = pop(F, t, 9);
  const tw = 0.75 + 0.25 * Math.sin(F / 5 + ph);
  return <svg viewBox="-10 -10 20 20" width={size} height={size} style={{...abs(x - size / 2, y - size / 2), transform: `scale(${k * tw}) rotate(${F * 1.5 + ph * 40}deg)`, filter: `drop-shadow(0 0 8px ${color})`}}>
    <path d="M0-10 C1 -2 2 -1 10 0 C2 1 1 2 0 10 C-1 2 -2 1 -10 0 C-2 -1 -1 -2 0 -10Z" fill={color} />
  </svg>;
};

const Cone = ({size = 320}) => (
  <svg viewBox="0 0 300 470" width={size} height={size * 470 / 300}>
    <defs>
      <linearGradient id="cone" x1="0" x2="1"><stop offset="0" stopColor="#F2B266" /><stop offset="0.55" stopColor="#D98A3A" /><stop offset="1" stopColor="#B56A24" /></linearGradient>
      <radialGradient id="pinkS" cx="0.38" cy="0.32" r="0.75"><stop offset="0" stopColor="#FFB3D3" /><stop offset="0.55" stopColor="#FF6FA8" /><stop offset="1" stopColor="#E0397E" /></radialGradient>
      <radialGradient id="mangoS" cx="0.38" cy="0.3" r="0.75"><stop offset="0" stopColor="#FFF0A0" /><stop offset="0.55" stopColor="#FFC93A" /><stop offset="1" stopColor="#F29A12" /></radialGradient>
      <radialGradient id="chocS" cx="0.38" cy="0.3" r="0.75"><stop offset="0" stopColor="#A9714A" /><stop offset="0.6" stopColor="#6E3F22" /><stop offset="1" stopColor="#4A2812" /></radialGradient>
      <clipPath id="coneClip"><path d="M58 258 L242 258 L158 462 Q150 474 142 462 Z" /></clipPath>
    </defs>
    {/* cone */}
    <path d="M58 258 L242 258 L158 462 Q150 474 142 462 Z" fill="url(#cone)" />
    <g clipPath="url(#coneClip)" stroke="#9C5A1C" strokeWidth="5" opacity="0.55">
      {[...Array(9)].map((_, i) => <line key={'a' + i} x1={20 + i * 34} y1={250} x2={-80 + i * 34} y2={470} />)}
      {[...Array(9)].map((_, i) => <line key={'b' + i} x1={-20 + i * 34} y1={250} x2={80 + i * 34} y2={470} />)}
    </g>
    <path d="M50 252 Q150 284 250 252 L246 270 Q150 300 54 270 Z" fill="#C97B30" />
    {/* bottom scoop (strawberry) */}
    <path d="M44 252 C30 196 74 150 150 150 C226 150 270 196 256 252 C248 270 236 262 230 276 C222 294 206 282 200 266 C190 252 176 286 160 282 C146 278 148 258 132 262 C116 266 118 292 100 288 C84 284 92 262 76 262 C62 262 52 270 44 252Z" fill="url(#pinkS)" />
    <ellipse cx="104" cy="190" rx="34" ry="16" fill="#fff" opacity="0.35" transform="rotate(-20 104 190)" />
    {/* middle scoop (mango) */}
    <path d="M62 168 C52 116 96 78 150 78 C206 78 250 116 238 168 C232 186 222 176 214 190 C206 204 192 196 186 184 C176 170 166 198 150 194 C136 190 138 172 122 176 C108 180 106 198 92 194 C78 190 84 172 62 168Z" fill="url(#mangoS)" />
    <ellipse cx="110" cy="112" rx="30" ry="13" fill="#fff" opacity="0.45" transform="rotate(-22 110 112)" />
    {/* top scoop (chocolate) */}
    <path d="M86 92 C80 50 112 22 150 22 C190 22 222 50 214 92 C208 106 198 98 190 108 C182 118 172 108 168 100 C160 88 152 110 140 106 C128 102 130 90 118 94 C106 98 100 108 86 92Z" fill="url(#chocS)" />
    <ellipse cx="124" cy="46" rx="20" ry="9" fill="#fff" opacity="0.3" transform="rotate(-22 124 46)" />
    {/* sprinkles */}
    {[[118, 64, 30, '#FF3E9A'], [160, 50, -20, '#9BE32F'], [184, 76, 60, '#FFE11A'], [140, 80, -50, '#3DB8FF'], [196, 56, 10, '#fff']].map(([x, y, r, c], i) =>
      <rect key={i} x={x - 9} y={y - 3.5} width="18" height="7" rx="3.5" fill={c} transform={`rotate(${r} ${x} ${y})`} />)}
    {/* cherry */}
    <path d="M160 14 Q170 -10 196 -4" stroke="#3B7D17" strokeWidth="4" fill="none" />
    <circle cx="156" cy="20" r="17" fill="#E3172F" /><circle cx="150" cy="14" r="5" fill="#fff" opacity="0.6" />
  </svg>
);

const Strawberry = () => (
  <svg viewBox="0 0 100 100" width="100%" height="100%">
    <path d="M50 92 C22 80 10 52 18 36 C26 22 44 26 50 30 C56 26 74 22 82 36 C90 52 78 80 50 92Z" fill="#F0263F" />
    <path d="M50 92 C34 84 22 64 22 48" stroke="#C0102A" strokeWidth="3" fill="none" opacity="0.5" />
    {[[34, 46], [50, 44], [66, 46], [42, 60], [58, 60], [50, 74], [30, 58], [70, 58], [40, 76], [60, 76]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx="2.4" ry="3.4" fill="#FFE27A" />)}
    <path d="M50 32 L36 18 L46 24 L50 10 L54 24 L64 18Z" fill="#3FA62A" /><path d="M30 30 Q40 30 50 32 Q60 30 70 30 Q60 38 50 34 Q40 38 30 30Z" fill="#2E8C1E" />
    <ellipse cx="34" cy="44" rx="6" ry="10" fill="#fff" opacity="0.25" transform="rotate(-25 34 44)" />
  </svg>
);
const Mango = () => (
  <svg viewBox="0 0 100 100" width="100%" height="100%">
    <defs><radialGradient id="mg" cx="0.35" cy="0.35" r="0.8"><stop offset="0" stopColor="#FFE36B" /><stop offset="0.6" stopColor="#FFB020" /><stop offset="1" stopColor="#F07A12" /></radialGradient></defs>
    <path d="M30 26 C52 10 88 22 88 52 C88 80 62 94 42 88 C20 82 12 62 18 46 C22 36 26 30 30 26Z" fill="url(#mg)" />
    <path d="M30 26 C34 18 40 14 44 12" stroke="#5A3A12" strokeWidth="4" fill="none" strokeLinecap="round" />
    <path d="M44 14 C56 2 74 6 80 14 C66 20 52 20 44 14Z" fill="#3FA62A" />
    <ellipse cx="38" cy="40" rx="7" ry="12" fill="#fff" opacity="0.35" transform="rotate(30 38 40)" />
  </svg>
);
const DryFruit = () => (
  <svg viewBox="0 0 100 100" width="100%" height="100%">
    <defs><linearGradient id="alm" x1="0" x2="1"><stop offset="0" stopColor="#D08A4E" /><stop offset="1" stopColor="#8F4E1E" /></linearGradient></defs>
    <path d="M36 86 C14 70 14 34 40 12 C56 30 62 66 36 86Z" fill="url(#alm)" />
    {[30, 42, 54, 66].map((y) => <path key={y} d={`M${28 + (y - 30) * 0.05} ${y} Q38 ${y - 4} ${46 - (y - 30) * 0.12} ${y - 2}`} stroke="#6E3812" strokeWidth="2" fill="none" opacity="0.6" />)}
    <path d="M62 84 C46 84 44 64 54 54 C60 48 70 50 70 58 C70 64 62 64 62 70 C62 76 76 76 84 70 C86 80 76 86 62 84Z" fill="#F3D9A4" stroke="#C9A468" strokeWidth="2" />
    <ellipse cx="70" cy="30" rx="15" ry="11" fill="#7DBF3A" /><ellipse cx="70" cy="30" rx="9" ry="6" fill="#A9DC5E" />
  </svg>
);
const Choco = () => (
  <svg viewBox="0 0 100 100" width="100%" height="100%">
    <g transform="rotate(-14 50 50)">
      <rect x="22" y="14" width="56" height="74" rx="6" fill="#5A2E14" />
      {[0, 1].map((c) => [0, 1, 2].map((r) => <g key={`${c}${r}`}><rect x={27 + c * 25} y={19 + r * 21} width="21" height="17" rx="3" fill="#7A4220" /><rect x={29 + c * 25} y={21 + r * 21} width="17" height="4" rx="2" fill="#9C5E34" opacity="0.8" /></g>))}
      <path d="M22 58 L78 50 L78 88 Q78 94 72 94 L28 94 Q22 94 22 88Z" fill="#D7DCE3" /><path d="M22 58 L78 50 L78 60 L22 68Z" fill="#B5BCC7" />
      <rect x="22" y="70" width="56" height="12" fill={PINK} />
    </g>
  </svg>
);

const Ico = ({d, size = 64, color = INK, sw = 2}) => (
  <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round">{d}</svg>
);
const IC = {
  roller: <><rect x="3" y="3" width="15" height="6" rx="1.5" /><path d="M18 6h2.5v5.5H11v3" /><rect x="9.5" y="14.5" width="3" height="7" rx="1" /></>,
  gear: <><circle cx="12" cy="12" r="3.2" /><path d="M12 2.5v2.6M12 18.9v2.6M21.5 12h-2.6M5.1 12H2.5M18.7 5.3l-1.8 1.8M7.1 16.9l-1.8 1.8M18.7 18.7l-1.8-1.8M7.1 7.1L5.3 5.3" /><circle cx="12" cy="12" r="6.6" /></>,
  fridge: <><rect x="3" y="8" width="18" height="12" rx="2" /><path d="M3 12h18M7 16h3" /><path d="M5 8l2-3h10l2 3" /></>,
  mega: <><path d="M3 10v4a1 1 0 0 0 1 1h3l8 5V4L7 9H4a1 1 0 0 0-1 1z" /><path d="M7 15l1.5 5" /><path d="M18.5 9a4 4 0 0 1 0 6M20.5 6.5a7.5 7.5 0 0 1 0 11" /></>,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
  user: <><circle cx="12" cy="7.5" r="3.6" /><path d="M5 21c0-4.2 3.2-7 7-7s7 2.8 7 7" /></>,
  phone: <path d="M5 3.5h3.2l1.6 4.4-2.2 1.5a11 11 0 0 0 7 7l1.5-2.2 4.4 1.6V19a2 2 0 0 1-2 2A17 17 0 0 1 3 5.5a2 2 0 0 1 2-2z" />,
  doc: <><path d="M6 2.5h8l4.5 4.5v14.5H6z" /><path d="M14 2.5V7h4.5" /></>,
  shield: <><path d="M12 2.5l8 3v6c0 5-3.4 8.8-8 10-4.6-1.2-8-5-8-10v-6z" /><path d="M8.5 12l2.5 2.5 4.5-5" /></>,
  store: <><path d="M3.5 9.5L5 4h14l1.5 5.5" /><path d="M3.5 9.5h17v1a2.8 2.8 0 0 1-5.6 0 2.8 2.8 0 0 1-5.8 0 2.8 2.8 0 0 1-5.6 0z" /><path d="M5 13v7.5h14V13" /><path d="M10 20.5v-5h4v5" /></>,
  tag: <><path d="M3 12.5V4h8.5L21 13.5 12.5 22z" /><circle cx="7.5" cy="8.5" r="1.6" /></>,
  bill: <><path d="M7 9V3h10v6" /><rect x="3.5" y="9" width="17" height="8.5" rx="2" /><path d="M8 13h8" /><path d="M8 17.5v3.5h8v-3.5" /></>,
  arrows: <><path d="M3 12h7M7 8l4 4-4 4" /><path d="M21 12h-7M17 8l-4 4 4 4" /></>,
};

/* ---------- small UI pieces ---------- */
const Pill = ({children, bg = LIME, color = INK, size = 44, style = {}}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: 14, background: bg, color, fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1, padding: `${size * 0.34}px ${size * 0.6}px ${size * 0.26}px`, borderRadius: 999, whiteSpace: 'nowrap', boxShadow: '0 12px 30px rgba(0,0,0,0.35)', ...style}}>{children}</div>
);
const Card = ({children, style = {}}) => (
  <div style={{background: 'rgba(255,255,255,0.97)', borderRadius: 40, boxShadow: '0 30px 70px rgba(0,0,0,0.45), 0 0 0 2px rgba(255,255,255,0.6) inset', fontFamily: FONT, color: INK, ...style}}>{children}</div>
);
const T = ({size = 60, w = 800, color = WHITE, stroke = 0, style = {}, children}) => (
  <div style={{fontFamily: FONT, fontSize: size, fontWeight: w, color, lineHeight: 1.12, whiteSpace: 'nowrap', letterSpacing: '-0.01em', textShadow: stroke ? SHADOW : undefined, ...(stroke ? STROKE(stroke) : {}), ...style}}>{children}</div>
);
const Center = ({y, children, style = {}}) => <div style={{...abs(0, y), width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>{children}</div>;

/* ---------- scenes (overlays) — v4: the v1 design language, ~20% lighter ---------- */
const Hook = ({F}) => {
  if (!vis(F, 0, 6.68)) return null;
  const o = fadeOut(F, 6.68, 4);
  const k0 = Math.max(0.85, pop(F, 0, 10, 220));
  const k1 = pop(F, 1.98, 9, 200);
  const k2 = pop(F, 3.6, 9);
  const swap = io(F, s(4.72), s(4.98), 0, 1, Easing.inOut(Easing.cubic));
  const k3 = pop(F, 4.85, 10);
  const k4 = pop(F, 5.9, 9);
  const punch = 1 + 0.06 * Math.max(0, 1 - Math.abs(F - s(2.04)) / 5);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.55) 30%, rgba(0,0,0,0) 58%)'}} />
      <Center y={870}>
        <Pill size={34} bg="rgba(0,0,0,0.4)" color={WHITE} style={{border: '2px solid rgba(255,255,255,0.35)', boxShadow: 'none'}}>
          <span style={{width: 14, height: 14, borderRadius: 7, background: LIME, boxShadow: `0 0 14px ${LIME}`}} /> फ्रँचायझी संधी
        </Pill>
      </Center>
      {/* part 1: profit */}
      <div style={{opacity: 1 - swap, transform: `translateY(${-40 * swap}px)`}}>
        <Center y={945}><div style={{transform: `scale(${k0})`}}><T size={64} w={700} stroke={5}>हे छोटंसं आईस्क्रीम शॉप</T></div></Center>
        <Center y={1035}>
          <div style={{transform: `scale(${(0.4 + 0.6 * k1) * punch}) rotate(${-3 * k1}deg)`, opacity: Math.min(1, k1 * 2)}}>
            <T size={156} w={900} color={YEL} stroke={9} style={{letterSpacing: '-0.035em', textShadow: '0 10px 0 rgba(0,0,0,0.35), 0 0 60px rgba(255,225,26,0.35)'}}>₹50–60 हजार</T>
          </div>
        </Center>
        <Center y={1245}>
          <div style={{transform: `scale(${0.5 + 0.5 * k2}) rotate(${-2 * k2}deg)`, opacity: Math.min(1, k2 * 2)}}>
            <Pill size={72} bg={LIME} style={{fontWeight: 800, padding: '26px 48px 18px', boxShadow: '0 14px 0 #3E7A0E, 0 22px 46px rgba(0,0,0,0.5)'}}>महिन्याला नफा!</Pill>
          </div>
        </Center>
      </div>
      {/* part 2: question */}
      {F >= s(4.72) && <div style={{opacity: swap}}>
        <Center y={990}><div style={{transform: `scale(${0.6 + 0.4 * k3})`, opacity: Math.min(1, k3 * 2)}}><T size={96} w={800} stroke={7}>आत नेमका सेटअप</T></div></Center>
        <Center y={1140}>
          <div style={{transform: `scale(${0.5 + 0.5 * k4}) rotate(${-2 * k4}deg)`, opacity: Math.min(1, k4 * 2)}}>
            <Pill size={80} bg={YEL} style={{fontWeight: 800, padding: '28px 52px 20px', boxShadow: '0 14px 0 #B39A00, 0 22px 46px rgba(0,0,0,0.5)'}}>कसा असतो?</Pill>
          </div>
        </Center>
      </div>}
      <div style={{...abs(840, 1400 + bob(F, 12, 10)), transform: `rotate(${14 + bob(F, 20, 3)}deg) scale(${Math.max(0.8, pop(F, 0, 10))})`, transformOrigin: '50% 80%', filter: 'drop-shadow(0 26px 30px rgba(0,0,0,0.5))'}}><Cone size={180} /></div>
      <Sparkle F={F} t={2.05} x={110} y={1070} size={50} color={YEL} />
      <Sparkle F={F} t={2.15} x={970} y={1040} size={38} color="#fff" ph={2} />
      <Sparkle F={F} t={5.95} x={150} y={1290} size={42} color="#fff" ph={1} />
    </AbsoluteFill>
  );
};

const Enter = ({F}) => {
  if (!vis(F, 6.68, 7.9)) return null;
  const o = fadeOut(F, 7.9, 4);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={600}>
        {[0, 1, 2].map((i) => {
          const ph = ((F - s(6.7)) / 16 - i * 0.33) % 1;
          const p = ph < 0 ? 0 : ph;
          return <div key={i} style={{opacity: io(F, s(6.7), s(6.85)) * Math.sin(p * Math.PI), transform: `translateY(${-p * 110}px) scale(${1 - p * 0.3})`, marginTop: i ? -64 : 0}}>
            <svg viewBox="0 0 60 30" width={150} height={75}><path d="M6 26 L30 6 L54 26" stroke={YEL} strokeWidth="8" fill="none" strokeLinecap="round" strokeLinejoin="round" style={{filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.5))'}} /></svg>
          </div>;
        })}
      </Center>
    </AbsoluteFill>
  );
};

const Reveal = ({F}) => {
  if (!vis(F, 7.9, 9.3)) return null;
  const o = fadeOut(F, 9.3, 4);
  const k = pop(F, 8.0, 10);
  const ring = ((F - s(8.05)) % 30) / 30;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={240}>
        <div style={{position: 'relative', width: 340, height: 340, transform: `scale(${k}) rotate(${(1 - k) * -40}deg)`}}>
          <div style={{...abs(-16, -16), width: 372, height: 372, borderRadius: '50%', border: `6px solid ${LIME}`, opacity: 1 - ring, transform: `scale(${1 + ring * 0.25})`}} />
          <div style={{...abs(0, 0), width: 340, height: 340, borderRadius: '50%', background: LIME, boxShadow: '0 0 50px rgba(155,227,47,0.55), 0 26px 50px rgba(0,0,0,0.5)'}} />
          <Img src={staticFile('cup.png')} style={{...abs(12, 12), width: 316, height: 316, borderRadius: '50%', objectFit: 'cover'}} />
        </div>
        <div style={{marginTop: 28, ...up(F, 8.3)}}><Pill size={34} bg={INK} color={WHITE} style={{letterSpacing: '0.08em', border: `3px solid ${LIME}`}}>THE TASTE OF NATURE</Pill></div>
      </Center>
      <Sparkle F={F} t={8.05} x={330} y={260} size={48} color={YEL} />
      <Sparkle F={F} t={8.15} x={760} y={540} size={36} color="#fff" ph={2} />
    </AbsoluteFill>
  );
};

const Space = ({F}) => {
  if (!vis(F, 9.3, 13.74)) return null;
  const o = fadeOut(F, 13.74, 5);
  const k = pop(F, 9.32, 12);
  const draw = io(F, s(9.45), s(10.9), 0, 1, Easing.inOut(Easing.cubic));
  const dim = io(F, s(10.0), s(11.2), 0, 1, Easing.out(Easing.cubic));
  const area = Math.round(io(F, s(9.5), s(10.3), 0, 200, Easing.out(Easing.cubic)));
  const area2 = Math.round(io(F, s(9.9), s(10.8), 0, 250, Easing.out(Easing.cubic)));
  const kc = pop(F, 12.3, 11);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={200}>
        <div style={{transform: `scale(${0.88 * (0.7 + 0.3 * k)}) translateY(${(1 - k) * 80}px)`, opacity: Math.min(1, k * 2)}}>
          <Card style={{width: 740, padding: '28px 34px 24px'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
              <svg viewBox="0 0 260 220" width={290} height={245}>
                <defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#DDE7F2" strokeWidth="1.5" /></pattern></defs>
                <rect x="0" y="0" width="260" height="220" rx="16" fill="#F3F8FD" /><rect x="0" y="0" width="260" height="220" rx="16" fill="url(#grid)" />
                <path d="M40 50 H230 V200 H40 Z" fill="none" stroke={INK} strokeWidth="9" strokeLinejoin="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - draw} />
                <g opacity={draw}><rect x="100" y="194" width="56" height="12" fill="#F3F8FD" /><path d="M100 200 A56 56 0 0 1 156 146" stroke="#8aa0b6" strokeWidth="3" fill="none" strokeDasharray="6 5" /></g>
                <g opacity={io(F, s(10.4), s(10.8))}>
                  <path d="M150 62 H218 V130 H200 V80 H150Z" fill={LIME} stroke={LIME_D} strokeWidth="3" />
                  <rect x="52" y="62" width="22" height="110" rx="6" fill="#7FB6A0" />
                  {[80, 110, 140].map((y) => <circle key={y} cx="92" cy={y} r="9" fill="#fff" stroke="#9aa" strokeWidth="2.5" />)}
                </g>
                <g opacity={dim} stroke={PINK} strokeWidth="3.5" fill={PINK}>
                  <line x1="40" y1="28" x2="230" y2="28" /><path d="M40 28 l10 -6 v12z M230 28 l-10 -6 v12z" />
                  <line x1="248" y1="50" x2="248" y2="200" /><path d="M248 50 l-6 10 h12z M248 200 l-6 -10 h12z" />
                </g>
              </svg>
              <div>
                <T size={32} w={600} color="#5d6b63" style={{marginBottom: 6}}>शॉपची जागा</T>
                <T size={86} w={900} color={INK} style={{letterSpacing: '-0.04em', lineHeight: 1}}>{area}–{area2}</T>
                <T size={44} w={800} color={LIME_D} style={{marginTop: 4}}>स्क्वेअर फूट</T>
              </div>
            </div>
          </Card>
        </div>
      </Center>
      {F >= s(12.3) && <div style={{...abs(110, 780), transform: `translateX(${(1 - kc) * -260}px)`, opacity: Math.min(1, kc * 2)}}>
        <Pill size={46} bg={WHITE} color={INK}><span style={{display: 'inline-flex', width: 52, height: 52, borderRadius: 26, background: LIME, alignItems: 'center', justifyContent: 'center', marginTop: -9}}><Ico d={IC.check} size={36} sw={3.2} /></span>मॉडर्न इंटिरिअर</Pill>
      </div>}
      <Sparkle F={F} t={12.35} x={880} y={860} size={52} color="#fff" />
      <Sparkle F={F} t={12.5} x={960} y={1040} size={36} color={YEL} ph={2} />
    </AbsoluteFill>
  );
};

const Flavour = ({F}) => {
  if (!vis(F, 13.74, 19.2)) return null;
  const o = fadeOut(F, 19.2, 5);
  const k = pop(F, 14.0, 10);
  const n = Math.round(io(F, s(14.05), s(14.85), 1, 27, Easing.out(Easing.cubic)));
  const items = [[15.15, 'फ्रूट', <Strawberry key="s" />, '#FFE3EA'], [15.65, 'ड्रायफ्रूट', <DryFruit key="d" />, '#F6E9D8'], [16.6, 'चॉकलेट', <Choco key="c" />, '#EEE4DD']];
  const kt = pop(F, 17.45, 7, 120);
  const swing = F >= s(17.45) ? Math.sin((F - s(17.45)) / 6) * 14 * Math.exp(-(F - s(17.45)) / 30) : 0;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{...abs(80, 210), display: 'flex', alignItems: 'center', gap: 22, transform: `scale(${0.88 * k})`, transformOrigin: '0% 50%'}}>
        <div style={{width: 210, height: 210, borderRadius: '50%', background: YEL, border: `8px solid ${WHITE}`, boxShadow: '0 20px 50px rgba(0,0,0,0.45)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${-8 + Math.sin(F / 10) * 3}deg)`}}>
          <T size={128} w={900} color={INK} style={{letterSpacing: '-0.05em', marginTop: 12}}>{n}</T>
        </div>
        <div><T size={58} w={800} stroke={6}>नॅचरल</T><T size={58} w={800} color={YEL} stroke={6}>फ्लेवर्स</T></div>
      </div>
      <div style={{...abs(40, 500), width: 1000, display: 'flex', justifyContent: 'center', gap: 26}}>
        {items.map(([t, label, icon, bg], i) => {
          const kk = pop(F, t, 9);
          return <div key={label} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `translateY(${(1 - kk) * 120 + bob(F, 16, 6, i)}px) scale(${0.5 + 0.5 * kk}) rotate(${(i % 2 ? 5 : -5)}deg)`}}>
            <div style={{width: 176, height: 176, borderRadius: 40, background: bg, border: `6px solid ${WHITE}`, boxShadow: '0 18px 40px rgba(0,0,0,0.4)', padding: 24, boxSizing: 'border-box'}}>{icon}</div>
            <div style={{marginTop: 12}}><Pill size={32} bg={WHITE} color={INK} style={{padding: '11px 20px 7px'}}>{label}</Pill></div>
          </div>;
        })}
      </div>
      {F >= s(17.45) && (
        <div style={{...abs(640, 830), width: 420, height: 360, transformOrigin: '210px 0px', transform: `rotate(${swing - 6}deg) scale(${0.82 * (0.4 + 0.6 * kt)})`, opacity: Math.min(1, kt * 2.5)}}>
          <svg viewBox="0 0 420 360" width={420} height={360} style={{position: 'absolute', filter: 'drop-shadow(0 24px 30px rgba(0,0,0,0.5))'}}>
            <path d="M210 0 L180 110 M210 0 L240 110" stroke="#fff" strokeWidth="5" />
            <path d="M120 120 L300 120 Q330 120 340 145 L400 230 Q410 248 395 262 L320 345 Q308 358 290 358 L130 358 Q112 358 100 345 L25 262 Q10 248 20 230 L80 145 Q90 120 120 120Z" fill={LIME} stroke="#fff" strokeWidth="8" />
            <circle cx="210" cy="150" r="14" fill="#fff" stroke={LIME_D} strokeWidth="5" />
          </svg>
          <div style={{...abs(0, 178), width: 420, textAlign: 'center'}}>
            <T size={118} w={900} color={INK} style={{letterSpacing: '-0.04em', lineHeight: 0.95}}>₹60</T>
            <T size={36} w={800} color={INK}>पासून</T>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* NEW: investment (₹7 lakh setup + ₹2.5 lakh franchise fee) */
const Invest = ({F}) => {
  if (!vis(F, 19.2, 23.95)) return null;
  const o = fadeOut(F, 23.95, 5);
  const k = pop(F, 19.25, 12);
  const rows = [[19.8, 'शॉप सेटअप', 7, IC.store, '#E4FBF3'], [21.85, 'फ्रँचायझी फी', 2.5, IC.tag, '#FFF4C7']];
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={230}>
        <div style={{transform: `scale(${0.9 * (0.7 + 0.3 * k)}) translateY(${(1 - k) * 80}px)`, opacity: Math.min(1, k * 2)}}>
          <Card style={{width: 760, padding: '30px 36px 32px'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 10}}>
              <div style={{width: 14, height: 14, borderRadius: 7, background: LIME}} />
              <T size={36} w={700} color="#5d6b63">गुंतवणूक</T>
            </div>
            {rows.map(([t, label, val, d, bg], i) => {
              const kk = pop(F, t, 10);
              const v = io(F, s(t), s(t) + 18, 0, val, Easing.out(Easing.cubic));
              return <div key={label} style={{display: 'flex', alignItems: 'center', gap: 24, padding: '20px 0', borderTop: i ? '3px dashed #E2E8E5' : 'none', opacity: F < s(t) ? 0.18 : 1}}>
                <div style={{width: 104, height: 104, borderRadius: 30, background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${F < s(t) ? 0.8 : 0.8 + 0.2 * kk})`}}><Ico d={d} size={62} sw={1.9} /></div>
                <T size={50} w={800} color={INK} style={{flex: 1}}>{label}</T>
                <div style={{transform: `scale(${F < s(t) ? 1 : 0.7 + 0.3 * kk})`, transformOrigin: '100% 50%', textAlign: 'right'}}>
                  <T size={76} w={900} color={INK} style={{letterSpacing: '-0.03em', lineHeight: 1}}>₹{F < s(t) ? '—' : (val % 1 ? v.toFixed(1) : Math.round(v))}</T>
                  <T size={30} w={700} color={LIME_D}>लाख</T>
                </div>
              </div>;
            })}
          </Card>
        </div>
      </Center>
      <Sparkle F={F} t={19.9} x={950} y={330} size={40} color={YEL} />
      <Sparkle F={F} t={21.95} x={120} y={640} size={40} color="#fff" ph={2} />
    </AbsoluteFill>
  );
};

const Support = ({F}) => {
  if (!vis(F, 23.95, 28.32)) return null;
  const o = fadeOut(F, 28.32, 5);
  const tiles = [[24.0, 'इंटिरिअर', IC.roller, '#FFE3EA'], [24.88, 'फ्रीज', IC.fridge, '#E4FBF3'], [25.45, 'बिलिंग मशीन', IC.bill, '#E2F1FF'], [26.5, 'मार्केटिंग', IC.mega, '#FFF4C7']];
  const ks = pop(F, 27.05, 8, 220);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{...abs(160, 220), width: 760, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 26}}>
        {tiles.map(([t, label, d, bg], i) => {
          const kk = pop(F, t, 10);
          const done = io(F, s(27.05) + i * 2, s(27.05) + i * 2 + 6);
          return <div key={label} style={{opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `scale(${0.4 + 0.6 * kk}) translateY(${(1 - kk) * 60}px)`}}>
            <Card style={{height: 210, borderRadius: 32, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 12, position: 'relative'}}>
              <div style={{width: 100, height: 100, borderRadius: 30, background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={d} size={62} sw={1.9} /></div>
              <T size={40} w={800} color={INK}>{label}</T>
              <div style={{...abs(290, 14), width: 50, height: 50, borderRadius: 25, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${done})`}}><Ico d={IC.check} size={32} sw={3.4} /></div>
            </Card>
          </div>;
        })}
      </div>
      {F >= s(27.05) && (
        <Center y={730}>
          <div style={{transform: `scale(${0.9 * (2.2 - 1.2 * ks)}) rotate(-4deg)`, opacity: io(F, s(27.05), s(27.05) + 4)}}>
            <div style={{background: YEL, border: `7px solid ${INK}`, borderRadius: 26, padding: '20px 42px 10px', boxShadow: `10px 12px 0 ${INK}`}}>
              <T size={72} w={900} color={INK}>कंपनीच करून देते</T>
            </div>
          </div>
        </Center>
      )}
    </AbsoluteFill>
  );
};

const Legal = ({F}) => {
  if (!vis(F, 28.32, 34.3)) return null;
  const o = fadeOut(F, 34.3, 5);
  const k = pop(F, 28.4, 12);
  const sign = io(F, s(29.3), s(30.1), 0, 1, Easing.inOut(Easing.cubic));
  const seal = pop(F, 29.95, 8, 220);
  const badges = [[30.5, 'GST', '#2F6BFF'], [31.25, 'FSSAI', '#18A058'], [32.35, 'शॉप अ‍ॅक्ट', '#F2780C']];
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{...abs(200, 200), transform: `translateY(${(1 - k) * 260}px) rotate(${-4 + (1 - k) * -8}deg) scale(0.86)`, transformOrigin: '0 0', opacity: Math.min(1, k * 2)}}>
        <Card style={{width: 560, padding: '38px 46px 34px', borderRadius: 30, position: 'relative'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            <div style={{width: 72, height: 72, borderRadius: 20, background: '#E4FBF3', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.doc} size={48} sw={2} /></div>
            <T size={44} w={800} color={INK}>फ्रँचायझी करार</T>
          </div>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 16, marginTop: 24}}>
            <T size={164} w={900} color={INK} style={{letterSpacing: '-0.05em', lineHeight: 0.9}}>3</T>
            <T size={62} w={800} color={LIME_D}>वर्षांचा</T>
          </div>
          {[440, 400, 320].map((w, i) => <div key={i} style={{width: w, height: 14, borderRadius: 7, background: '#E7ECEA', marginTop: i ? 16 : 24}} />)}
          <div style={{marginTop: 26}}>
            <svg viewBox="0 0 240 80" width={240} height={80}><path d="M8 58 C28 10 40 10 36 50 C34 70 54 30 70 28 C84 26 70 62 86 58 C104 54 112 20 128 24 C140 28 124 60 142 58 C164 56 176 34 200 40 C212 44 222 46 232 40" stroke="#1F3FBF" strokeWidth="5" fill="none" strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - sign} /></svg>
            <div style={{width: 240, height: 3, background: '#C9D1CD'}} />
          </div>
          {F >= s(29.95) && <div style={{...abs(380, 430), transform: `scale(${2 - seal}) rotate(${-14 + F * 0.4}deg)`, opacity: io(F, s(29.95), s(29.95) + 3)}}>
            <svg viewBox="0 0 160 160" width={140} height={140}>
              <path d={[...Array(24)].map((_, i) => { const a = (i / 24) * Math.PI * 2, r = i % 2 ? 70 : 80; return `${i ? 'L' : 'M'}${80 + Math.cos(a) * r} ${80 + Math.sin(a) * r}`; }).join(' ') + 'Z'} fill={LIME} />
              <circle cx="80" cy="80" r="54" fill="none" stroke="#fff" strokeWidth="5" strokeDasharray="6 6" />
              <path d="M56 82 l16 16 32 -34" stroke={INK} strokeWidth="11" fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>}
        </Card>
      </div>
      <div style={{...abs(60, 960), width: 960, display: 'flex', justifyContent: 'center', gap: 18}}>
        {badges.map(([t, title, c]) => { const kk = pop(F, t, 9); return (
          <div key={title} style={{opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `scale(${0.4 + 0.6 * kk}) translateY(${(1 - kk) * 80}px)`}}>
            <Card style={{display: 'flex', alignItems: 'center', gap: 12, padding: '14px 24px 12px 14px', borderRadius: 26}}>
              <div style={{width: 64, height: 64, borderRadius: 20, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.shield} size={44} color="#fff" sw={2.1} /></div>
              <T size={40} w={900} color={INK} style={{lineHeight: 1, marginTop: 4}}>{title}</T>
            </Card>
          </div>); })}
      </div>
    </AbsoluteFill>
  );
};

const Cta = ({F}) => {
  if (!vis(F, 34.38, TOTAL_S + 1)) return null;
  const k = pop(F, 34.4, 12);
  const kn = pop(F, 36.2, 9, 200);
  const kb = pop(F, 36.9, 10);
  const ring = ((F - s(34.5)) % 36) / 36;
  const press = F >= s(37.5) && F < s(37.75) ? 0.94 : 1;
  const nudge = F > s(38.4) ? 1 + 0.03 * Math.sin((F - s(38.4)) / 5) : 1;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `rgba(5,8,6,${io(F, s(34.4), s(35.0), 0, 0.3)})`}} />
      <Center y={470}>
        <div style={{transform: `scale(${0.88 * (0.6 + 0.4 * k) * nudge})`, opacity: Math.min(1, k * 2)}}>
          <Card style={{width: 860, padding: '42px 40px 38px', borderRadius: 46, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <div style={{position: 'relative', width: 136, height: 136}}>
              {[0, 0.5].map((d) => { const r = (ring + d) % 1; return <div key={d} style={{...abs(0, 0), width: 136, height: 136, borderRadius: 68, border: `5px solid ${LIME}`, transform: `scale(${1 + r * 0.7})`, opacity: 1 - r}} />; })}
              <div style={{...abs(0, 0), width: 136, height: 136, borderRadius: 68, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${F >= s(36.2) && F < s(36.9) ? Math.sin(F * 1.6) * 12 : 0}deg)`}}><Ico d={IC.phone} size={76} sw={2.2} /></div>
            </div>
            <T size={42} w={700} color="#56615b" style={{marginTop: 24}}>फ्रँचायझीसाठी संपर्क</T>
            <div style={{transform: `scale(${F < s(36.2) ? 1 : 1 + 0.12 * Math.sin(Math.min(1, kn) * Math.PI)})`, marginTop: 6}}>
              <T size={108} w={900} color={INK} style={{letterSpacing: '-0.02em'}}>97683 38976</T>
            </div>
            <div style={{marginTop: 24, transform: `scale(${(0.5 + 0.5 * kb) * press})`, opacity: F < s(36.9) ? 0 : 1}}>
              <Pill size={50} bg={INK} color={YEL} style={{padding: '24px 52px 16px', boxShadow: `0 10px 0 ${LIME_D}, 0 20px 40px rgba(0,0,0,0.35)`}}><Ico d={IC.phone} size={48} color={YEL} sw={2.4} /> आजच कॉल करा</Pill>
            </div>
          </Card>
        </div>
      </Center>
      <div style={{...abs(0, 1120), width: 1080, display: 'flex', justifyContent: 'center', gap: 16, ...up(F, 38.4)}}>
        {['सेटअप ₹7 लाख', 'फी ₹2.5 लाख', '27 फ्लेवर्स'].map((x, i) => <Pill key={x} size={32} bg={i ? 'rgba(255,255,255,0.95)' : LIME} color={INK} style={{padding: '14px 24px 10px'}}>{x}</Pill>)}
      </div>
      {vis(F, 37.1, 38.1) && <div style={{...abs(700 + io(F, s(37.1), s(37.5), 120, 0), 1000 + io(F, s(37.1), s(37.5), 160, 0)), opacity: io(F, s(37.1), s(37.25)) * io(F, s(37.9), s(38.1), 1, 0), transform: `scale(${press})`}}>
        <svg viewBox="0 0 24 24" width={120} height={120} style={{filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.5))'}}><path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V10l.5-.1a1.5 1.5 0 0 1 2.5 1l.4-.1a1.5 1.5 0 0 1 2.1 1.2l.3-.1a1.5 1.5 0 0 1 2 1.4V16c0 3-2 5.5-5.5 5.5h-1.2c-1.9 0-3.4-.8-4.5-2.4L5.6 15a1.6 1.6 0 0 1 2.4-2l1 1z" fill="#fff" stroke={INK} strokeWidth="1.3" strokeLinejoin="round" /></svg>
      </div>}
      <Sparkle F={F} t={36.25} x={110} y={600} size={44} color={YEL} />
    </AbsoluteFill>
  );
};

/* ---------- captions: Poppins, white + bright yellow, thin stroke ---------- */
const CAP_FROM = s(6.68);
const Captions = ({F}) => {
  const c = CAPS.find((x) => F >= Math.max(x.a, CAP_FROM) && F < x.b);
  if (!c) return null;
  const st = Math.max(c.a, CAP_FROM);
  const k = spring({frame: F - st, fps: FPS, config: {damping: 13, stiffness: 260, mass: 0.6}});
  const words = c.words.map((w) => ({...w, w: w.w.replace(/[.,!?]+$/g, '')}));
  const big = words.reduce((n, w) => n + w.w.length, 0) > 22 ? 60 : 68;
  return (
    <div style={{...abs(40, 1350), width: 1000, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', columnGap: 20, rowGap: 0, transform: `scale(${0.82 + 0.18 * k}) translateY(${(1 - k) * 24}px)`, opacity: Math.min(1, k * 2.5)}}>
      {words.map((w, i) => {
        const on = F >= w.t;
        const active = on && (i === words.length - 1 || F < words[i + 1].t);
        const kk = on ? spring({frame: F - w.t, fps: FPS, config: {damping: 10, stiffness: 300, mass: 0.5}}) : 0;
        return (
          <span key={i} style={{display: 'inline-block', fontFamily: FONT, fontWeight: 800, fontSize: big, lineHeight: 1.3, color: w.hi ? YEL : WHITE,
            ...STROKE(7, '#000'), textShadow: '0 5px 0 rgba(0,0,0,0.55), 0 8px 22px rgba(0,0,0,0.45)', transform: `scale(${active ? 1 + 0.08 * kk : 1}) translateY(${active ? -4 * kk : 0}px)`, opacity: on ? 1 : 0.92}}>{w.w}</span>
        );
      })}
    </div>
  );
};

/* progress bar */
const Progress = ({F}) => (
  <div style={{...abs(0, 0), width: 1080, height: 8, background: 'rgba(255,255,255,0.15)'}}>
    <div style={{width: `${(F / TOTAL) * 100}%`, height: 8, background: `linear-gradient(90deg, ${LIME}, ${YEL})`, boxShadow: `0 0 12px ${LIME}`}} />
  </div>
);

/* beat punch: a tiny camera bump on key words */
const PUNCH = [2.04, 8.63, 9.37, 14.11, 17.51, 19.83, 21.87, 27.09, 28.88, 36.27];
const punchAt = (F) => PUNCH.reduce((m, t) => { const d = F - s(t); return d >= 0 && d < 8 ? Math.max(m, 0.025 * (1 - d / 8)) : m; }, 0);

const Reel = () => {
  const F = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: FONT}}>
      <AbsoluteFill style={{transform: `scale(${1 + punchAt(F)})`}}>
        <FootageClean F={F} />
      </AbsoluteFill>
      <Shade />
      <LightLeak F={F} />
      <Shine F={F} t={12.25} d={0.75} />
      <Hook F={F} />
      <Enter F={F} />
      <Reveal F={F} />
      <Space F={F} />
      <Flavour F={F} />
      <Invest F={F} />
      <Support F={F} />
      <Legal F={F} />
      <Cta F={F} />
      {F < s(38.25) && <Captions F={F} />}
      <Progress F={F} />
    </AbsoluteFill>
  );
};

const Root = () => <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
registerRoot(Root);
