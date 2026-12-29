/*
 * "CrusherDesk" product demo (Marathi VO), 16:9 1920x1080, rendered at 2x (4K).
 * Looks like a real macOS screen recording: the app inside Chrome is the REAL CrusherDesk web app, driven by
 * rec/scenes.mjs (Playwright, scripted cursor/keyboard, 2x DPR, time-dilated capture) and placed per VO section.
 * Style kits: shared/mac.jsx (desktop, Chrome, cursor, camera, subtitles), shared/iso.jsx (isometric intro + outro),
 * reels/crusherdesk/props.jsx (iso crusher props), shared/devices.jsx (iPhone, iPad). Overlays: graphics.jsx.
 * Timing: captions.js (Whisper alignment) -> rec/times.mjs -> rec/scenes.mjs (sections.json) + rec/cues.mjs (cues.json).
 * Invented details: domain app.crusherdesk.in, business/customer names, amounts (all from the app's demo seed data).
 */
import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Sequence, OffthreadVideo, Audio, Img, staticFile, useCurrentFrame, Easing, Freeze} from 'remotion';
import {FPS, s, io, pop, abs, Mark, BRAND} from '../../shared/kit.jsx';
import {INK, MUTE, GRN, RED, LAT, up, popS, vis, Stage, at, Card, Tag, Plate, IsoBg, Ico} from '../../shared/iso.jsx';
import {Ground, Road, Pile, Dumper, Plant, Cabin, Weighbridge, OR} from '../crusherdesk/props.jsx';
import {Book} from '../business-process-audit/props.jsx';
import {Wallpaper, MenuBar, ChromeWindow, Cursor, Camera, prepLog, urlAt, cursorAt, MacSubs, WIN, WIN_H, Favicon, UI as MACUI} from '../../shared/mac.jsx';
import {IPhone, IPad, ipadH} from '../../shared/devices.jsx';
import {PhoneIn, WAChallanScreen, WAStatementScreen, Printer, DownloadBubble} from './graphics.jsx';
import {CAPS} from './captions.js';
import CUES from './cues.json';
import dashL from './public/clips/dash.json';
import tripL from './public/clips/trip.json';
import weighL from './public/clips/weigh.json';
import tripsL from './public/clips/trips.json';
import custL from './public/clips/cust.json';
import royL from './public/clips/roy.json';
import cashL from './public/clips/cash.json';
import stockL from './public/clips/stock.json';
import repL from './public/clips/rep.json';
import setL from './public/clips/set.json';
import offL from './public/clips/off.json';

const {K, SEC, CAM} = CUES;
const PHONE = '80109 50380';
const ORANGE = '#F76B15';
const TOTAL = s(K.voEnd + 3.2);
const ORDER = ['dash', 'trip', 'weigh', 'trips', 'cust', 'roy', 'cash', 'stock', 'rep', 'set', 'off'];
const LOGS = {dash: dashL, trip: tripL, weigh: weighL, trips: tripsL, cust: custL, roy: royL, cash: cashL, stock: stockL, rep: repL, set: setL, off: offL};
const PL = Object.fromEntries(ORDER.map((k) => [k, prepLog(LOGS[k])]));
const MAC_A = SEC.dash[0], MAC_B = K.devices;
const T0 = (k) => LOGS[k].T0;
const appUrl = (u) => (u || '').replace(/^https?:\/\/localhost:\d+\/demo/, 'app.crusherdesk.in').replace(/\/(\?|$)/, '$1').replace(/^about:blank$/, '');
const Hk = (p) => ({fontFamily: 'Hanken, sans-serif', ...p});

/* camera keys: fill the focus point from where the cursor is heading; always settle back to 1x before the section ends */
const CAMK = Object.fromEntries(ORDER.map((k) => {
  const keys = (CAM[k] || []).map((c) => {
    if (c.z === 1 || c.x !== undefined) return c;
    const [x, y] = cursorAt(PL[k], c.t - T0(k) + 0.7);
    return {...c, x, y};
  });
  const end = SEC[k][1];
  if (keys.length && keys.at(-1).z !== 1) keys.push({t: Math.max(keys.at(-1).t + 1.2, end - 1.0), z: 1, d: 0.9});
  return [k, keys];
}));

/* ======================= 1. ISOMETRIC HOOK ======================= */
const HK = {x: 930, y: 610, k: 43};
const ease = Easing.inOut(Easing.cubic);
const T = ({size = 34, w = 600, color = INK, style = {}, children}) => <div style={{fontSize: size, fontWeight: w, color, lineHeight: 1.15, whiteSpace: 'nowrap', ...LAT, ...style}}>{children}</div>;
const IC = {
  doc: <><path d="M6 3h9l4 4v14H6z" /><path d="M14 3v5h5M9 12h7M9 16h7" /></>,
  seal: <><circle cx="12" cy="10" r="6" /><path d="M9 15.5 8 21l4-2 4 2-1-5.5" /></>,
  cash: <><rect x="3" y="6" width="18" height="12" rx="2" /><circle cx="12" cy="12" r="2.6" /></>,
  credit: <><path d="M4 7h16v10H4z" /><path d="M4 10h16M7 14h4" /></>,
  truck: <><path d="M2.5 6.5h11v9h-11z" /><path d="M13.5 9.5h4l3 3.2v2.8h-7" /><circle cx="6.5" cy="17" r="1.8" /><circle cx="16.5" cy="17" r="1.8" /></>,
  scale: <><path d="M12 4v16M5 20h14M6 8h12" /><path d="M6 8l-3 6h6zM18 8l-3 6h6z" /></>,
  box: <><path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z" /><path d="M3 7.5 12 12l9-4.5M12 12v9" /></>,
  phone: <path d="M5 4h3.5l1.8 4.5-2.3 1.4a11 11 0 0 0 6 6l1.4-2.3L20 15.5V19a1.5 1.5 0 0 1-1.6 1.5A16.5 16.5 0 0 1 3.5 5.6 1.5 1.5 0 0 1 5 4z" />,
};
const Notebook = ({F}) => (
  <Card x={0} y={0} w={300} h={250} r={18} style={{background: '#FFFDF5', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 34, top: 0, bottom: 0, width: 2, background: 'rgba(229,72,77,0.5)'}} />
    {['MH12 4521 — 3 ब्रास', 'पाटील — 20mm ?', 'रोख 12,000', 'उधारी — शिंदे', 'MH14 2093 — 2'].map((l, i) => (
      <div key={i} style={{position: 'absolute', left: 48, top: 26 + i * 42, width: 230, borderBottom: '1.5px solid rgba(59,130,246,0.25)', fontSize: 24, fontWeight: 500, color: '#2B4C9A', transform: `rotate(${(i % 2 ? -0.8 : 0.6)}deg)`, whiteSpace: 'nowrap'}}>{l}</div>
    ))}
  </Card>
);
const Receipts = () => (
  <div style={{position: 'relative', width: 260, height: 270}}>
    {[[-8, 18, 0], [6, 4, 10], [0, 0, 22]].map(([r, dx, dy], i) => (
      <Card key={i} x={dx} y={dy} w={200} h={240} r={10} sh={6} style={{transform: `rotate(${r}deg)`, background: '#fff'}}>
        <div style={{padding: '18px 18px 0', fontFamily: 'monospace', fontSize: 15, color: '#333', lineHeight: 1.7}}>
          <div style={{fontWeight: 700, textAlign: 'center'}}>पावती</div>
          <div>गाडी ......... {['4521', '7710', '2093'][i]}</div><div>माल .......... 20mm</div><div>ब्रास ........ {['3', '2.5', '4'][i]}</div><div>रक्कम ...... ?</div>
        </div>
      </Card>
    ))}
  </div>
);
const OldPhone = () => (
  <div style={{width: 170, height: 320, borderRadius: 30, background: INK, padding: 9, boxSizing: 'border-box', boxShadow: `7px 8px 0 ${INK}`}}>
    <div style={{width: '100%', height: '100%', borderRadius: 22, background: '#EFEAE2', overflow: 'hidden', position: 'relative'}}>
      <div style={{height: 40, background: '#008069'}} />
      {[['2 ट्रिप झाल्या', 0], ['फोटो पाठवा', 1], ['पेमेंट उद्या', 0], ['MH12 4521?', 1], ['किती ब्रास?', 0]].map(([m, o], i) => (
        <div key={i} style={{position: 'absolute', top: 52 + i * 48, [o ? 'right' : 'left']: 8, background: o ? '#D9FDD3' : '#fff', borderRadius: 8, padding: '5px 8px 1px', fontSize: 15, fontWeight: 500, whiteSpace: 'nowrap'}}>{m}</div>
      ))}
    </div>
  </div>
);
const Hook = ({F}) => {
  const t = F / FPS;
  const out = io(F, s(K.ekach - 0.45), s(K.ekach + 0.15), 0, 1, Easing.in(Easing.cubic));
  const lp = io(F, s(K.maha - 0.2), s(K.maha + 0.35), 0, 1, ease);                    // scene steps back for the logo
  const dusk = io(F, s(K.evening - 0.1), s(K.evening + 0.6)) * (1 - lp);
  const trucks = [0, 6.3, 12.6].map((o) => -11 + ((t * 3.0 + o) % 19));
  const trips = Math.round(io(F, 0, s(K.trips + 1.2), 3, 34, Easing.out(Easing.quad)));
  const tags = [['चलन', IC.doc, K.chalan], ['रॉयल्टी पास', IC.seal, K.pass], ['रोख', IC.cash, K.rokh], ['उधारी', IC.credit, K.udhari]];
  const items = [[K.vahya, 1400, 120, <Notebook F={F} />, -4], [K.pavtya, 1600, 380, <Receipts />, 4], [K.mobile, 1400, 560, <OldPhone />, -3]];
  const sc = io(F, s(K.scatter), s(K.scatter + 0.6), 0, 1, Easing.out(Easing.back(1.8)));
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `scale(${1 + out * 0.12})`}}>
      <IsoBg f={F} />
      <AbsoluteFill style={{transform: `translateY(${lp * 140}px) scale(${1 - lp * 0.18})`, opacity: 1 - lp * 0.75, filter: `blur(${lp * 3}px)`}}>
        <Stage {...HK}>
          <Ground x={-6.5} y={-6.5} w={13} d={13} />
          <Road x={-6.5} y={1.0} w={13} d={2.6} />
          <Plant x={-4.4} y={-6.2} run={1} F={F} />
          <Pile x={3.4} y={-1.0} r={1.2} h={1.5} seed={3} />
          <Pile x={1.2} y={-2.2} r={0.9} h={1.1} seed={5} />
          <Weighbridge x={-1.4} y={1.1} />
          <Cabin x={4.2} y={-6.2} w={1.8} d={1.6} h={1.9} />
          {trucks.map((dx, i) => <Dumper key={i} x={dx} y={1.3} load={i % 2 ? 1 : 0.8} op={Math.min(io(dx, -11, -9.6), io(dx, 6.5, 8, 1, 0))} />)}
        </Stage>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(60,40,120,0.0), rgba(232,120,60,0.22))', opacity: dusk, mixBlendMode: 'multiply'}} />
        {/* trip counter */}
        <div style={{...abs(110, 140), ...up(F, 0.0, 10, 20)}}>
          <Card x={0} y={0} w={250} h={170} r={26}>
            <div style={{padding: '22px 26px 0'}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 10}}><Ico d={IC.truck} size={30} color={OR} /><T size={28} w={600} color={MUTE}>आजच्या ट्रिप्स</T></div>
              <div style={{fontSize: 92, fontWeight: 700, color: INK, lineHeight: 1.05, marginTop: 4, ...LAT}}>{trips}</div>
            </div>
          </Card>
        </div>
        {/* what has to be tracked */}
        {tags.map(([label, d, tt, x], i) => vis(F, tt - 0.12) && (
          <div key={label} style={{...abs(110 + (i % 2) * 30, 370 + i * 100), ...popS(F, tt - 0.12, 9), transformOrigin: '0 50%'}}><Tag size={36}><Ico d={d} size={34} color={OR} />{label}</Tag></div>
        ))}
        {/* where it lives today: notebook, receipts, phone */}
        {items.map(([tt, x, y, el, rot], i) => vis(F, tt - 0.1) && (
          <div key={i} style={{...abs(x + sc * [-40, 50, -20][i], y + sc * [-20, 10, 30][i] + Math.sin(F / 16 + i) * 5), transform: `rotate(${rot * (1 + sc * 1.4)}deg) scale(${pop(F, tt - 0.1, 10)})`}}>{el}</div>
        ))}
        {/* evening: the cash doesn't tally */}
        {vis(F, K.nomatch - 0.5) && (
          <div style={{...abs(750, 640), ...popS(F, K.nomatch - 0.5, 11)}}>
            <Card x={0} y={0} w={420} h={250} r={24}>
              <div style={{padding: '24px 28px 0'}}>
                <T size={26} w={600} color={MUTE}>संध्याकाळचा हिशोब</T>
                <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16}}><T size={30} w={500}>वहीनुसार रोख</T><T size={32} w={700}>₹1,52,400</T></div>
                <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 10}}><T size={30} w={500}>गल्ल्यात</T><T size={32} w={700}>₹1,38,900</T></div>
              </div>
            </Card>
            {vis(F, K.nomatch) && <div style={{...abs(150, 186), transform: `rotate(-8deg) scale(${io(F, s(K.nomatch), s(K.nomatch) + 6, 1.8, 1, Easing.out(Easing.cubic))})`, opacity: io(F, s(K.nomatch), s(K.nomatch) + 4),
              border: `5px solid ${RED}`, color: RED, borderRadius: 14, padding: '10px 22px 2px', fontSize: 40, fontWeight: 800, background: 'rgba(255,255,255,0.92)', whiteSpace: 'nowrap'}}>फरक ₹13,500</div>}
          </div>
        )}
      </AbsoluteFill>
      {/* brand */}
      {vis(F, K.maha - 0.1) && (
        <div style={{...abs(0, 300), width: 1920, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26, transform: `scale(${pop(F, K.brand - 0.25, 11)})`}}>
            <div style={{filter: `drop-shadow(8px 10px 0 ${INK})`}}><Favicon size={150} /></div>
            <div style={Hk({fontSize: 150, fontWeight: 700, color: INK, letterSpacing: '-0.035em'})}>Crusher<span style={{color: ORANGE}}>Desk</span></div>
          </div>
          <div style={{marginTop: 34, ...popS(F, K.maha + 0.05, 10)}}><Plate size={40} color={INK}>महाराष्ट्रातल्या क्रशर मालकांसाठी</Plate></div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ======================= 2. MAC SCREEN RECORDING ======================= */
const secAt = (t) => ORDER.find((k) => t >= SEC[k][0] && t < SEC[k][1]) || (t < MAC_A ? 'dash' : 'off');
const ScreenContent = ({F, t, k, typing, devices = 0}) => {
  const P = PL[k], ct = t - T0(k);
  const url = urlAt(P, ct, '');
  const blank = !appUrl(url);
  const loadT = (LOGS.dash.log.find((e) => e.label === 'load') || {t: 0}).t + T0('dash');
  const loading = k === 'dash' ? io(t, loadT, loadT + 0.7) : 0;
  const dl = k === 'rep' ? io(t, K.dl + 0.15, K.dl + 0.7) : 0;
  return (
    <>
      <Wallpaper f={F} />
      <MenuBar date={new Date(Date.UTC(2026, 10, 28, 8, 36) + t * 1000)} wifi={!(t >= K.wifiOff && t < K.wifiOn)} />
      {devices > 0 ? null : (
        <ChromeWindow url={appUrl(url)} newTab={blank} title={blank ? 'New Tab' : 'CrusherDesk – Stone crusher management'} loading={loading} dlBadge={dl} typing={blank ? typing : null}>
          {ORDER.map((c) => (
            <Sequence key={c} from={s(T0(c))} durationInFrames={s(SEC[c][1] + 0.4) - s(T0(c))}>
              <OffthreadVideo src={staticFile(`clips/${c}.mp4`)} muted style={{width: '100%', height: '100%', display: 'block'}} />
            </Sequence>
          ))}
        </ChromeWindow>
      )}
      {devices > 0 ? null : <Cursor P={P} t={ct} />}
      {k === 'rep' && <DownloadBubble F={F} a={K.dl + 0.75} b={SEC.rep[1] - 0.3} />}
    </>
  );
};
const MacScene = ({F}) => {
  const t = F / FPS, k = secAt(t);
  // window opens like a macOS app window at MAC_A
  const open = io(F, s(MAC_A), s(MAC_A) + 11, 0, 1, Easing.bezier(0.2, 0.9, 0.25, 1));
  const typeA = MAC_A + 0.55, typeB = K.appOpen - 0.6;
  const str = 'app.crusherdesk.in';
  const typing = t < typeA ? '' : str.slice(0, Math.round(io(t, typeA, typeB, 0, str.length, Easing.linear)));
  return (
    <AbsoluteFill style={{opacity: io(F, s(MAC_A - 0.25), s(MAC_A) + 4)}}>
      <Camera keys={CAMK[k]} t={t}>
        <AbsoluteFill style={{transformOrigin: '960px 600px', transform: `scale(${0.9 + 0.1 * open})`, opacity: open}}>
          <ScreenContent F={F} t={t} k={k} typing={typing} />
        </AbsoluteFill>
      </Camera>
    </AbsoluteFill>
  );
};

/* ======================= 3. DEVICES ======================= */
const DevLabel = ({F, t, children}) => (
  <div style={{display: 'flex', justifyContent: 'center', marginTop: 26, ...popS(F, t - 0.1, 10)}}>
    <div style={{background: 'rgba(255,255,255,0.92)', borderRadius: 999, padding: '10px 28px 2px', fontSize: 38, fontWeight: 600, color: INK, boxShadow: '0 10px 30px rgba(0,0,0,0.25)', whiteSpace: 'nowrap'}}>{children}</div>
  </div>
);
const Devices = ({F}) => {
  const t = F / FPS;
  const a = K.devices, p = io(F, s(a - 0.1), s(a + 0.8), 0, 1, Easing.bezier(0.65, 0, 0.35, 1));
  const out = io(F, s(K.recap - 0.35), s(K.recap + 0.1), 0, 1, Easing.in(Easing.cubic));
  // the Chrome window shrinks to the left, iPad + iPhone slide in
  const sc = 1 - 0.48 * p, wx = WIN.x + (70 - WIN.x) * p, wy = WIN.y + (250 - WIN.y) * p;
  const bob = (i) => Math.sin(F / 22 + i) * 4;
  const dashFrame = s(LOGS.dash.log.find((e) => e.label === 'load').t + 2.2);
  return (
    <AbsoluteFill style={{opacity: 1 - out}}>
      <Wallpaper f={F} />
      <MenuBar date={new Date(Date.UTC(2026, 10, 28, 8, 36) + t * 1000)} />
      <div style={{...abs(wx, wy), width: WIN.w, height: WIN_H, transform: `scale(${sc})`, transformOrigin: '0 0'}}>
        <div style={{position: 'relative', left: -WIN.x, top: -WIN.y}}>
          <ChromeWindow url="app.crusherdesk.in" title="CrusherDesk – Stone crusher management">
            <Freeze frame={dashFrame}><OffthreadVideo src={staticFile('clips/dash.mp4')} muted style={{width: '100%', height: '100%'}} /></Freeze>
          </ChromeWindow>
        </div>
      </div>
      <div style={{...abs(70 + WIN.w * 0.52 / 2 - 200, 250 + WIN_H * 0.52 + 6), width: 400, opacity: p}}><DevLabel F={F} t={K.dPc}>कॉम्प्युटर</DevLabel></div>
      <div style={{...abs(1060, 300 + bob(1) + (1 - p) * 900)}}>
        <IPad w={600} vw={1180} vh={820}>
          <Sequence from={s(a - 0.3)}><OffthreadVideo src={staticFile('clips/tablet.mp4')} muted style={{width: 1180, height: 820}} /></Sequence>
        </IPad>
        <div style={{width: 600}}><DevLabel F={F} t={K.dTab}>टॅबलेट</DevLabel></div>
      </div>
      <div style={{...abs(1610, 360 + bob(2) + (1 - io(F, s(a + 0.1), s(a + 0.95), 0, 1, Easing.bezier(0.65, 0, 0.35, 1))) * 900)}}>
        <IPhone w={250}>
          <Sequence from={s(a - 0.3)}><OffthreadVideo src={staticFile('clips/phone.mp4')} muted style={{width: 402, height: 874}} /></Sequence>
        </IPhone>
        <div style={{width: 250}}><DevLabel F={F} t={K.dMob}>मोबाईल</DevLabel></div>
      </div>
    </AbsoluteFill>
  );
};

/* ======================= 4. RECAP + CONTACT (iso) ======================= */
const Outro = ({F}) => {
  const mods = [['चलन', IC.doc, K.recap], ['वजन', IC.scale, K.rV], ['रॉयल्टी', IC.seal, K.rR], ['उधारी', IC.credit, K.rU], ['कॅश', IC.cash, K.rC], ['स्टॉक', IC.box, K.rS]];
  const gather = io(F, s(K.ekach2 - 0.1), s(K.ekach2 + 0.7), 0, 1, Easing.bezier(0.65, 0, 0.35, 1));
  const lt = Math.min(K.brand2 - 0.3, K.ekach2 + 0.5);
  const logoP = vis(F, lt) ? pop(F, lt, 11) : 0;
  const lift = io(F, s(K.demo - 0.4), s(K.demo + 0.3), 0, 1, ease);
  return (
    <AbsoluteFill style={{opacity: io(F, s(K.recap - 0.3), s(K.recap + 0.05))}}>
      <IsoBg f={F} />
      {/* six modules in a row, then they gather into the logo */}
      {mods.map(([label, d, tt], i) => {
        const x0 = 960 + (i - 2.5) * 270, y0 = 430;
        const x = x0 + (960 - x0) * gather, y = y0 + (470 - y0) * gather;
        return vis(F, tt - 0.12) && (
          <div key={label} style={{...abs(x - 120, y - 110), width: 240, opacity: 1 - io(F, s(K.ekach2 + 0.45), s(K.ekach2 + 0.75)), transform: `scale(${pop(F, tt - 0.12, 10) * (1 - gather * 0.5)})`}}>
            <Card x={0} y={0} w={240} h={220} r={30}>
              <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 34}}>
                <div style={{width: 92, height: 92, borderRadius: 26, background: '#FFF1E6', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={d} size={56} color={ORANGE} sw={2} /></div>
                <T size={42} w={600} style={{marginTop: 18}}>{label}</T>
              </div>
            </Card>
          </div>
        );
      })}
      {logoP > 0 && (
        <div style={{...abs(0, 330 - lift * 150), width: 1920, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 28, transform: `scale(${logoP})`}}>
            <div style={{filter: `drop-shadow(8px 10px 0 ${INK})`}}><Favicon size={160} /></div>
            <div style={Hk({fontSize: 160, fontWeight: 700, color: INK, letterSpacing: '-0.035em'})}>Crusher<span style={{color: ORANGE}}>Desk</span></div>
          </div>
          {vis(F, K.tagline - 0.1) && <div style={{marginTop: 30, ...up(F, K.tagline - 0.1, 10, 24)}}><T size={64} w={600}>क्रशरचा हिशोब, <span style={{color: ORANGE}}>आता सोपा.</span></T></div>}
        </div>
      )}
      {vis(F, K.demo - 0.3) && (
        <div style={{...abs(0, 640), width: 1920, display: 'flex', justifyContent: 'center', ...up(F, K.demo - 0.3, 12, 40)}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 34, background: '#fff', border: `4px solid ${INK}`, borderRadius: 34, padding: '26px 44px 22px', boxShadow: `9px 11px 0 ${INK}`}}>
            <div style={{width: 110, height: 110, borderRadius: 30, background: ORANGE, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Ico d={IC.phone} size={62} color="#fff" sw={2} /></div>
            <div>
              <T size={36} w={600} color={MUTE}>आजच डेमो पाहा · कॉल / WhatsApp</T>
              <div style={Hk({fontSize: 104, fontWeight: 800, color: INK, letterSpacing: '0.01em', lineHeight: 1.05, marginTop: 4})}>{PHONE}</div>
            </div>
            <Img src={staticFile('logos/whatsapp.svg')} style={{width: 96, height: 96, marginLeft: 6}} />
          </div>
        </div>
      )}
      {vis(F, K.demo + 0.8) && (
        <div style={{...abs(0, 960), width: 1920, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 14, ...up(F, K.demo + 0.8, 12, 16)}}>
          <Mark size={34} color={INK} /><div style={{...BRAND, fontSize: 30, fontWeight: 600, color: MUTE}}>by Outgrid Labs</div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ======================= overlays + root ======================= */
const Overlays = ({F}) => {
  const tripEnd = SEC.trip[1], custStmtEnd = CUES.K.waStmt + 4.2;
  return (
    <>
      <Printer F={F} a={K.print - 0.1} b={K.waChallan - 0.35} img="challan.png" x={1270} y={110} w={500} />
      <PhoneIn F={F} a={K.waChallan - 0.15} b={K.waChallan + 2.5} x={1440} y={150} w={380}><WAChallanScreen F={F} t={K.waChallan + 0.45} img="challan.png" /></PhoneIn>
      <PhoneIn F={F} a={K.waStmt - 0.15} b={K.waStmt + 1.85} x={1440} y={150} w={380}><WAStatementScreen F={F} t={K.waStmt + 0.45} /></PhoneIn>
    </>
  );
};
const CHUNKS = CAPS;
const Video = () => {
  const F = useCurrentFrame(), t = F / FPS;
  return (
    <AbsoluteFill style={{fontFamily: 'Anek, sans-serif', background: '#000'}}>
      <Audio src={staticFile('vo.mp3')} />
      {t < MAC_A + 0.6 && <Hook F={F} />}
      {t >= MAC_A - 0.3 && t < MAC_B + 1.0 && <MacScene F={F} />}
      {t >= MAC_B - 0.15 && t < K.recap + 0.2 && <Devices F={F} />}
      {t >= K.recap - 0.35 && <Outro F={F} />}
      <Overlays F={F} />
      {t < K.demo - 0.4 && <MacSubs f={F} chunks={CHUNKS} />}
    </AbsoluteFill>
  );
};
registerRoot(() => <Composition id="Reel" component={Video} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} />);
