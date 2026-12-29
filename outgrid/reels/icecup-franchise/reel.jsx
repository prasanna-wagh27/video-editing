/*
 * "icecup franchise" — footage reel, 1080x1920 @30 fps, Marathi VO (ElevenLabs), real shop walkthrough.
 * public/footage.mp4 = raw.mov upscaled (lanczos), denoised, graded, sharpened (see README in this folder).
 * Overlays are hand-drawn SVG vectors; captions are Whisper-aligned (captions.js), Poppins, white + yellow.
 * Every time in this file is a VO second; F = absolute frame.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, OffthreadVideo, Audio, Sequence, Img, useCurrentFrame, interpolate, spring, Easing, staticFile, delayRender, continueRender} from 'remotion';
import {CAPS} from './captions.js';

const FPS = 30;
const s = (t) => Math.round(t * FPS);
const TOTAL_S = 44.6;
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

/* ---------- edit: timeline second -> source second ---------- */
// [timeline start, timeline end, source start, playback rate, zoom from, zoom to, focus-y%]
const CLIPS = [
  ['hook', 0.00, 3.85, 3.05, 1.00, 1.10, 1.18, 40],   // street -> glowing icecup sign
  ['enter', 3.85, 5.33, 6.20, 1.45, 1.04, 1.16, 50],  // through the glass door
  ['reveal', 5.33, 6.80, 15.10, 0.80, 1.16, 1.06, 50], // counter with icecup logo
  ['space', 6.80, 11.88, 8.30, 1.12, 1.03, 1.12, 50],  // seating, walls
  ['flavour', 11.88, 18.70, 16.70, 0.60, 1.02, 1.12, 52], // counter slow-mo
  ['support', 18.70, 23.72, 22.40, 1.55, 1.04, 1.12, 50], // entrance, decor walls
  ['compact', 23.72, 28.75, 30.40, 1.02, 1.03, 1.12, 50], // behind the counter
  ['legal', 28.75, 34.72, 36.30, 0.98, 1.06, 1.14, 50], // back room
  ['money', 34.72, 38.14, 41.95, 0.45, 1.05, 1.15, 50], // back into the shop, slow-mo
  ['cta', 38.14, TOTAL_S, 3.70, 0.36, 1.08, 1.20, 30], // the sign again
];

const Footage = ({F}) => (
  <>
    {CLIPS.map(([key, a, b, src, rate, z0, z1, fy], i) => {
      const from = s(a), dur = s(b) - s(a);
      if (F < from - 1 || F >= from + dur + 1) return null;
      const lf = F - from;
      const first = i === 0;
      // zoom-through transition: last 5 frames push in + blur, first 6 frames settle from a push + blur
      const inK = first ? 0 : io(lf, 0, 6, 1, 0, Easing.out(Easing.cubic));
      const outK = i === CLIPS.length - 1 ? 0 : io(lf, dur - 5, dur, 0, 1, Easing.in(Easing.cubic));
      const kb = interpolate(lf, [0, dur], [z0, z1], {easing: Easing.inOut(Easing.sin)});
      const sc = kb * (1 + 0.22 * inK + 0.25 * outK);
      const blur = 14 * inK + 16 * outK;
      const dim = key === 'legal' ? io(F, s(29.1), s(29.6), 0, 0.42) : key === 'cta' ? io(F, s(38.2), s(38.8), 0, 0.5) : 0;
      const bl = key === 'legal' ? io(F, s(29.1), s(29.6), 0, 5) : key === 'cta' ? io(F, s(38.2), s(38.8), 0, 7) : 0;
      return (
        <Sequence key={key} from={from} durationInFrames={dur} layout="none">
          <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
            <AbsoluteFill style={{transform: `scale(${sc})`, transformOrigin: `50% ${fy}%`, filter: blur + bl > 0.05 ? `blur(${(blur + bl).toFixed(2)}px)` : undefined}}>
              <OffthreadVideo src={staticFile('footage.mp4')} startFrom={Math.round(src * FPS)} playbackRate={rate} muted style={{width: 1080, height: 1920}} />
            </AbsoluteFill>
            {dim > 0 && <AbsoluteFill style={{background: `rgba(5,8,6,${dim})`}} />}
          </AbsoluteFill>
        </Sequence>
      );
    })}
  </>
);

/* cut flash: soft light burst on every cut */
const CutFlash = ({F}) => {
  let o = 0;
  CLIPS.slice(1).forEach(([, a]) => { const d = F - s(a); if (d >= -2 && d < 7) o = Math.max(o, d < 0 ? (d + 2) / 2 * 0.35 : 0.35 * (1 - d / 7)); });
  return o > 0 ? <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, rgba(255,250,225,1) 0%, rgba(255,240,200,0.4) 45%, rgba(255,255,255,0) 75%)', opacity: o, mixBlendMode: 'screen'}} /> : null;
};

/* light sweep across the frame (the "clean" moment) */
const Shine = ({F, t, d = 0.7}) => {
  if (!vis(F, t, t + d)) return null;
  const x = io(F, s(t), s(t + d), -900, 1500, Easing.inOut(Easing.cubic));
  return <AbsoluteFill style={{overflow: 'hidden', mixBlendMode: 'screen', pointerEvents: 'none'}}>
    <div style={{...abs(x, -400), width: 260, height: 2800, transform: 'rotate(18deg)', background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0))'}} />
  </AbsoluteFill>;
};

/* top/bottom shading so text reads on any footage */
const Shade = ({F}) => {
  const hook = vis(F, 0, 3.85);
  const top = hook ? 0.25 : 0.38;
  return <>
    {hook && <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.7) 30%, rgba(0,0,0,0) 62%)', opacity: fadeOut(F, 3.85, 4)}} />}
    <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(0,0,0,${top}) 0%, rgba(0,0,0,${top * 0.55}) 32%, rgba(0,0,0,0) 55%)`}} />
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.35) 22%, rgba(0,0,0,0) 40%)'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%)'}} />
  </>;
};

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

/* ---------- scenes (overlays) ---------- */
const Hook = ({F}) => {
  if (!vis(F, 0, 3.85)) return null;
  const o = fadeOut(F, 3.85, 4);
  const k1 = Math.max(0.8, pop(F, 0.0, 9, 200));
  const k3 = pop(F, 2.05, 11);
  const k4 = pop(F, 2.78, 9);
  const punch = 1 + 0.06 * Math.max(0, 1 - Math.abs(F - s(0.32)) / 5);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={700}>
        <Pill size={36} bg="rgba(255,255,255,0.14)" color={WHITE} style={{border: '2px solid rgba(255,255,255,0.35)', boxShadow: 'none', background: 'rgba(0,0,0,0.35)'}}>
          <span style={{width: 16, height: 16, borderRadius: 8, background: LIME, boxShadow: `0 0 14px ${LIME}`}} /> फ्रँचायझी संधी
        </Pill>
      </Center>
      <Center y={772}><T size={76} w={700} stroke={5}>फक्त</T></Center>
      <Center y={842}>
        <div style={{transform: `scale(${(0.4 + 0.6 * k1) * punch}) rotate(${-3 * k1}deg)`, opacity: Math.min(1, k1 * 2)}}>
          <T size={186} w={900} color={YEL} stroke={9} style={{letterSpacing: '-0.035em', textShadow: '0 10px 0 rgba(0,0,0,0.35), 0 0 60px rgba(255,225,26,0.35)'}}>₹2.5 लाख</T>
        </div>
      </Center>
      <Center y={1072} style={up(F, 1.42)}><T size={62} w={700} stroke={5}>पासून सुरू होणारं</T></Center>
      <Center y={1160}>
        <div style={{transform: `scale(${0.6 + 0.4 * k3})`, opacity: Math.min(1, k3 * 2)}}><T size={112} w={800} stroke={7}>आईस्क्रीम शॉप</T></div>
      </Center>
      <Center y={1322}>
        <div style={{transform: `scale(${0.5 + 0.5 * k4}) rotate(${-2 * k4}deg)`, opacity: Math.min(1, k4 * 2)}}>
          <Pill size={84} bg={LIME} style={{fontWeight: 800, padding: '30px 54px 20px', boxShadow: '0 16px 0 #3E7A0E, 0 24px 50px rgba(0,0,0,0.5)'}}>कसं दिसतं?</Pill>
        </div>
      </Center>
      {/* cone */}
      <div style={{...abs(810, 1330 + bob(F, 12, 10)), transform: `rotate(${14 + bob(F, 20, 3)}deg) scale(${Math.max(0.8, pop(F, 0, 10))})`, transformOrigin: '50% 80%', filter: 'drop-shadow(0 26px 30px rgba(0,0,0,0.5))'}}><Cone size={200} /></div>
      <Sparkle F={F} t={0.3} x={130} y={880} size={54} color={YEL} />
      <Sparkle F={F} t={0.4} x={950} y={850} size={40} color="#fff" ph={2} />
      <Sparkle F={F} t={2.1} x={990} y={1200} size={36} color={LIME} ph={4} />
      <Sparkle F={F} t={2.8} x={120} y={1380} size={46} color="#fff" ph={1} />
    </AbsoluteFill>
  );
};

const Enter = ({F}) => {
  if (!vis(F, 3.85, 5.33)) return null;
  const o = fadeOut(F, 5.33, 4);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={560}>
        {[0, 1, 2].map((i) => {
          const ph = ((F - s(3.9)) / 18 - i * 0.33) % 1;
          const p = ph < 0 ? 0 : ph;
          return <div key={i} style={{opacity: io(F, s(3.9), s(4.1)) * Math.sin(p * Math.PI), transform: `translateY(${-p * 120}px) scale(${1 - p * 0.3})`, marginTop: i ? -70 : 0}}>
            <svg viewBox="0 0 60 30" width={170} height={85}><path d="M6 26 L30 6 L54 26" stroke={YEL} strokeWidth="8" fill="none" strokeLinecap="round" strokeLinejoin="round" style={{filter: 'drop-shadow(0 4px 10px rgba(0,0,0,0.5))'}} /></svg>
          </div>;
        })}
      </Center>
    </AbsoluteFill>
  );
};

const Reveal = ({F}) => {
  if (!vis(F, 5.33, 6.8)) return null;
  const o = fadeOut(F, 6.8, 4);
  const k = pop(F, 5.55, 10);
  const ring = ((F - s(5.6)) % 30) / 30;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={230}>
        <div style={{position: 'relative', width: 430, height: 430, transform: `scale(${k}) rotate(${(1 - k) * -40}deg)`}}>
          <div style={{...abs(-20, -20), width: 470, height: 470, borderRadius: '50%', border: `6px solid ${LIME}`, opacity: 1 - ring, transform: `scale(${1 + ring * 0.25})`}} />
          <div style={{...abs(0, 0), width: 430, height: 430, borderRadius: '50%', background: LIME, boxShadow: `0 0 60px rgba(155,227,47,0.6), 0 30px 60px rgba(0,0,0,0.5)`}} />
          <Img src={staticFile('cup.png')} style={{...abs(15, 15), width: 400, height: 400, borderRadius: '50%', objectFit: 'cover', transform: 'scale(1.0)'}} />
        </div>
        <div style={{marginTop: 34, ...up(F, 5.8)}}><Pill size={40} bg={INK} color={WHITE} style={{letterSpacing: '0.08em', border: `3px solid ${LIME}`}}>THE TASTE OF NATURE</Pill></div>
      </Center>
      <Sparkle F={F} t={5.6} x={270} y={250} size={56} color={YEL} />
      <Sparkle F={F} t={5.7} x={820} y={300} size={44} color="#fff" ph={2} />
      <Sparkle F={F} t={5.8} x={800} y={620} size={38} color={LIME} ph={3} />
    </AbsoluteFill>
  );
};

const Space = ({F}) => {
  if (!vis(F, 6.8, 11.88)) return null;
  const o = fadeOut(F, 11.88, 5);
  const k = pop(F, 6.85, 12);
  const draw = io(F, s(7.0), s(8.6), 0, 1, Easing.inOut(Easing.cubic));
  const dim = io(F, s(7.55), s(8.9), 0, 1, Easing.out(Easing.cubic));
  const area = Math.round(io(F, s(7.3), s(8.2), 0, 200, Easing.out(Easing.cubic)));
  const area2 = Math.round(io(F, s(7.6), s(8.6), 0, 250, Easing.out(Easing.cubic)));
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Center y={190}>
        <Card style={{width: 760, padding: '30px 36px 26px', transform: `scale(${0.7 + 0.3 * k}) translateY(${(1 - k) * 80}px)`, opacity: Math.min(1, k * 2)}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
            <svg viewBox="0 0 260 220" width={300} height={254}>
              <defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#DDE7F2" strokeWidth="1.5" /></pattern></defs>
              <rect x="0" y="0" width="260" height="220" rx="16" fill="#F3F8FD" /><rect x="0" y="0" width="260" height="220" rx="16" fill="url(#grid)" />
              {/* walls */}
              <path d="M40 50 H230 V200 H40 Z" fill="none" stroke={INK} strokeWidth="9" strokeLinejoin="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - draw} />
              {/* door gap + swing */}
              <g opacity={draw}><rect x="100" y="194" width="56" height="12" fill="#F3F8FD" /><path d="M100 200 A56 56 0 0 1 156 146" stroke="#8aa0b6" strokeWidth="3" fill="none" strokeDasharray="6 5" /></g>
              {/* counter + seating */}
              <g opacity={io(F, s(7.9), s(8.3))}>
                <path d="M150 62 H218 V130 H200 V80 H150Z" fill={LIME} stroke={LIME_D} strokeWidth="3" />
                <rect x="52" y="62" width="22" height="110" rx="6" fill="#7FB6A0" />
                {[80, 110, 140].map((y) => <circle key={y} cx="92" cy={y} r="9" fill="#fff" stroke="#9aa" strokeWidth="2.5" />)}
              </g>
              {/* dimensions */}
              <g opacity={dim} stroke={PINK} strokeWidth="3.5" fill={PINK}>
                <line x1="40" y1="28" x2="230" y2="28" /><path d="M40 28 l10 -6 v12z M230 28 l-10 -6 v12z" />
                <line x1="248" y1="50" x2="248" y2="200" /><path d="M248 50 l-6 10 h12z M248 200 l-6 -10 h12z" />
              </g>
            </svg>
            <div>
              <T size={34} w={600} color="#5d6b63" style={{marginBottom: 6}}>शॉपची जागा</T>
              <T size={92} w={900} color={INK} style={{letterSpacing: '-0.04em', lineHeight: 1}}>{area}–{area2}</T>
              <T size={46} w={800} color={LIME_D} style={{marginTop: 4}}>स्क्वेअर फूट</T>
            </div>
          </div>
        </Card>
      </Center>
      {/* clean & modern chips */}
      <div style={{...abs(110, 760), display: 'flex', flexDirection: 'column', gap: 22}}>
        {[[9.75, 'क्लीन'], [10.55, 'मॉडर्न इंटिरिअर']].map(([t, label]) => {
          const kk = pop(F, t, 11);
          return F < s(t) ? null : <div key={label} style={{transform: `translateX(${(1 - kk) * -260}px)`, opacity: Math.min(1, kk * 2)}}>
            <Pill size={50} bg={WHITE} color={INK}><span style={{display: 'inline-flex', width: 56, height: 56, borderRadius: 28, background: LIME, alignItems: 'center', justifyContent: 'center', marginTop: -10}}><Ico d={IC.check} size={40} sw={3.2} /></span>{label}</Pill>
          </div>;
        })}
      </div>
      <Sparkle F={F} t={9.8} x={860} y={820} size={60} color="#fff" />
      <Sparkle F={F} t={9.95} x={960} y={1010} size={40} color={YEL} ph={2} />
      <Sparkle F={F} t={10.1} x={780} y={1110} size={34} color="#fff" ph={4} />
    </AbsoluteFill>
  );
};

const Flavour = ({F}) => {
  if (!vis(F, 11.88, 18.7)) return null;
  const o = fadeOut(F, 18.7, 5);
  const k = pop(F, 12.1, 10);
  const n = Math.round(io(F, s(12.15), s(12.95), 1, 27, Easing.out(Easing.cubic)));
  const items = [[13.3, 'स्ट्रॉबेरी', <Strawberry key="s" />, '#FFE3EA'], [13.75, 'मँगो', <Mango key="m" />, '#FFF3CC'], [14.25, 'ड्रायफ्रूट', <DryFruit key="d" />, '#F6E9D8'], [15.2, 'चॉकलेट', <Choco key="c" />, '#EEE4DD']];
  const kt = pop(F, 17.0, 7, 120);
  const swing = F >= s(17.0) ? Math.sin((F - s(17.0)) / 6) * 14 * Math.exp(-(F - s(17.0)) / 30) : 0;
  return (
    <AbsoluteFill style={{opacity: o}}>
      {/* 27 badge */}
      <div style={{...abs(70, 200), display: 'flex', alignItems: 'center', gap: 26, transform: `scale(${k})`, transformOrigin: '0% 50%'}}>
        <div style={{width: 230, height: 230, borderRadius: '50%', background: YEL, border: `8px solid ${WHITE}`, boxShadow: '0 20px 50px rgba(0,0,0,0.45)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${-8 + Math.sin(F / 10) * 3}deg)`}}>
          <T size={140} w={900} color={INK} style={{letterSpacing: '-0.05em', marginTop: 14}}>{n}</T>
        </div>
        <div>
          <T size={64} w={800} stroke={6}>प्रकारचे</T>
          <T size={64} w={800} color={YEL} stroke={6}>फ्लेवर्स</T>
        </div>
      </div>
      {/* flavour stickers */}
      <div style={{...abs(40, 520), width: 1000, display: 'flex', justifyContent: 'center', gap: 22}}>
        {items.map(([t, label, icon, bg], i) => {
          const kk = pop(F, t, 9);
          return <div key={label} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `translateY(${(1 - kk) * 120 + bob(F, 16, 6, i)}px) scale(${0.5 + 0.5 * kk}) rotate(${(i % 2 ? 5 : -5)}deg)`}}>
            <div style={{width: 200, height: 200, borderRadius: 44, background: bg, border: `7px solid ${WHITE}`, boxShadow: '0 18px 40px rgba(0,0,0,0.4)', padding: 26, boxSizing: 'border-box'}}>{icon}</div>
            <div style={{marginTop: 14}}><Pill size={34} bg={WHITE} color={INK} style={{padding: '12px 22px 8px'}}>{label}</Pill></div>
          </div>;
        })}
      </div>
      {/* price tag */}
      {F >= s(17.0) && (
        <div style={{...abs(600, 830), width: 420, height: 360, transformOrigin: '210px 0px', transform: `rotate(${swing - 6}deg) scale(${0.4 + 0.6 * kt})`, opacity: Math.min(1, kt * 2.5)}}>
          <svg viewBox="0 0 420 360" width={420} height={360} style={{position: 'absolute', filter: 'drop-shadow(0 24px 30px rgba(0,0,0,0.5))'}}>
            <path d="M210 0 L180 110 M210 0 L240 110" stroke="#fff" strokeWidth="5" />
            <path d="M120 120 L300 120 Q330 120 340 145 L400 230 Q410 248 395 262 L320 345 Q308 358 290 358 L130 358 Q112 358 100 345 L25 262 Q10 248 20 230 L80 145 Q90 120 120 120Z" fill={LIME} stroke="#fff" strokeWidth="8" />
            <circle cx="210" cy="150" r="14" fill="#fff" stroke={LIME_D} strokeWidth="5" />
          </svg>
          <div style={{...abs(0, 172), width: 420, textAlign: 'center'}}>
            <T size={30} w={700} color={INK} style={{opacity: 0.8}}>फक्त</T>
            <T size={118} w={900} color={INK} style={{letterSpacing: '-0.04em', lineHeight: 0.95}}>₹60</T>
            <T size={34} w={800} color={INK}>पासून</T>
          </div>
        </div>
      )}
      {F >= s(17.0) && <><Sparkle F={F} t={17.1} x={590} y={900} size={50} color={YEL} /><Sparkle F={F} t={17.2} x={1010} y={1130} size={40} color="#fff" ph={2} /></>}
    </AbsoluteFill>
  );
};

const Support = ({F}) => {
  if (!vis(F, 18.7, 23.72)) return null;
  const o = fadeOut(F, 23.72, 5);
  const tiles = [[18.85, 'इंटिरिअर', IC.roller, '#FFE3EA'], [19.69, 'मशीनरी', IC.gear, '#E2F1FF'], [20.5, 'फ्रीज', IC.fridge, '#E4FBF3'], [21.27, 'मार्केटिंग', IC.mega, '#FFF4C7']];
  const ks = pop(F, 22.05, 8, 220);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{...abs(110, 210), width: 860, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 30}}>
        {tiles.map(([t, label, d, bg], i) => {
          const kk = pop(F, t, 10);
          const done = io(F, s(22.0) + i * 2, s(22.0) + i * 2 + 6);
          return <div key={label} style={{opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `scale(${0.4 + 0.6 * kk}) translateY(${(1 - kk) * 60}px)`}}>
            <Card style={{height: 250, borderRadius: 36, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 16, position: 'relative'}}>
              <div style={{width: 118, height: 118, borderRadius: 34, background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${i === 1 ? F * 2 : 0}deg)`}}><Ico d={d} size={74} sw={1.9} /></div>
              <T size={46} w={800} color={INK}>{label}</T>
              <div style={{...abs(330, 18), width: 58, height: 58, borderRadius: 29, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${done})`}}><Ico d={IC.check} size={38} sw={3.4} /></div>
            </Card>
          </div>;
        })}
      </div>
      {F >= s(22.0) && (
        <Center y={800}>
          <div style={{transform: `scale(${2.2 - 1.2 * ks}) rotate(-4deg)`, opacity: io(F, s(22.0), s(22.0) + 4)}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 20, background: YEL, border: `7px solid ${INK}`, borderRadius: 26, padding: '22px 46px 12px', boxShadow: `10px 12px 0 ${INK}`}}>
              <T size={80} w={900} color={INK}>पूर्ण सपोर्ट</T>
            </div>
            <div style={{display: 'flex', justifyContent: 'center', marginTop: 20}}><Pill size={38} bg={INK} color={WHITE}>कंपनीकडून</Pill></div>
          </div>
        </Center>
      )}
    </AbsoluteFill>
  );
};

const Compact = ({F}) => {
  if (!vis(F, 23.72, 28.75)) return null;
  const o = fadeOut(F, 28.75, 5);
  const k = pop(F, 25.45, 10);
  const squeeze = io(F, s(25.5), s(26.1), 0, 1, Easing.inOut(Easing.cubic));
  const k2 = pop(F, 26.55, 10);
  const ok = pop(F, 27.85, 9);
  return (
    <AbsoluteFill style={{opacity: o}}>
      {/* compact: brackets squeezing */}
      <Center y={240}>
        <div style={{transform: `scale(${k})`, opacity: F < s(25.45) ? 0 : 1, display: 'flex', alignItems: 'center', gap: 0}}>
          <svg viewBox="0 0 60 200" width={60} height={200} style={{transform: `translateX(${(1 - squeeze) * -120}px)`}}><path d="M50 10 H14 V190 H50" stroke={YEL} strokeWidth="14" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          <div style={{padding: '0 24px', transform: `scale(${1.12 - 0.12 * squeeze})`}}>
            <T size={96} w={900} color={WHITE} stroke={7}>कॉम्पॅक्ट</T>
            <T size={56} w={800} color={YEL} stroke={5} style={{textAlign: 'center'}}>सेटअप</T>
          </div>
          <svg viewBox="0 0 60 200" width={60} height={200} style={{transform: `translateX(${(1 - squeeze) * 120}px)`}}><path d="M10 10 H46 V190 H10" stroke={YEL} strokeWidth="14" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </div>
      </Center>
      {/* low staff */}
      {F >= s(26.55) && (
        <Center y={590}>
          <Card style={{display: 'flex', alignItems: 'center', gap: 28, padding: '26px 40px 24px', transform: `scale(${0.5 + 0.5 * k2})`, opacity: Math.min(1, k2 * 2)}}>
            <div style={{display: 'flex'}}>
              {[0, 1].map((i) => <div key={i} style={{width: 104, height: 104, borderRadius: 52, background: i ? '#E2F1FF' : '#FFE3EA', border: '5px solid #fff', marginLeft: i ? -26 : 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `translateY(${bob(F, 9, 4, i * 2)}px)`}}><Ico d={IC.user} size={64} sw={2.2} /></div>)}
            </div>
            <div>
              <T size={58} w={900} color={INK}>कमी स्टाफ</T>
              <div style={{display: 'flex', alignItems: 'center', gap: 10, opacity: F < s(27.85) ? 0 : 1, transform: `scale(${0.6 + 0.4 * ok})`, transformOrigin: '0 50%'}}>
                <div style={{width: 42, height: 42, borderRadius: 21, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.check} size={30} sw={3.4} /></div>
                <T size={40} w={700} color={LIME_D} style={{marginTop: 6}}>शॉप सहज चालतं</T>
              </div>
            </div>
          </Card>
        </Center>
      )}
    </AbsoluteFill>
  );
};

const Legal = ({F}) => {
  if (!vis(F, 28.75, 34.72)) return null;
  const o = fadeOut(F, 34.72, 5);
  const k = pop(F, 28.85, 12);
  const sign = io(F, s(30.15), s(31.0), 0, 1, Easing.inOut(Easing.cubic));
  const seal = pop(F, 30.85, 8, 220);
  const gst = pop(F, 31.45, 9);
  const fs = pop(F, 32.2, 9);
  const guide = pop(F, 33.6, 10);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{...abs(150, 190), transform: `translateY(${(1 - k) * 260}px) rotate(${-4 + (1 - k) * -8}deg)`, opacity: Math.min(1, k * 2)}}>
        <Card style={{width: 560, padding: '40px 46px 36px', borderRadius: 30, position: 'relative'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            <div style={{width: 74, height: 74, borderRadius: 20, background: '#E4FBF3', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.doc} size={50} sw={2} /></div>
            <T size={44} w={800} color={INK}>फ्रँचायझी करार</T>
          </div>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 16, marginTop: 26}}>
            <T size={170} w={900} color={INK} style={{letterSpacing: '-0.05em', lineHeight: 0.9}}>3</T>
            <T size={64} w={800} color={LIME_D}>वर्षांचा</T>
          </div>
          {[440, 400, 450, 320].map((w, i) => <div key={i} style={{width: w, height: 14, borderRadius: 7, background: '#E7ECEA', marginTop: i ? 16 : 26}} />)}
          <div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', marginTop: 30}}>
            <div>
              <svg viewBox="0 0 240 80" width={240} height={80}><path d="M8 58 C28 10 40 10 36 50 C34 70 54 30 70 28 C84 26 70 62 86 58 C104 54 112 20 128 24 C140 28 124 60 142 58 C164 56 176 34 200 40 C212 44 222 46 232 40" stroke="#1F3FBF" strokeWidth="5" fill="none" strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - sign} /></svg>
              <div style={{width: 240, height: 3, background: '#C9D1CD'}} />
            </div>
          </div>
          {/* seal */}
          {F >= s(30.85) && <div style={{...abs(380, 470), transform: `scale(${2 - seal}) rotate(${-14 + F * 0.4}deg)`, opacity: io(F, s(30.85), s(30.85) + 3)}}>
            <svg viewBox="0 0 160 160" width={150} height={150}>
              <path d={[...Array(24)].map((_, i) => { const a = (i / 24) * Math.PI * 2, r = i % 2 ? 70 : 80; return `${i ? 'L' : 'M'}${80 + Math.cos(a) * r} ${80 + Math.sin(a) * r}`; }).join(' ') + 'Z'} fill={LIME} />
              <circle cx="80" cy="80" r="54" fill="none" stroke="#fff" strokeWidth="5" strokeDasharray="6 6" />
              <path d="M56 82 l16 16 32 -34" stroke={INK} strokeWidth="11" fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>}
        </Card>
      </div>
      {/* GST + FSSAI badges */}
      <div style={{...abs(110, 1000), width: 860, display: 'flex', justifyContent: 'center', gap: 30}}>
        {[[31.45, gst, 'GST', 'रजिस्ट्रेशन', '#2F6BFF'], [32.2, fs, 'FSSAI', 'फूड लायसन्स', '#18A058']].map(([t, kk, title, sub, c]) => (
          <div key={title} style={{opacity: F < s(t) ? 0 : Math.min(1, kk * 2), transform: `scale(${0.4 + 0.6 * kk}) translateY(${(1 - kk) * 80}px)`}}>
            <Card style={{display: 'flex', alignItems: 'center', gap: 18, padding: '20px 30px 18px 22px', borderRadius: 30}}>
              <div style={{width: 84, height: 84, borderRadius: 24, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.shield} size={58} color="#fff" sw={2.1} /></div>
              <div><T size={50} w={900} color={INK} style={{lineHeight: 1}}>{title}</T><T size={28} w={600} color="#5d6b63">{sub}</T></div>
            </Card>
          </div>
        ))}
      </div>
      {F >= s(33.6) && <Center y={890}><div style={{transform: `scale(${0.5 + 0.5 * guide})`, opacity: Math.min(1, guide * 2)}}><Pill size={42} bg={YEL} color={INK}>✓ पूर्ण मार्गदर्शन</Pill></div></Center>}
    </AbsoluteFill>
  );
};

const Coin = ({size = 90}) => (
  <svg viewBox="0 0 100 100" width={size} height={size}>
    <defs><radialGradient id="cg" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stopColor="#FFF4B0" /><stop offset="0.5" stopColor="#FFCC2E" /><stop offset="1" stopColor="#D99100" /></radialGradient></defs>
    <circle cx="50" cy="50" r="46" fill="#C98400" /><circle cx="50" cy="47" r="44" fill="url(#cg)" /><circle cx="50" cy="47" r="34" fill="none" stroke="#E0A000" strokeWidth="4" />
    <text x="50" y="64" textAnchor="middle" fontFamily="Poppins" fontWeight="800" fontSize="46" fill="#A86A00">₹</text>
  </svg>
);

const Money = ({F}) => {
  if (!vis(F, 34.72, 38.14)) return null;
  const o = fadeOut(F, 38.14, 5);
  const v = io(F, s(35.35), s(36.6), 0, 55000, Easing.out(Easing.cubic));
  const kL = pop(F, 34.8, 10);
  const kV = pop(F, 35.35, 8, 200);
  const done = F >= s(36.6);
  const punch = done ? 1 + 0.07 * Math.max(0, 1 - (F - s(36.6)) / 6) : 1;
  const chart = io(F, s(36.75), s(37.7), 0, 1, Easing.inOut(Easing.cubic));
  const coins = [...Array(9)].map((_, i) => ({x: 90 + ((i * 397) % 900), d: 0.9 + (i % 3) * 0.25, t: 35.4 + (i % 5) * 0.12, r: (i * 53) % 360, sz: 70 + (i % 3) * 26}));
  return (
    <AbsoluteFill style={{opacity: o}}>
      {coins.map((c, i) => {
        if (F < s(c.t)) return null;
        const p = (F - s(c.t)) / (c.d * FPS);
        const y = 1350 - p * 1500 + p * p * 520;
        return <div key={i} style={{...abs(c.x, y), transform: `rotate(${c.r + F * 6}deg) scaleX(${Math.cos(F / 4 + i)})`, opacity: p > 1.6 ? 0 : 0.95}}><Coin size={c.sz} /></div>;
      })}
      <Center y={260}>
        <div style={{...up(F, 34.8), transform: `${up(F, 34.8).transform} scale(${0.7 + 0.3 * kL})`}}><Pill size={50} bg="rgba(255,255,255,0.95)" color={INK}>महिन्याला कमाई</Pill></div>
      </Center>
      <Center y={380}>
        <div style={{transform: `scale(${(0.5 + 0.5 * kV) * punch})`, opacity: F < s(35.35) ? 0 : 1}}>
          <T size={200} w={900} color={YEL} stroke={10} style={{letterSpacing: '-0.045em', textShadow: '0 12px 0 rgba(0,0,0,0.35), 0 0 80px rgba(255,225,26,0.45)'}}>₹{fmtIN(v)}</T>
        </div>
      </Center>
      <Center y={640} style={{opacity: io(F, s(35.8), s(36.1))}}><T size={58} w={800} stroke={6}>पर्यंत कमाईची संधी</T></Center>
      {/* growth chart */}
      <div style={{...abs(250, 770), opacity: io(F, s(36.7), s(36.9))}}>
        <svg viewBox="0 0 580 300" width={580} height={300} style={{filter: 'drop-shadow(0 16px 26px rgba(0,0,0,0.5))'}}>
          {[0, 1, 2, 3, 4].map((i) => { const h = 60 + i * 50; const g = io(F, s(36.75) + i * 3, s(36.75) + i * 3 + 9); return <rect key={i} x={20 + i * 112} y={290 - h * g} width="80" height={h * g} rx="14" fill={i === 4 ? LIME : 'rgba(255,255,255,0.92)'} />; })}
          <path d="M60 210 L172 168 L284 126 L396 70 L520 16" stroke={YEL} strokeWidth="12" fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - chart} />
          {chart > 0.95 && <path d="M520 16 l-44 2 l30 32z" fill={YEL} />}
        </svg>
      </div>
      <Sparkle F={F} t={36.6} x={150} y={420} size={60} color={YEL} />
      <Sparkle F={F} t={36.7} x={950} y={500} size={46} color="#fff" ph={2} />
    </AbsoluteFill>
  );
};

const Cta = ({F}) => {
  if (!vis(F, 38.14, TOTAL_S + 1)) return null;
  const k = pop(F, 38.2, 12);
  const kn = pop(F, 38.55, 9, 200);
  const kb = pop(F, 39.0, 10);
  const ring = ((F - s(38.3)) % 36) / 36;
  const press = F >= s(41.3) && F < s(41.55) ? 0.94 : 1;
  const nudge = F > s(42.2) ? 1 + 0.03 * Math.sin((F - s(42.2)) / 5) : 1;
  return (
    <AbsoluteFill>
      <Center y={200} style={{opacity: Math.min(1, k * 2), transform: `translateY(${(1 - k) * 120}px)`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <Img src={staticFile('cup.png')} style={{width: 150, height: 150, borderRadius: '50%', border: `6px solid ${LIME}`, boxShadow: '0 16px 40px rgba(0,0,0,0.5)'}} />
          <div>
            <T size={42} w={700} color={WHITE} stroke={4}>आईस्क्रीम शॉप</T>
            <T size={62} w={900} color={YEL} stroke={6}>फ्रँचायझी</T>
          </div>
        </div>
      </Center>
      <Center y={430}>
        <Card style={{width: 880, padding: '46px 40px 40px', borderRadius: 48, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${(0.6 + 0.4 * k) * nudge})`, opacity: Math.min(1, k * 2)}}>
          <div style={{position: 'relative', width: 150, height: 150}}>
            {[0, 0.5].map((d) => { const r = (ring + d) % 1; return <div key={d} style={{...abs(0, 0), width: 150, height: 150, borderRadius: 75, border: `5px solid ${LIME}`, transform: `scale(${1 + r * 0.7})`, opacity: 1 - r}} />; })}
            <div style={{...abs(0, 0), width: 150, height: 150, borderRadius: 75, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${F >= s(39.8) && F < s(40.6) ? Math.sin(F * 1.6) * 12 : 0}deg)`}}><Ico d={IC.phone} size={84} sw={2.2} /></div>
          </div>
          <T size={44} w={700} color="#56615b" style={{marginTop: 26}}>फ्रँचायझीसाठी संपर्क</T>
          <div style={{transform: `scale(${0.6 + 0.4 * kn})`, opacity: F < s(38.55) ? 0 : 1, marginTop: 6}}>
            <T size={112} w={900} color={INK} style={{letterSpacing: '-0.02em'}}>97683 38976</T>
          </div>
          <div style={{marginTop: 26, transform: `scale(${(0.5 + 0.5 * kb) * press})`, opacity: F < s(39.0) ? 0 : 1}}>
            <Pill size={54} bg={INK} color={YEL} style={{padding: '26px 56px 18px', boxShadow: `0 10px 0 ${LIME_D}, 0 20px 40px rgba(0,0,0,0.35)`}}><Ico d={IC.phone} size={52} color={YEL} sw={2.4} /> आजच कॉल करा</Pill>
          </div>
        </Card>
      </Center>
      <div style={{...abs(0, 1135), width: 1080, display: 'flex', justifyContent: 'center', gap: 18, ...up(F, 41.6)}}>
        {['सेटअप ₹2.5 लाखांपासून', '27 फ्लेवर्स', '3 वर्ष करार'].map((x, i) => <Pill key={x} size={32} bg={i ? 'rgba(255,255,255,0.95)' : LIME} color={INK} style={{padding: '14px 24px 10px'}}>{x}</Pill>)}
      </div>
      {/* tap hand */}
      {vis(F, 40.9, 41.9) && <div style={{...abs(700 + io(F, s(40.9), s(41.3), 120, 0), 1000 + io(F, s(40.9), s(41.3), 160, 0)), opacity: io(F, s(40.9), s(41.05)) * io(F, s(41.7), s(41.9), 1, 0), transform: `scale(${press})`}}>
        <svg viewBox="0 0 24 24" width={130} height={130} style={{filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.5))'}}><path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V10l.5-.1a1.5 1.5 0 0 1 2.5 1l.4-.1a1.5 1.5 0 0 1 2.1 1.2l.3-.1a1.5 1.5 0 0 1 2 1.4V16c0 3-2 5.5-5.5 5.5h-1.2c-1.9 0-3.4-.8-4.5-2.4L5.6 15a1.6 1.6 0 0 1 2.4-2l1 1z" fill="#fff" stroke={INK} strokeWidth="1.3" strokeLinejoin="round" /></svg>
      </div>}
      <Sparkle F={F} t={39.9} x={110} y={640} size={50} color={YEL} />
      <Sparkle F={F} t={40.0} x={980} y={760} size={40} color="#fff" ph={2} />
    </AbsoluteFill>
  );
};

/* ---------- captions: Poppins, white + bright yellow, thin stroke ---------- */
const CAP_FROM = s(3.85);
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

/* beat punch: a tiny camera bump on key words (whole frame) */
const PUNCH = [0.32, 2.1, 2.84, 5.95, 6.89, 12.25, 17.43, 22.01, 25.59, 29.3, 35.4, 36.6, 39.9];
const punchAt = (F) => PUNCH.reduce((m, t) => { const d = F - s(t); return d >= 0 && d < 8 ? Math.max(m, 0.035 * (1 - d / 8)) : m; }, 0);

const Reel = () => {
  const F = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: FONT}}>
      <AbsoluteFill style={{transform: `scale(${1 + punchAt(F)})`}}>
        <Footage F={F} />
      </AbsoluteFill>
      <Shade F={F} />
      <Shine F={F} t={9.7} d={0.75} />
      <Shine F={F} t={5.5} d={0.6} />
      <CutFlash F={F} />
      <Hook F={F} />
      <Enter F={F} />
      <Reveal F={F} />
      <Space F={F} />
      <Flavour F={F} />
      <Support F={F} />
      <Compact F={F} />
      <Legal F={F} />
      <Money F={F} />
      <Cta F={F} />
      <Captions F={F} />
      <Progress F={F} />
    </AbsoluteFill>
  );
};


/* ===================== v2 "Clean": footage first ===================== */
// transition into each clip (index = clip index): whip left/right, or a soft zoom-through
const TRANS = [null, 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'zoom'];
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

const ShadeClean = () => <>
  <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.18) 22%, rgba(0,0,0,0) 36%)'}} />
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.28) 100%)'}} />
</>;

/* hook: two lines of type on the real shot, nothing else */
const HookClean = ({F}) => {
  if (!vis(F, 0, 3.85)) return null;
  const o = fadeOut(F, 3.85, 5);
  const k1 = Math.max(0.85, pop(F, 0, 10, 220));
  const k2 = pop(F, 2.05, 12);
  return <AbsoluteFill style={{opacity: o}}>
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.45) 26%, rgba(0,0,0,0) 48%)'}} />
    <Center y={1215}>
      <T size={60} w={700} stroke={5}>फक्त</T>
      <div style={{transform: `scale(${k1})`, marginTop: -4}}><T size={124} w={900} color={YEL} stroke={8} style={{letterSpacing: '-0.035em', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>₹2.5 लाखांपासून</T></div>
      <div style={{transform: `scale(${0.85 + 0.15 * k2}) translateY(${(1 - k2) * 30}px)`, opacity: Math.min(1, k2 * 2), marginTop: 6}}><T size={76} w={800} stroke={6}>आईस्क्रीम शॉप कसं दिसतं?</T></div>
    </Center>
  </AbsoluteFill>;
};

/* the one graphic that must stay: the phone number (the VO says "number on screen") */
const CtaClean = ({F}) => {
  if (!vis(F, 38.3, TOTAL_S + 1)) return null;
  const k = pop(F, 38.4, 13);
  const big = io(F, s(42.0), s(42.6), 0, 1, Easing.inOut(Easing.cubic));
  const y = 1080 - 330 * big;
  return <AbsoluteFill>
    <AbsoluteFill style={{background: `rgba(0,0,0,${0.35 * big})`}} />
    <Center y={y} style={{opacity: Math.min(1, k * 2), transform: `translateY(${(1 - k) * 40}px) scale(${1 + 0.18 * big})`}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '18px 40px 14px 22px', borderRadius: 999, background: 'rgba(10,12,11,0.62)', backdropFilter: 'blur(14px)', border: '2px solid rgba(255,255,255,0.18)'}}>
        <div style={{width: 92, height: 92, borderRadius: 46, background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.phone} size={54} sw={2.3} /></div>
        <div>
          <T size={32} w={600} color="rgba(255,255,255,0.8)">फ्रँचायझीसाठी संपर्क</T>
          <T size={80} w={800} color={WHITE} style={{letterSpacing: '0.01em', lineHeight: 1.05}}>97683 38976</T>
        </div>
      </div>
    </Center>
  </AbsoluteFill>;
};

const CleanReel = () => {
  const F = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: FONT}}>
      <FootageClean F={F} />
      <ShadeClean />
      <LightLeak F={F} />
      <HookClean F={F} />
      <CtaClean F={F} />
      {F < s(41.9) && <Captions F={F} />}
    </AbsoluteFill>
  );
};

const Root = () => <>
  <Composition id="Reel" component={Reel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
  <Composition id="Clean" component={CleanReel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
</>;
registerRoot(Root);
