/*
 * icecup franchise reel v3 (new VO + script), footage-first "Clean" style (from ../icecup-franchise v2).
 * public/footage.mp4 -> ../icecup-franchise/public/footage.mp4 (upscaled, graded, sharpened proxy of raw.mov).
 * On screen: hook text, Whisper-aligned Poppins captions (white + yellow), phone number. Times are VO seconds.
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

/* ---------- edit: timeline second -> source second ---------- */
// [timeline start, timeline end, source start, playback rate, zoom from, zoom to, focus-y%]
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

/* ---------- vectors ---------- */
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

const T = ({size = 60, w = 800, color = WHITE, stroke = 0, style = {}, children}) => (
  <div style={{fontFamily: FONT, fontSize: size, fontWeight: w, color, lineHeight: 1.12, whiteSpace: 'nowrap', letterSpacing: '-0.01em', textShadow: stroke ? SHADOW : undefined, ...(stroke ? STROKE(stroke) : {}), ...style}}>{children}</div>
);
const Center = ({y, children, style = {}}) => <div style={{...abs(0, y), width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>{children}</div>;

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


/* ===================== v2 "Clean": footage first ===================== */
// transition into each clip (index = clip index): whip left/right, or a soft zoom-through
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

const ShadeClean = () => <>
  <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.18) 22%, rgba(0,0,0,0) 36%)'}} />
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.28) 100%)'}} />
</>;

/* hook: two lines of type on the real shot, nothing else */
const HookClean = ({F}) => {
  if (!vis(F, 0, 6.68)) return null;
  const o = fadeOut(F, 6.68, 5);
  const k1 = Math.max(0.85, pop(F, 0, 10, 220));
  const k2 = pop(F, 1.98, 9, 200);
  const k3 = pop(F, 3.6, 10);
  const k4 = pop(F, 4.85, 12);
  const swap = io(F, s(4.7), s(4.95), 0, 1, Easing.inOut(Easing.cubic));
  return <AbsoluteFill style={{opacity: o}}>
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.72) 0%, rgba(0,0,0,0.45) 26%, rgba(0,0,0,0) 48%)'}} />
    <Center y={1185} style={{opacity: 1 - swap, transform: `translateY(${-30 * swap}px)`}}>
      <div style={{transform: `scale(${k1})`}}><T size={62} w={700} stroke={5}>हे छोटंसं आईस्क्रीम शॉप</T></div>
      <div style={{transform: `scale(${0.6 + 0.4 * k2})`, opacity: Math.min(1, k2 * 2), marginTop: 2}}><T size={128} w={900} color={YEL} stroke={8} style={{letterSpacing: '-0.035em', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>₹50–60 हजार</T></div>
      <div style={{transform: `scale(${0.7 + 0.3 * k3})`, opacity: Math.min(1, k3 * 2), marginTop: 2}}><T size={70} w={800} stroke={6}>महिन्याला नफा!</T></div>
    </Center>
    <Center y={1270} style={{opacity: swap * Math.min(1, k4 * 2), transform: `scale(${0.85 + 0.15 * k4})`}}>
      <T size={76} w={800} stroke={6}>आत नेमका सेटअप</T>
      <T size={96} w={900} color={YEL} stroke={7} style={{marginTop: 2}}>कसा असतो?</T>
    </Center>
  </AbsoluteFill>;
};

/* the one graphic that must stay: the phone number (the VO says "number on screen") */
const CtaClean = ({F}) => {
  if (!vis(F, 36.15, TOTAL_S + 1)) return null;
  const k = pop(F, 36.2, 13);
  const big = io(F, s(38.35), s(38.95), 0, 1, Easing.inOut(Easing.cubic));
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
      {F < s(38.25) && <Captions F={F} />}
    </AbsoluteFill>
  );
};

const Root = () => <Composition id="Clean" component={CleanReel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
registerRoot(Root);
