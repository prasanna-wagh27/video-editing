/*
 * Device frames shared by reels (copied from reels/mai-chatgpt-settings/iphone.jsx, first used there):
 * IPhone (19.5:9, titanium rim, Dynamic Island) with content in iOS points (402 x 874), StatusBar; IPad (landscape/portrait).
 */
import React from 'react';
import {staticFile, delayRender, continueRender} from 'remotion';
import {abs} from './kit.jsx';

const fh = delayRender('dev-font', {timeoutInMilliseconds: 600000});
Promise.all([['Regular', 400], ['Medium', 500], ['SemiBold', 600], ['Bold', 700]].map(([n, w]) =>
  new FontFace('MaiUI', `url(${staticFile(`fonts/mai/inter-${n}.otf`)})`, {weight: String(w), unicodeRange: 'U+0000-02FF, U+2000-206F, U+20AC, U+20B9, U+2122, U+2190-21FF, U+2212'}).load().then((f) => document.fonts.add(f))))
  .catch(() => {}).finally(() => continueRender(fh));
setTimeout(() => continueRender(fh), 30000);

export const UI = 'MaiUI, Anek, sans-serif';
export const SW = 402, SH = 874;
const TXT = '#0D0D0D';
export const Tx = ({z = 17, w = 400, c = TXT, children, style = {}}) => (
  <div style={{fontFamily: UI, fontSize: z, fontWeight: w, color: c, lineHeight: 1.3, whiteSpace: 'nowrap', letterSpacing: '-0.01em', ...style}}>{children}</div>
);

/* ---------- iPhone frame ---------- */
// w = body width in px; screen content is drawn in pt (SW x SH) and scaled to fit.
export const IPhone = ({w = 600, children, dark = false, style = {}}) => {
  const h = Math.round(w / 0.4784), R = w * 0.152, rim = w * 0.012, bez = w * 0.022;
  const sw = w - 2 * (rim + bez), k = sw / SW;
  const btn = (side, top, len) => <div style={{...abs(side === 'L' ? -w * 0.0085 : w - w * 0.0015, h * top), width: w * 0.01, height: h * len, borderRadius: w * 0.006,
    background: 'linear-gradient(90deg, #6d6d72, #b9b9bf 45%, #5d5d62)'}} />;
  return (
    <div style={{position: 'relative', width: w, height: h, ...style}}>
      {btn('L', 0.165, 0.045)}{btn('L', 0.235, 0.075)}{btn('L', 0.325, 0.075)}{btn('R', 0.27, 0.115)}
      {/* titanium rim */}
      <div style={{position: 'absolute', inset: 0, borderRadius: R, background: 'linear-gradient(135deg, #c9c9ce 0%, #7d7d83 18%, #4b4b50 50%, #8e8e94 80%, #d4d4d8 100%)',
        boxShadow: '0 50px 90px rgba(20,20,20,0.28), 0 18px 30px rgba(20,20,20,0.18)'}} />
      <div style={{position: 'absolute', inset: rim * 0.45, borderRadius: R - rim * 0.45, background: 'linear-gradient(135deg, #3c3c40, #1b1b1d 40%, #2c2c30)'}} />
      {/* black glass + screen */}
      <div style={{position: 'absolute', inset: rim, borderRadius: R - rim, background: '#050505'}}>
        <div style={{position: 'absolute', inset: bez, borderRadius: R - rim - bez, overflow: 'hidden', background: dark ? '#000' : '#fff'}}>
          <div style={{width: SW, height: SH, transform: `scale(${k})`, transformOrigin: '0 0', position: 'relative', overflow: 'hidden'}}>
            {children}
            {/* Dynamic Island */}
            <div style={{...abs(SW / 2 - 63, 11), width: 126, height: 37, borderRadius: 19, background: '#000', zIndex: 50}}>
              <div style={{...abs(94, 11), width: 15, height: 15, borderRadius: 8, background: 'radial-gradient(circle at 40% 40%, #2a3550, #07080c 70%)'}} />
            </div>
            <div style={{...abs(SW / 2 - 67, SH - 13), width: 134, height: 5, borderRadius: 3, background: dark ? '#fff' : '#000', zIndex: 50}} />
          </div>
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(118deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.03) 30%, transparent 46%)', pointerEvents: 'none'}} />
        </div>
      </div>
    </div>
  );
};
export const phoneH = (w) => Math.round(w / 0.4784);
export const phonePt = (w) => (w - 2 * (w * 0.012 + w * 0.022)) / SW;   // px per pt
export const phoneInset = (w) => w * 0.034;                              // px from body edge to screen

/* ---------- iOS chrome ---------- */
export const StatusBar = ({c = TXT, bg = 'transparent', time = '9:41'}) => (
  <div style={{...abs(0, 0), width: SW, height: 54, background: bg, zIndex: 40}}>
    <Tx z={17} w={600} c={c} style={{...abs(52, 17)}}>{time}</Tx>
    <svg viewBox="0 0 80 14" width={80} height={14} style={{...abs(298, 21)}}>
      {[0, 1, 2, 3].map((i) => <rect key={i} x={i * 5} y={10 - i * 3} width="3.2" height={4 + i * 3} rx="1" fill={c} />)}
      <path d="M31 5.2a9 9 0 0 1 12 0M33.2 7.6a5.6 5.6 0 0 1 7.6 0M35.4 10a2.3 2.3 0 0 1 3.2 0" stroke={c} strokeWidth="1.7" fill="none" strokeLinecap="round" />
      <rect x="51" y="1.5" width="24" height="11.5" rx="3.6" stroke={c} strokeOpacity="0.4" strokeWidth="1.1" fill="none" /><rect x="53" y="3.5" width="17" height="7.5" rx="2" fill={c} /><rect x="76.2" y="5" width="1.6" height="4.5" rx="0.8" fill={c} fillOpacity="0.4" />
    </svg>
  </div>
);

/* ---------- iPad (screen content in CSS px of the recorded viewport, scaled to fit) ---------- */
export const IPad = ({w = 900, vw = 820, vh = 1180, children, style = {}}) => {
  const bez = w * 0.035, rim = w * 0.008, sw = w - 2 * (bez + rim), k = sw / vw, h = vh * k + 2 * (bez + rim), R = w * 0.06;
  return (
    <div style={{position: 'relative', width: w, height: h, ...style}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: R, background: 'linear-gradient(135deg, #d5d6da 0%, #8f9095 25%, #5b5c60 55%, #a9aaae 85%, #e0e1e4 100%)',
        boxShadow: '0 50px 90px rgba(10,10,20,0.35), 0 18px 30px rgba(10,10,20,0.2)'}} />
      <div style={{position: 'absolute', inset: rim, borderRadius: R - rim, background: '#060606'}}>
        <div style={{position: 'absolute', inset: bez, borderRadius: R * 0.55, overflow: 'hidden', background: '#fff'}}>
          <div style={{width: vw, height: vh, transform: `scale(${k})`, transformOrigin: '0 0'}}>{children}</div>
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(118deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.02) 30%, transparent 46%)'}} />
        </div>
        <div style={{position: 'absolute', left: '50%', top: bez * 0.38, width: bez * 0.22, height: bez * 0.22, marginLeft: -bez * 0.11, borderRadius: '50%', background: '#1c2230'}} />
      </div>
    </div>
  );
};
export const ipadH = (w, vw = 820, vh = 1180) => { const bez = w * 0.035, rim = w * 0.008; return vh * ((w - 2 * (bez + rim)) / vw) + 2 * (bez + rim); };
