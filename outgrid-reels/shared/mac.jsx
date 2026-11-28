/*
 * Outgrid "mac" style: a real macOS screen recording look (first used by reels/crusherdesk-mac-demo).
 *  - 1920x1080 frame = a Mac screen of 1536x864 pt (1.25 px per pt): wallpaper, translucent menu bar, Chrome window.
 *  - The page inside Chrome is a REAL recording of the web app (rec/lib.mjs: Playwright + CDP screencast at 2x, time-dilated),
 *    placed with OffthreadVideo; the cursor is drawn here from the recorder's log, so it moves at the full frame rate.
 *  - Camera: Screen-Studio-like zooms (keyframes {t, z, x, y} in viewport CSS px), eased; content outside the frame is clamped.
 *  - Subtitles: one centred line on a dark glass pill (Anek), outside the camera.
 * Fonts: Inter (Mac UI stand-in), Hanken Grotesk (CrusherDesk UI), Anek (Devanagari) from public/fonts.
 */
import React from 'react';
import {AbsoluteFill, Img, staticFile, interpolate, Easing, delayRender, continueRender} from 'remotion';
import {s, io} from './kit.jsx';

/* ---------- fonts ---------- */
const fh = delayRender('mac-fonts', {timeoutInMilliseconds: 600000});
Promise.all([
  ['MacUI', 'fonts/mac/Inter.ttf', '100 900'],
  ['Hanken', 'fonts/mac/HankenGrotesk.ttf', '100 900'],
].map(([n, f, w]) => new FontFace(n, `url(${staticFile(f)})`, {weight: w}).load().then((ff) => document.fonts.add(ff))))
  .catch(() => {}).finally(() => continueRender(fh));
setTimeout(() => continueRender(fh), 30000);

export const UI = 'MacUI, sans-serif';
export const PT = 1.25;                     // px per macOS point
export const MENU_H = 24 * PT;              // 30 px
// Chrome window geometry (px)
export const WIN = {x: 18 * PT, y: 33 * PT, w: 1500 * PT, tb: 78 * PT};
export const VIEW = {w: 1500, h: 744};      // page viewport, CSS px (what the recorder captures)
export const VK = WIN.w / VIEW.w;           // px per CSS px = 1.25
export const VX = WIN.x, VY = WIN.y + WIN.tb;
export const WIN_H = WIN.tb + VIEW.h * VK;
export const toScreen = (x, y) => [VX + x * VK, VY + y * VK];

/* ---------- wallpaper: original soft abstract gradient (warm dusk) ---------- */
export const Wallpaper = ({f = 0}) => (
  <AbsoluteFill style={{background: '#1B2140', overflow: 'hidden'}}>
    <div style={{position: 'absolute', inset: -200, background:
      `radial-gradient(1100px 800px at ${18 + Math.sin(f / 300) * 2}% 20%, #3B4FB8 0%, transparent 60%),
       radial-gradient(1000px 900px at 85% 15%, #8E4FC8 0%, transparent 55%),
       radial-gradient(1200px 900px at 70% 95%, #F2793A 0%, transparent 58%),
       radial-gradient(900px 700px at 10% 100%, #E24E6B 0%, transparent 60%),
       linear-gradient(160deg, #1C2550 0%, #2A1F4F 50%, #3A1E36 100%)`, filter: 'saturate(1.08)'}} />
    <svg width="1920" height="1080" style={{position: 'absolute', inset: 0, opacity: 0.22, mixBlendMode: 'soft-light'}}>
      <filter id="wp-n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" /></filter>
      <rect width="1920" height="1080" filter="url(#wp-n)" />
    </svg>
  </AbsoluteFill>
);

/* ---------- glyphs ---------- */
const AppleLogo = ({h = 17}) => (
  <svg viewBox="0 0 814 1000" height={h} style={{display: 'block'}}><path fill="#111" d="M788 341c-6 5-110 63-110 193 0 150 132 203 136 204-1 3-21 72-70 142-43 62-88 124-157 124s-87-40-166-40c-77 0-104 41-167 41s-107-57-157-127C39 795 0 683 0 577 0 407 111 317 220 317c58 0 107 38 143 38 35 0 89-40 155-40 25 0 115 2 174 85zM554 150c27-32 47-77 47-122 0-6-1-13-2-18-45 2-98 30-130 67-25 29-49 74-49 120 0 7 1 14 2 16 3 1 8 1 12 1 40 0 91-27 120-64z" /></svg>
);
const Sym = ({d, w = 18, sw = 1.6, fill = 'none', c = '#111'}) => (
  <svg viewBox="0 0 24 24" width={w} height={w} fill={fill} stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block'}}>{d}</svg>
);
const WIFI = <><path d="M2.5 9.2a14 14 0 0 1 19 0" /><path d="M5.6 12.6a9.4 9.4 0 0 1 12.8 0" /><path d="M8.7 15.9a4.8 4.8 0 0 1 6.6 0" /><circle cx="12" cy="19" r="1.2" fill="#111" stroke="none" /></>;
const SEARCH = <><circle cx="10.5" cy="10.5" r="6" /><path d="m15 15 5 5" /></>;
const CC = <><rect x="3" y="5" width="18" height="6" rx="3" /><circle cx="17.5" cy="8" r="1.6" fill="#111" /><rect x="3" y="13" width="18" height="6" rx="3" /><circle cx="6.5" cy="16" r="1.6" fill="#111" /></>;
const Battery = () => (
  <svg viewBox="0 0 30 14" width={31} height={14} style={{display: 'block'}}>
    <rect x="0.75" y="0.75" width="25" height="12.5" rx="3.6" fill="none" stroke="#111" strokeOpacity="0.45" strokeWidth="1.3" />
    <rect x="2.6" y="2.6" width="17.5" height="8.8" rx="2" fill="#111" />
    <path d="M27.6 5v4c.9-.3 1.5-1.1 1.5-2s-.6-1.7-1.5-2z" fill="#111" fillOpacity="0.45" />
  </svg>
);

/* ---------- menu bar ---------- */
const fmtClock = (d) => {
  const day = d.toLocaleDateString('en-GB', {weekday: 'short', timeZone: 'Asia/Kolkata'});
  const dm = d.toLocaleDateString('en-GB', {day: 'numeric', month: 'short', timeZone: 'Asia/Kolkata'});
  const t = d.toLocaleTimeString('en-US', {hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata'});
  return `${day} ${dm}  ${t}`;
};
export const MenuBar = ({app = 'Google Chrome', menus = ['File', 'Edit', 'View', 'History', 'Bookmarks', 'Profiles', 'Tab', 'Window', 'Help'], date, wifi = true}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: MENU_H, background: 'rgba(246,238,236,0.62)', backdropFilter: 'blur(40px) saturate(1.6)',
    display: 'flex', alignItems: 'center', fontFamily: UI, fontSize: 13.5 * PT, color: '#111', letterSpacing: '-0.005em', boxShadow: '0 0.5px 0 rgba(0,0,0,0.12)'}}>
    <div style={{width: 22 * PT, marginLeft: 14 * PT, display: 'flex', justifyContent: 'center'}}><AppleLogo h={15.5 * PT * 0.95} /></div>
    <div style={{fontWeight: 700, marginLeft: 13 * PT}}>{app}</div>
    {menus.map((m) => <div key={m} style={{fontWeight: 450, marginLeft: 17.5 * PT}}>{m}</div>)}
    <div style={{flex: 1}} />
    <div style={{display: 'flex', alignItems: 'center', gap: 17 * PT, marginRight: 15 * PT, fontWeight: 450}}>
      <Battery />
      {wifi ? <Sym d={WIFI} w={19 * PT * 0.9} sw={2} /> : <Sym d={<><g opacity="0.35">{WIFI}</g><path d="M4 3.5 20 20.5" /></>} w={19 * PT * 0.9} sw={2} />}
      <Sym d={SEARCH} w={17 * PT * 0.9} sw={2} />
      <Sym d={CC} w={18 * PT * 0.9} sw={1.7} />
      <div style={{whiteSpace: 'pre', fontVariantNumeric: 'tabular-nums'}}>{fmtClock(date)}</div>
    </div>
  </div>
);

/* ---------- Chrome window ---------- */
const TL = ({c}) => <div style={{width: 12 * PT, height: 12 * PT, borderRadius: '50%', background: c, boxShadow: 'inset 0 0 0 0.5px rgba(0,0,0,0.12)'}} />;
const ICON = {
  back: <path d="M19 12H5m6-6-6 6 6 6" />,
  fwd: <path d="M5 12h14m-6-6 6 6-6 6" />,
  reload: <><path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3" /><path d="M19.5 4.5v4h-4" /></>,
  star: <path d="m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z" />,
  puzzle: <path d="M9 4.5a1.8 1.8 0 0 1 3.6 0V6H16v3.4h1.3a1.8 1.8 0 0 1 0 3.6H16V19h-3.6v-1.4a1.8 1.8 0 0 0-3.6 0V19H5v-4h1.4a1.8 1.8 0 0 0 0-3.6H5V6h4z" />,
  tune: <><path d="M4 8h9m4 0h3M4 16h3m4 0h9" /><circle cx="15" cy="8" r="2" /><circle cx="9" cy="16" r="2" /></>,
  dl: <><path d="M12 4v11m-5-5 5 5 5-5" /><path d="M5 19.5h14" /></>,
};
export const Favicon = ({size = 16}) => (
  <svg viewBox="0 0 32 32" width={size} height={size} style={{display: 'block', flexShrink: 0}}>
    <rect width="32" height="32" rx="6" fill="#F76B15" /><path d="M8 6.5 13.8 17.6M24 6.5 18.2 17.6" stroke="#fff" strokeWidth="3.2" strokeLinecap="round" />
    <circle cx="16" cy="20.6" r="1.6" fill="#FED7AA" /><path d="m8.6 26.2 2-3.4h3.6l1.7 3.4z" fill="#fff" /><path d="m16.6 26.2 1.6-2.7h3.3l1.9 2.7z" fill="#FED7AA" />
  </svg>
);
export const ChromeWindow = ({url = '', title = 'CrusherDesk', loading = 0, dlBadge = 0, typing = null, newTab = false, children}) => {
  const p = PT;
  return (
    <div style={{position: 'absolute', left: WIN.x, top: WIN.y, width: WIN.w, height: WIN_H, borderRadius: 10 * p, overflow: 'hidden', background: '#fff',
      boxShadow: '0 0 0 0.5px rgba(0,0,0,0.38), 0 28px 70px rgba(0,0,0,0.45), 0 8px 20px rgba(0,0,0,0.22)', fontFamily: UI}}>
      {/* tab strip */}
      <div style={{position: 'absolute', left: 0, top: 0, right: 0, height: 38 * p, background: '#DFE3E8'}}>
        <div style={{position: 'absolute', left: 13 * p, top: 13 * p, display: 'flex', gap: 8 * p}}><TL c="#FF5F57" /><TL c="#FEBC2E" /><TL c="#28C840" /></div>
        <div style={{position: 'absolute', left: 82 * p, top: 6 * p, width: 236 * p, height: 32 * p, background: '#fff', borderRadius: `${9 * p}px ${9 * p}px 0 0`,
          display: 'flex', alignItems: 'center', gap: 8 * p, padding: `0 ${10 * p}px`, boxSizing: 'border-box'}}>
          {loading > 0 && loading < 1
            ? <svg width={16 * p} height={16 * p} viewBox="0 0 16 16" style={{flexShrink: 0}}><circle cx="8" cy="8" r="6" fill="none" stroke="#1A73E8" strokeWidth="2" strokeDasharray="22 40" transform={`rotate(${loading * 1440} 8 8)`} /></svg>
            : newTab ? <Sym d={<><circle cx="12" cy="12" r="8.5" /><path d="M3.5 12h17M12 3.5c2.5 2.5 3.6 5.3 3.6 8.5s-1.1 6-3.6 8.5c-2.5-2.5-3.6-5.3-3.6-8.5S9.5 6 12 3.5z" /></>} w={16 * p} sw={1.6} c="#5F6368" /> : <Favicon size={16 * p} />}
          <div style={{fontSize: 12 * p, color: '#1F1F1F', whiteSpace: 'nowrap', overflow: 'hidden', flex: 1, letterSpacing: '-0.01em'}}>{title}</div>
          <Sym d={<path d="M7 7l10 10M17 7 7 17" />} w={13 * p} sw={2} c="#444" />
        </div>
        <div style={{position: 'absolute', left: 326 * p, top: 14 * p}}><Sym d={<path d="M12 5v14M5 12h14" />} w={14 * p} sw={2} c="#444" /></div>
      </div>
      {/* toolbar */}
      <div style={{position: 'absolute', left: 0, top: 38 * p, right: 0, height: 40 * p, background: '#fff', display: 'flex', alignItems: 'center', boxShadow: '0 0.5px 0 rgba(0,0,0,0.14)'}}>
        <div style={{display: 'flex', gap: 18 * p, marginLeft: 14 * p}}>
          <Sym d={ICON.back} w={16 * p} sw={2} c="#3C4043" /><Sym d={ICON.fwd} w={16 * p} sw={2} c="#B0B4B8" /><Sym d={ICON.reload} w={16 * p} sw={2} c="#3C4043" />
        </div>
        <div style={{marginLeft: 16 * p, flex: 1, height: 30 * p, borderRadius: 15 * p, background: '#EEF1F4', display: 'flex', alignItems: 'center', gap: 10 * p, padding: `0 ${12 * p}px`}}>
          <Sym d={ICON.tune} w={15 * p} sw={1.8} c="#3C4043" />
          {typing !== null
            ? <div style={{fontSize: 13.5 * p, color: typing ? '#1F1F1F' : '#5F6368', letterSpacing: '-0.005em', whiteSpace: 'nowrap', display: 'flex', alignItems: 'center'}}>
                {typing || 'Search Google or type a URL'}<span style={{display: 'inline-block', width: 1.5, height: 17 * p, background: '#1A73E8', marginLeft: typing ? 1 : -1, order: typing ? 1 : -1}} /></div>
            : <div style={{fontSize: 13.5 * p, color: '#1F1F1F', letterSpacing: '-0.005em', whiteSpace: 'nowrap'}}>{url}</div>}
          <div style={{flex: 1}} />
          <Sym d={ICON.star} w={16 * p} sw={1.7} c="#3C4043" />
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 16 * p, margin: `0 ${14 * p}px 0 ${16 * p}px`}}>
          <div style={{position: 'relative'}}>
            <Sym d={ICON.dl} w={17 * p} sw={1.9} c={dlBadge ? '#1A73E8' : '#3C4043'} />
            {dlBadge > 0 && <svg width={26 * p} height={26 * p} viewBox="0 0 26 26" style={{position: 'absolute', left: -4.5 * p, top: -4.5 * p}}><circle cx="13" cy="13" r="11" fill="none" stroke="#1A73E8" strokeWidth="2" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - dlBadge} transform="rotate(-90 13 13)" /></svg>}
          </div>
          <Sym d={ICON.puzzle} w={17 * p} sw={1.7} c="#3C4043" />
          <div style={{width: 22 * p, height: 22 * p, borderRadius: '50%', background: '#1F1F1F', color: '#fff', fontSize: 10 * p, fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>RP</div>
          <Sym d={<><circle cx="12" cy="5.5" r="1.3" fill="#3C4043" /><circle cx="12" cy="12" r="1.3" fill="#3C4043" /><circle cx="12" cy="18.5" r="1.3" fill="#3C4043" /></>} w={17 * p} sw={0} c="#3C4043" />
        </div>
      </div>
      {/* page */}
      <div style={{position: 'absolute', left: 0, top: WIN.tb, width: WIN.w, height: VIEW.h * VK, overflow: 'hidden', background: '#fff'}}>{children}</div>
    </div>
  );
};

/* ---------- cursor (from recorder log) ---------- */
const ARROW = <svg viewBox="0 0 28 28" width="28" height="28" style={{display: 'block', overflow: 'visible', filter: 'drop-shadow(0 1.5px 2px rgba(0,0,0,0.35))'}}><path d="M8.2 4.6v17.1l4.1-4 2.6 6.1 3-1.3-2.6-6h5.7z" fill="#000" stroke="#fff" strokeWidth="1.5" strokeLinejoin="round" /></svg>;
const HAND = <svg viewBox="0 0 28 28" width="28" height="28" style={{display: 'block', overflow: 'visible', filter: 'drop-shadow(0 1.5px 2px rgba(0,0,0,0.35))'}}><path d="M11.3 4.2c-1 0-1.8.8-1.8 1.8v9.1l-1.4-1.5c-.8-.8-2-.9-2.8-.1-.7.7-.7 1.8-.1 2.6l4.3 5.6c1.2 1.6 3.1 2.6 5.1 2.6h2.1c3.2 0 5.7-2.6 5.7-5.7v-5.1c0-1-.8-1.8-1.8-1.8-.4 0-.8.1-1.1.4v-.1c0-1-.8-1.8-1.8-1.8-.5 0-.9.2-1.2.4-.2-.8-1-1.4-1.8-1.4-.4 0-.8.1-1.1.4V6c0-1-.8-1.8-1.8-1.8z" fill="#fff" stroke="#000" strokeWidth="1.3" strokeLinejoin="round" /><path d="M13.1 13.5v4.2M15.9 13.6v4.1M18.7 14v3.7" stroke="#000" strokeWidth="1.1" strokeLinecap="round" /></svg>;
const IBEAM = <svg viewBox="0 0 28 28" width="28" height="28" style={{display: 'block', overflow: 'visible'}}><path d="M10.5 5.5c1.8 0 2.8.5 3.5 1.4.7-.9 1.7-1.4 3.5-1.4M10.5 22.5c1.8 0 2.8-.5 3.5-1.4.7.9 1.7 1.4 3.5 1.4M14 7v14" fill="none" stroke="#fff" strokeWidth="3.4" strokeLinecap="round" /><path d="M10.5 5.5c1.8 0 2.8.5 3.5 1.4.7-.9 1.7-1.4 3.5-1.4M10.5 22.5c1.8 0 2.8-.5 3.5-1.4.7.9 1.7 1.4 3.5 1.4M14 7v14" fill="none" stroke="#000" strokeWidth="1.4" strokeLinecap="round" /></svg>;
const HOT = {arrow: [8.2, 4.6], hand: [12, 4.5], text: [14, 14]};

// prepare a log once: sorted position samples, kind changes, clicks
export const prepLog = (L) => {
  const pos = L.log.filter((e) => e.x !== undefined).map((e) => [e.t, e.x, e.y]);
  const kinds = L.log.filter((e) => e.kind).map((e) => [e.t, e.kind]);
  const clicks = L.log.filter((e) => e.label === 'click').map((e) => e.t);
  const navs = L.log.filter((e) => e.url).map((e) => [e.t, e.url]);
  const hides = L.log.filter((e) => e.cursor !== undefined).map((e) => [e.t, e.cursor]);
  return {pos, kinds, clicks, navs, hides, dur: L.dur};
};
export const cursorAt = (P, t) => {
  const a = P.pos; if (!a.length) return [VIEW.w / 2, VIEW.h / 2];
  if (t <= a[0][0]) return [a[0][1], a[0][2]];
  let lo = 0, hi = a.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
  const [t0, x0, y0] = a[lo], [t1, x1, y1] = a[hi];
  if (t >= t1) return [x1, y1];
  const k = (t - t0) / Math.max(1e-6, t1 - t0);
  return [x0 + (x1 - x0) * k, y0 + (y1 - y0) * k];
};
const lastBefore = (arr, t, def) => { let v = def; for (const [tt, x] of arr) { if (tt <= t) v = x; else break; } return v; };
export const urlAt = (P, t, def) => lastBefore(P.navs, t, def);
export const Cursor = ({P, t, scale = 1.12}) => {
  const [x, y] = cursorAt(P, t);
  const kind = lastBefore(P.kinds, t, 'arrow');
  if (lastBefore(P.hides, t, 1) === 0) return null;
  const c = P.clicks.find((ct) => t >= ct - 0.02 && t < ct + 0.22);
  const press = c === undefined ? 1 : 1 - 0.16 * Math.sin(Math.min(1, (t - c + 0.02) / 0.24) * Math.PI);
  const [sx, sy] = toScreen(x, y);
  const [hx, hy] = HOT[kind] || HOT.arrow;
  const k = VK * scale * press;
  return (
    <div style={{position: 'absolute', left: sx, top: sy, width: 0, height: 0, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: -hx * k, top: -hy * k, width: 28, height: 28, transform: `scale(${k})`, transformOrigin: '0 0'}}>
        {kind === 'hand' ? HAND : kind === 'text' ? IBEAM : ARROW}
      </div>
    </div>
  );
};

/* ---------- camera ---------- */
// keys: [{t, z, x, y, d?}] x,y = focus in viewport CSS px (or screen px with s:true); d = transition seconds (default 1.0)
export const camAt = (keys, t) => {
  const conv = (k) => (k.s ? [k.x, k.y] : toScreen(k.x, k.y));
  let cur = {z: 1, p: [960, 540]};
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i]; if (t < k.t) break;
    const d = k.d ?? 1.0;
    const e = interpolate(t, [k.t, k.t + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.65, 0, 0.35, 1)});
    const target = {z: k.z, p: k.z === 1 ? [960, 540] : conv(k)};
    // zoom in log space for a natural feel
    const z = Math.exp(Math.log(cur.z) + (Math.log(target.z) - Math.log(cur.z)) * e);
    cur = {z, p: [cur.p[0] + (target.p[0] - cur.p[0]) * e, cur.p[1] + (target.p[1] - cur.p[1]) * e]};
  }
  return cur;
};
export const Camera = ({keys, t, children}) => {
  const {z, p} = camAt(keys, t);
  // place focus p at frame centre, clamp so the 1920x1080 frame stays covered
  let tx = 960 - p[0] * z, ty = 540 - p[1] * z;
  tx = Math.min(0, Math.max(1920 - 1920 * z, tx)); ty = Math.min(0, Math.max(1080 - 1080 * z, ty));
  return <AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${z})`}}>{children}</AbsoluteFill>;
};

/* ---------- spotlight: dim everything but a rounded rect (viewport CSS px) ---------- */
export const Spot = ({x, y, w, h, op = 1, r = 14, dim = 0.5}) => {
  if (op <= 0.001) return null;
  const [sx, sy] = toScreen(x, y);
  return (
    <div style={{position: 'absolute', left: sx, top: sy, width: w * VK, height: h * VK, borderRadius: r * VK, opacity: op, pointerEvents: 'none',
      boxShadow: `0 0 0 4000px rgba(10,12,20,${dim}), 0 0 0 ${3 * VK}px rgba(247,107,21,0.95), 0 0 ${30 * VK}px rgba(247,107,21,0.55)`}} />
  );
};

/* ---------- subtitles ---------- */
export const MacSubs = ({f, chunks, y = 968}) => {
  const c = chunks.find((k) => f >= k.a && f < k.b);
  if (!c) return null;
  const op = Math.min(io(f, c.a, c.a + 4), io(f, c.b - 4, c.b, 1, 0));
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: op, pointerEvents: 'none'}}>
      <div style={{display: 'flex', gap: '0 14px', padding: '10px 30px 2px', borderRadius: 20, background: 'rgba(14,14,18,0.72)', backdropFilter: 'blur(14px)',
        boxShadow: '0 10px 30px rgba(0,0,0,0.25), inset 0 0 0 1px rgba(255,255,255,0.08)'}}>
        {c.words.map((w, i) => {
          const on = f >= w.t;
          return <span key={i} style={{fontFamily: 'Anek, sans-serif', fontSize: 44, fontWeight: 500, lineHeight: 1.35, whiteSpace: 'nowrap', color: on ? '#fff' : 'rgba(255,255,255,0.45)', letterSpacing: '-0.01em'}}>{w.w}</span>;
        })}
      </div>
    </div>
  );
};
