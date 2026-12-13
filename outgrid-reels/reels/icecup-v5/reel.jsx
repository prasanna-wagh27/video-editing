/*
 * icecup franchise reel v5: new VO (adds the "250 sq ft / ICECUP franchise" opener), v3's clean footage-first edit,
 * new yellow-led hook typography. public/footage.mp4 = hard link to ../icecup-franchise/public/footage.mp4.
 * On screen: hook text, Whisper-aligned Poppins captions (white + yellow), phone number. Times are VO seconds.
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, OffthreadVideo, Audio, Sequence, Img, useCurrentFrame, interpolate, spring, Easing, staticFile, delayRender, continueRender} from 'remotion';
import {CAPS} from './captions.js';

const FPS = 30;
const s = (t) => Math.round(t * FPS);
const TOTAL_S = 45.4;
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
  ['hookA', 0.00, 4.95, 3.05, 0.55, 1.06, 1.14, 40],   // glowing icecup sign, slow-mo
  ['hookB', 4.95, 8.95, 13.60, 0.40, 1.02, 1.10, 50],  // first look inside: counter + logo, slow-mo
  ['hookC', 8.95, 11.00, 5.80, 0.55, 1.06, 1.12, 45],  // back at the glass door
  ['enter', 11.00, 12.35, 6.95, 0.95, 1.04, 1.12, 50], // through the door ("चला, पाहूया")
  ['reveal', 12.35, 13.85, 15.30, 0.80, 1.14, 1.05, 50], // counter with icecup logo
  ['space', 13.85, 18.35, 8.30, 1.25, 1.03, 1.12, 50],  // seating, walls
  ['flavour', 18.35, 23.86, 16.70, 0.60, 1.02, 1.12, 52], // counter slow-mo
  ['invest', 23.86, 28.60, 22.40, 1.20, 1.04, 1.12, 50],  // entrance, decor walls
  ['support', 28.60, 32.95, 30.40, 1.00, 1.03, 1.12, 50], // behind the counter: freezers
  ['legal', 32.95, 35.77, 20.00, 0.80, 1.04, 1.12, 50],  // "Melt your worries" plant wall
  ['legal2', 35.77, 38.80, 42.00, 0.50, 1.03, 1.10, 50], // walking back into the shop, slow-mo
  ['back', 38.80, 40.55, 28.20, 0.80, 1.05, 1.12, 50],   // counter from the entrance side
  ['cta', 40.55, TOTAL_S, 3.70, 0.40, 1.08, 1.20, 30],  // the sign again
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
const CAP_FROM = s(11.0);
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
const TRANS = [null, 'zoom', 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'whipR', 'zoom', 'whipL', 'whipR', 'zoom', 'zoom'];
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

/* hook: yellow-led kinetic type, every word lands on its spoken beat; content on screen at frame 0 */
const Word = ({F, t, children, color = WHITE, size, w = 800, stroke = 6, style = {}}) => {
  const k = t <= 0 ? 1 : spring({frame: F - s(t), fps: FPS, config: {damping: 16, stiffness: 190, mass: 0.6}});
  if (F < s(t) && t > 0) return <span style={{display: 'inline-block', opacity: 0}}><T size={size} w={w} color={color} stroke={stroke} style={style}>{children}</T></span>;
  return <span style={{display: 'inline-block', opacity: Math.min(1, k * 1.6), transform: `translateY(${(1 - k) * 34}px)`}}><T size={size} w={w} color={color} stroke={stroke} style={style}>{children}</T></span>;
};
const Row = ({children, gap = 22, style = {}}) => <div style={{display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap, ...style}}>{children}</div>;
const Underline = ({F, t, width, color = YEL}) => {
  const p = io(F, s(t), s(t + 0.45), 0, 1, Easing.inOut(Easing.cubic));
  return <svg width={width} height={26} viewBox={`0 0 ${width} 26`} style={{display: 'block', margin: '-6px auto 0'}}>
    <path d={`M8 16 Q ${width / 2} 4 ${width - 8} 14`} stroke={color} strokeWidth="10" fill="none" strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - p} style={{filter: 'drop-shadow(0 3px 4px rgba(0,0,0,0.5))'}} />
  </svg>;
};
const HookClean = ({F}) => {
  if (!vis(F, 0, 11.0)) return null;
  const o = fadeOut(F, 11.0, 5);
  const seg = F < s(4.95) ? 0 : F < s(8.95) ? 1 : 2;
  const segIn = [0, 4.95, 8.95][seg];
  const segOut = [4.95, 8.95, 11.0][seg];
  const so = seg === 2 ? 1 : io(F, s(segOut) - 5, s(segOut), 1, 0, Easing.linear);
  const settle = seg === 0 ? io(F, 0, 14, 1.06, 1, Easing.out(Easing.cubic)) : 1;
  const big = (t, amp = 0.06) => 1 + amp * Math.max(0, 1 - Math.abs(F - s(t)) / 6);
  const ST = {letterSpacing: '-0.03em', textShadow: '0 8px 0 rgba(0,0,0,0.35), 0 0 40px rgba(0,0,0,0.35)'};
  return <AbsoluteFill style={{opacity: o}}>
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.55) 28%, rgba(0,0,0,0) 52%)'}} />
    <div style={{...abs(0, 1040), width: 1080, opacity: so, transform: `scale(${settle})`, transformOrigin: '50% 30%'}}>
      {seg === 0 && <>
        <Row style={{marginTop: 110}}><Word F={F} t={0} size={96} w={900} color={YEL} stroke={7} style={ST}>फक्त 250 स्क्वेअर फूट</Word></Row>
        <Underline F={F} t={0.35} width={620} />
        <Row style={{marginTop: 10}}><Word F={F} t={1.72} size={78} stroke={6}>जागेत सुरू करा</Word></Row>
        <Row style={{marginTop: 8}} gap={18}>
          <span style={{display: 'inline-block', transform: `scale(${big(2.68)})`}}><Word F={F} t={2.58} size={84} w={900} color={YEL} stroke={7} style={ST}>ICECUP</Word></span>
          <Word F={F} t={3.3} size={70} stroke={6}>ची स्वतःची फ्रँचायझी!</Word>
        </Row>
      </>}
      {seg === 1 && <>
        <Row><Word F={F} t={4.96} size={60} w={700} stroke={5}>हे आईस्क्रीम शॉप महिन्याला</Word></Row>
        <Row style={{marginTop: 6}}><span style={{display: 'inline-block', transform: `scale(${big(6.62, 0.07)})`}}><Word F={F} t={6.5} size={150} w={900} color={YEL} stroke={9} style={ST}>₹50–60 हजार</Word></span></Row>
        <Row style={{marginTop: 4}}><Word F={F} t={8.0} size={78} stroke={6}>नफा देऊ शकतं!</Word></Row>
      </>}
      {seg === 2 && <>
        <Row style={{marginTop: 40}}><Word F={F} t={8.96} size={84} stroke={6}>आत नेमका सेटअप</Word></Row>
        <Row style={{marginTop: 6}}><Word F={F} t={10.15} size={118} w={900} color={YEL} stroke={8} style={ST}>कसा असतो?</Word></Row>
      </>}
    </div>
  </AbsoluteFill>;
};

/* the one graphic that must stay: the phone number (the VO says "number on screen") */
const CtaClean = ({F}) => {
  if (!vis(F, 40.6, TOTAL_S + 1)) return null;
  const k = pop(F, 40.65, 13);
  const big = io(F, s(42.8), s(43.4), 0, 1, Easing.inOut(Easing.cubic));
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
      {F < s(42.75) && <Captions F={F} />}
    </AbsoluteFill>
  );
};

const Root = () => <Composition id="Clean" component={CleanReel} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
registerRoot(Root);
