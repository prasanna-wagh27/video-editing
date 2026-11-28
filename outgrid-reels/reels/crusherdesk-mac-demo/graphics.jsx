/*
 * Overlays for the CrusherDesk Mac demo: WhatsApp chat on an iPhone, 80 mm thermal printer printing the real challan
 * (a PNG captured from the recording), Chrome's download bubble, devices.
 */
import React from 'react';
import {Img, staticFile, Easing} from 'remotion';
import {s, io, pop, abs} from '../../shared/kit.jsx';
import {IPhone, StatusBar, Tx, SW, SH, UI as IOS} from '../../shared/devices.jsx';
import {Favicon, UI} from '../../shared/mac.jsx';

/* ---------- WhatsApp (iOS) ---------- */
const WA_BG = '#EFEAE2', WA_GREEN = '#25D366', WA_TICK = '#53BDEB';
const Doodles = () => (
  <svg width={SW} height={SH} style={{...abs(0, 0)}}>
    <defs>
      <pattern id="wa-d" width="64" height="64" patternUnits="userSpaceOnUse">
        <g fill="none" stroke="#000" strokeOpacity="0.045" strokeWidth="1.3" strokeLinecap="round">
          <circle cx="12" cy="12" r="5" /><path d="M36 8l6 6m0-6-6 6" /><path d="M8 40h12M14 34v12" /><rect x="38" y="36" width="12" height="9" rx="2" /><path d="M28 58c3-4 6-4 9 0" />
        </g>
      </pattern>
    </defs>
    <rect width={SW} height={SH} fill="url(#wa-d)" />
  </svg>
);
const Ic = ({d, z = 24, c = '#007AFF', sw = 2}) => <svg viewBox="0 0 24 24" width={z} height={z} fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block'}}>{d}</svg>;
const Ticks = () => <svg viewBox="0 0 18 11" width={17} height={11} style={{display: 'inline-block'}}><path d="M1 6l3 3 6-7.5M7 8.2 8 9l6-7.5" fill="none" stroke={WA_TICK} strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>;

export const WAHeader = ({name = 'Shree Samarth Stone Crusher', sub = 'Business account'}) => (
  <div style={{...abs(0, 0), width: SW, height: 104, background: 'rgba(246,246,246,0.96)', borderBottom: '0.5px solid rgba(0,0,0,0.15)', zIndex: 20}}>
    <div style={{...abs(8, 62), display: 'flex', alignItems: 'center', gap: 2}}>
      <Ic d={<path d="M15 5l-7 7 7 7" />} z={28} sw={2.4} />
      <div style={{minWidth: 22, height: 22, borderRadius: 11, background: '#E5E5EA', fontFamily: IOS, fontSize: 13, fontWeight: 600, color: '#000', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 6px'}}>3</div>
    </div>
    <div style={{...abs(70, 58)}}><Favicon size={36} /></div>
    <div style={{...abs(116, 57)}}>
      <Tx z={16.5} w={600}>{name}</Tx>
      <Tx z={12.5} w={400} c="#8E8E93">{sub}</Tx>
    </div>
    <div style={{...abs(SW - 92, 66), display: 'flex', gap: 24}}>
      <Ic d={<><rect x="2.5" y="6.5" width="13" height="11" rx="2.5" /><path d="M15.5 10.5 21 7.5v9l-5.5-3" /></>} z={25} sw={1.8} />
      <Ic d={<path d="M5 4h3.5l1.8 4.5-2.3 1.4a11 11 0 0 0 6 6l1.4-2.3L20 15.5V19a1.5 1.5 0 0 1-1.6 1.5A16.5 16.5 0 0 1 3.5 5.6 1.5 1.5 0 0 1 5 4z" />} z={23} sw={1.8} />
    </div>
  </div>
);
export const WAComposer = () => (
  <div style={{...abs(0, SH - 84), width: SW, height: 84, background: 'rgba(246,246,246,0.97)', borderTop: '0.5px solid rgba(0,0,0,0.12)', zIndex: 20}}>
    <div style={{...abs(12, 12)}}><Ic d={<path d="M12 5v14M5 12h14" />} z={26} sw={2} /></div>
    <div style={{...abs(50, 9), width: 250, height: 34, borderRadius: 17, background: '#fff', border: '0.5px solid rgba(0,0,0,0.15)'}} />
    <div style={{...abs(316, 13), display: 'flex', gap: 18}}>
      <Ic d={<><rect x="3" y="6" width="18" height="13" rx="3" /><circle cx="12" cy="12.5" r="3.5" /></>} z={24} sw={1.8} />
      <Ic d={<><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0M12 18v3" /></>} z={24} sw={1.8} />
    </div>
  </div>
);
const Bubble = ({y, w = 300, children, time = '2:08 PM', op = 1, sc = 1, out = false}) => (
  <div style={{...abs(out ? SW - w - 12 : 12, y), width: w, opacity: op, transform: `scale(${sc})`, transformOrigin: out ? '100% 0' : '0 0',
    background: out ? '#D9FDD3' : '#fff', borderRadius: 12, padding: 4, boxShadow: '0 1px 0.5px rgba(0,0,0,0.13)', boxSizing: 'border-box'}}>
    {children}
    <div style={{display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 4, padding: '0 6px 2px'}}>
      <Tx z={11} c="#8E8E93">{time}</Tx>{out && <Ticks />}
    </div>
  </div>
);
const DateChip = ({y, label = 'Today'}) => (
  <div style={{...abs(0, y), width: SW, display: 'flex', justifyContent: 'center'}}>
    <div style={{background: '#fff', borderRadius: 8, padding: '4px 10px', boxShadow: '0 1px 0.5px rgba(0,0,0,0.1)'}}><Tx z={12} w={500} c="#54656F">{label}</Tx></div>
  </div>
);

// challan received as an image + caption
export const WAChallanScreen = ({F, t, img}) => {
  const a = pop(F, t, 13);
  return (
    <div style={{position: 'absolute', inset: 0, background: WA_BG, fontFamily: IOS}}>
      <Doodles />
      <WAHeader />
      <DateChip y={118} />
      <Bubble y={154} w={232} op={0.95} time="11:42 AM">
        <div style={{padding: '6px 8px 2px'}}><Tx z={14.5} style={{whiteSpace: 'normal', lineHeight: 1.35}}>Challan CHK/26-27/1462 · 10 mm · 5 brass</Tx></div>
      </Bubble>
      {F >= s(t) && (
        <Bubble y={232} w={268} op={Math.min(1, a * 1.4)} sc={0.85 + 0.15 * a} time="2:08 PM">
          <div style={{borderRadius: 9, overflow: 'hidden', background: '#f4f4f4', height: 330, display: 'flex', justifyContent: 'center'}}>
            <Img src={staticFile(img)} style={{width: '100%', objectFit: 'cover', objectPosition: 'top'}} />
          </div>
          <div style={{padding: '7px 7px 0'}}>
            <Tx z={14.5} w={600}>Delivery challan CHK/26-27/1499</Tx>
            <Tx z={14.5} style={{marginTop: 2}}>20 mm · 4.5 brass · Ranjangaon MIDC Road</Tx>
            <Tx z={14.5} style={{marginTop: 2}}>Total <b>₹16,275</b></Tx>
          </div>
        </Bubble>
      )}
      <WAComposer />
      <StatusBar time="2:08" />
    </div>
  );
};
// customer statement received as a PDF
export const WAStatementScreen = ({F, t, name = 'Kale RMC', bal = '₹2,92,602'}) => {
  const a = pop(F, t, 13);
  return (
    <div style={{position: 'absolute', inset: 0, background: WA_BG, fontFamily: IOS}}>
      <Doodles />
      <WAHeader />
      <DateChip y={118} />
      <Bubble y={154} w={250} op={0.95} time="9:15 AM">
        <div style={{padding: '6px 8px 2px'}}><Tx z={14.5} style={{whiteSpace: 'normal', lineHeight: 1.35}}>Challan SKP/26-27/0884 · 20 mm · 15.75 ton</Tx></div>
      </Bubble>
      {F >= s(t) && (
        <Bubble y={232} w={290} op={Math.min(1, a * 1.4)} sc={0.85 + 0.15 * a} time="2:12 PM">
          <div style={{borderRadius: 9, background: '#F5F6F6', padding: 10, display: 'flex', alignItems: 'center', gap: 10}}>
            <div style={{width: 40, height: 48, borderRadius: 5, background: '#E5252A', color: '#fff', fontFamily: IOS, fontSize: 11, fontWeight: 700, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 6, boxSizing: 'border-box'}}>PDF</div>
            <div>
              <Tx z={14.5} w={600}>Statement_{name.replace(/\s/g, '_')}_Nov.pdf</Tx>
              <Tx z={12} c="#8E8E93">3 pages · PDF · 182 KB</Tx>
            </div>
          </div>
          <div style={{padding: '7px 7px 0'}}>
            <Tx z={14.5} w={600}>{name} · Statement till 28 Nov</Tx>
            <Tx z={14.5} style={{marginTop: 2}}>19 trips · Payments received</Tx>
            <Tx z={14.5} style={{marginTop: 2}}>Balance due <b>{bal}</b></Tx>
          </div>
        </Bubble>
      )}
      <WAComposer />
      <StatusBar time="2:12" />
    </div>
  );
};
// iPhone that slides in from the bottom right and leaves again
export const PhoneIn = ({F, a, b, x = 1380, y = 120, w = 420, children}) => {
  if (F < s(a) - 1 || F > s(b) + 16) return null;
  const inP = io(F, s(a), s(a) + 18, 0, 1, Easing.bezier(0.2, 0.9, 0.2, 1)), outP = io(F, s(b), s(b) + 14, 0, 1, Easing.in(Easing.cubic));
  return (
    <div style={{...abs(x, y), transform: `translateY(${(1 - inP) * 900 + outP * 900}px) rotate(${(1 - inP) * 6}deg)`, filter: 'drop-shadow(0 40px 60px rgba(0,0,0,0.35))'}}>
      <IPhone w={w}>{children}</IPhone>
    </div>
  );
};

/* ---------- 80 mm thermal printer ---------- */
// img = challan PNG (paper width 80 mm); printing feeds the paper up out of the slot.
export const Printer = ({F, a, b, x = 1250, y = 200, w = 520, img, imgH = 1.95}) => {
  if (F < s(a) - 1 || F > s(b) + 16) return null;
  const inP = io(F, s(a), s(a) + 16, 0, 1, Easing.bezier(0.2, 0.9, 0.2, 1)), outP = io(F, s(b), s(b) + 14, 0, 1, Easing.in(Easing.cubic));
  const feed = io(F, s(a + 0.55), s(a + 2.6), 0, 1, Easing.bezier(0.35, 0, 0.3, 1));
  const paperW = w * 0.62, paperH = paperW * imgH, show = paperH * feed;
  const bodyY = 560, slotY = bodyY + 34;
  const jitter = feed > 0 && feed < 1 ? Math.sin(F * 2.1) * 0.6 : 0;
  return (
    <div style={{...abs(x, y), width: w, height: 900, opacity: 1 - outP, transform: `translateY(${(1 - inP) * 120}px) scale(${0.96 + 0.04 * inP})`, transformOrigin: '50% 100%'}}>
      {/* paper coming out */}
      <div style={{...abs((w - paperW) / 2, slotY - show + jitter), width: paperW, height: show, overflow: 'hidden', borderRadius: '3px 3px 0 0',
        boxShadow: '0 -2px 18px rgba(0,0,0,0.18)', background: '#FBFBF8'}}>
        <div style={{...abs(0, 0), width: paperW, height: paperH}}>
          <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top'}} />
        </div>
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(0,0,0,0.06), transparent 12%, transparent 88%, rgba(0,0,0,0.06))'}} />
        {/* torn top edge */}
        <svg width={paperW} height={8} style={{...abs(0, -1)}}><path d={`M0 0 ${Array.from({length: 40}, (_, i) => `L${(i + 0.5) * paperW / 40} ${i % 2 ? 0 : 5} L${(i + 1) * paperW / 40} 0`).join(' ')} V0Z`} fill="rgba(0,0,0,0.0)" /></svg>
      </div>
      {/* printer body */}
      <div style={{...abs(0, bodyY), width: w, height: 300}}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 18, height: 270, borderRadius: '42px 42px 30px 30px', background: 'linear-gradient(180deg, #3A3D42 0%, #2A2C30 45%, #1E1F22 100%)',
          boxShadow: '0 50px 80px rgba(0,0,0,0.45), inset 0 2px 0 rgba(255,255,255,0.12), inset 0 -6px 14px rgba(0,0,0,0.45)'}} />
        {/* lid */}
        <div style={{position: 'absolute', left: 16, right: 16, top: 0, height: 96, borderRadius: '36px 36px 10px 10px', background: 'linear-gradient(180deg, #4A4E54 0%, #33363B 100%)',
          boxShadow: 'inset 0 2px 0 rgba(255,255,255,0.16), 0 6px 10px rgba(0,0,0,0.35)'}} />
        {/* slot */}
        <div style={{position: 'absolute', left: (w - paperW) / 2 - 18, width: paperW + 36, top: 30, height: 10, borderRadius: 5, background: '#0B0B0C', boxShadow: 'inset 0 2px 3px rgba(0,0,0,0.8), 0 1px 0 rgba(255,255,255,0.12)'}} />
        <div style={{position: 'absolute', left: (w - paperW) / 2 - 22, width: paperW + 44, top: 42, height: 6, borderRadius: 3, background: 'linear-gradient(90deg, #6a6e74, #9aa0a6 50%, #6a6e74)'}} />
        {/* front panel */}
        <div style={{position: 'absolute', left: 38, top: 150, display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{width: 14, height: 14, borderRadius: 7, background: feed > 0 && feed < 1 ? '#3DDC84' : '#27A85F', boxShadow: feed > 0 && feed < 1 ? '0 0 14px #3DDC84' : 'none'}} />
          <div style={{width: 14, height: 14, borderRadius: 7, background: '#5a3a1a'}} />
        </div>
        <div style={{position: 'absolute', right: 40, top: 140, width: 64, height: 34, borderRadius: 17, background: 'linear-gradient(180deg, #2b2d31, #1a1b1d)', boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.1), 0 2px 3px rgba(0,0,0,0.5)', color: 'rgba(255,255,255,0.55)', fontFamily: UI, fontSize: 13, fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>FEED</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 205, textAlign: 'center', fontFamily: UI, fontSize: 16, letterSpacing: '0.32em', color: 'rgba(255,255,255,0.28)', fontWeight: 600}}>THERMAL · 80MM</div>
      </div>
    </div>
  );
};

/* ---------- Chrome download bubble (anchored under the toolbar download icon) ---------- */
export const DownloadBubble = ({F, a, b, file = 'crusherdesk-dues-today.csv', size = '6.4 KB', x = 1352, y = 158}) => {
  if (F < s(a) - 1 || F > s(b) + 12) return null;
  const p = io(F, s(a), s(a) + 9, 0, 1, Easing.bezier(0.2, 0.9, 0.2, 1)), o = io(F, s(b), s(b) + 10, 1, 0);
  return (
    <div style={{...abs(x, y), width: 470, opacity: Math.min(p, o), transform: `translateY(${(1 - p) * -10}px)`, background: '#fff', borderRadius: 12,
      boxShadow: '0 12px 40px rgba(0,0,0,0.22), 0 0 0 0.5px rgba(0,0,0,0.16)', fontFamily: UI, padding: '14px 0 10px'}}>
      <div style={{padding: '0 18px 10px', fontSize: 17, fontWeight: 600, color: '#1F1F1F'}}>Recent download history</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '10px 18px', background: 'rgba(26,115,232,0.06)'}}>
        <Img src={staticFile('logos/excel.svg')} style={{width: 34, height: 34}} />
        <div style={{flex: 1}}>
          <div style={{fontSize: 16, color: '#1F1F1F', fontWeight: 500}}>{file}</div>
          <div style={{fontSize: 14, color: '#5F6368', marginTop: 2}}>{size} • Done</div>
        </div>
        <svg viewBox="0 0 24 24" width={22} height={22} fill="none" stroke="#5F6368" strokeWidth="1.8" strokeLinecap="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" /></svg>
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 10, padding: '10px 18px 2px', fontSize: 15, color: '#1A73E8', fontWeight: 500}}>Full download history</div>
    </div>
  );
};
