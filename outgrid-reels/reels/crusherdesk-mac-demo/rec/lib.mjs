// Screen-recording harness: drives the real CrusherDesk app with a human-like cursor and captures
// every painted frame (CDP screencast, timestamped) at 2x DPR. Output: clips/<name>.mp4 (60 fps CFR) + clips/<name>.json (cursor log).
import {createRequire} from 'module';
import fs from 'fs';
import {execFileSync} from 'child_process';
const {chromium} = createRequire(import.meta.url)('playwright');

export const VW = 1500, VH = 744, DPR = 2;
export const BASE = 'http://localhost:4173/demo';
const CLIPS = new URL('../public/clips/', import.meta.url).pathname;
fs.mkdirSync(CLIPS, {recursive: true});

const CURSOR_ARROW = `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28"><path d="M8.2 4.6v17.1l4.1-4 2.6 6.1 3-1.3-2.6-6h5.7z" fill="#000" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>`;
const CURSOR_HAND = `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28"><path d="M11.3 4.2c-1 0-1.8.8-1.8 1.8v9.1l-1.4-1.5c-.8-.8-2-.9-2.8-.1-.7.7-.7 1.8-.1 2.6l4.3 5.6c1.2 1.6 3.1 2.6 5.1 2.6h2.1c3.2 0 5.7-2.6 5.7-5.7v-5.1c0-1-.8-1.8-1.8-1.8-.4 0-.8.1-1.1.4v-.1c0-1-.8-1.8-1.8-1.8-.5 0-.9.2-1.2.4-.2-.8-1-1.4-1.8-1.4-.4 0-.8.1-1.1.4V6c0-1-.8-1.8-1.8-1.8z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg>`;
const CURSOR_TEXT = `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28"><path d="M10.5 5.5c1.8 0 2.8.5 3.5 1.4.7-.9 1.7-1.4 3.5-1.4M10.5 22.5c1.8 0 2.8-.5 3.5-1.4.7.9 1.7 1.4 3.5 1.4M14 7v14M12 14h4" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><path d="M10.5 5.5c1.8 0 2.8.5 3.5 1.4.7-.9 1.7-1.4 3.5-1.4M10.5 22.5c1.8 0 2.8-.5 3.5-1.4.7.9 1.7 1.4 3.5 1.4M14 7v14M12 14h4" fill="none" stroke="#000" stroke-width="1.3" stroke-linecap="round"/></svg>`;

const INIT = ({arrow, hand, text, K, clock0, real0}) => {
  // ---- time dilation: the whole page runs K times slower (timers, Date, performance.now, rAF) ----
  const oPerf = performance.now.bind(performance), ODate = Date, oST = setTimeout, oSI = setInterval, oRAF = requestAnimationFrame;
  const vEpoch = () => clock0 + (ODate.now() - real0) / K;
  performance.now = () => oPerf() / K;
  window.setTimeout = (fn, d = 0, ...a) => oST(fn, (+d || 0) * K, ...a);
  window.setInterval = (fn, d = 0, ...a) => oSI(fn, (+d || 0) * K, ...a);
  window.requestAnimationFrame = (cb) => oRAF(() => cb(oPerf() / K));
  class FDate extends ODate { constructor(...a) { if (a.length === 0) super(vEpoch()); else super(...a); } static now() { return vEpoch(); } }
  FDate.UTC = ODate.UTC; FDate.parse = ODate.parse;
  window.Date = FDate;
  // deterministic randomness
  let seed = 20261128;
  Math.random = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
  window.print = () => {};
  const css = `
    button.fixed.right-6.bottom-6{display:none!important}
    ::-webkit-scrollbar{width:0!important;height:0!important;background:transparent}
    html{scrollbar-width:none}
    *{cursor:none!important}
    #__cur{opacity:0;position:fixed;left:0;top:0;width:28px;height:28px;z-index:2147483647;pointer-events:none;transition:transform 90ms ease-out;will-change:transform}
  `;
  const boot = () => {
    if (document.getElementById('__cur')) return;
    const st = document.createElement('style'); st.textContent = css; document.documentElement.appendChild(st);
    const c = document.createElement('div'); c.id = '__cur'; c.innerHTML = arrow; document.documentElement.appendChild(c);
    let kind = 'arrow', x = window.__cx ?? -100, y = window.__cy ?? -100, down = false;
    const place = () => { c.style.transform = `translate(${x - (kind === 'arrow' ? 8 : 14)}px, ${y - (kind === 'arrow' ? 4.5 : kind === 'hand' ? 5 : 14)}px) scale(${down ? 0.86 : 1})`; };
    place();
    const look = (t) => {
      let k = 'arrow';
      for (let e = t; e && e !== document.body; e = e.parentElement) {
        if (e.matches?.('input:not([type=checkbox]):not([type=radio]),textarea,[contenteditable=true]')) { k = 'text'; break; }
        if (e.matches?.('a[href],button,[role=button],[role=tab],[role=menuitem],[role=menuitemradio],[role=option],label,select,[role=switch],[role=combobox]')) { k = 'hand'; break; }
      }
      if (k !== kind) { kind = k; c.innerHTML = k === 'hand' ? hand : k === 'text' ? text : arrow; window.__kind && window.__kind(k); }
    };
    addEventListener('mousemove', (e) => { x = e.clientX; y = e.clientY; window.__cx = x; window.__cy = y; look(e.target); place(); }, true);
    addEventListener('mousedown', () => { down = true; place(); }, true);
    addEventListener('mouseup', () => { down = false; place(); }, true);
    window.__curHide = (h) => { c.style.opacity = h ? 0 : 1; };
    // hide demo-only controls by their text
    const HIDE = ['Demo: pass for a different vehicle'];
    const sweep = () => document.querySelectorAll('label,div,p,span').forEach((e) => {
      if (e.children.length < 4 && HIDE.some((h) => e.textContent.trim() === h || (e.tagName === 'LABEL' && e.textContent.includes(h)))) {
        const row = e.closest('label') || e.parentElement; if (row && row.style.display !== 'none') row.style.display = 'none';
      }
    });
    new MutationObserver(sweep).observe(document.documentElement, {childList: true, subtree: true});
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
};

export async function session({clock = '2026-11-28T14:06:00+05:30', viewport = {width: VW, height: VH}, dpr = DPR, mobile = false, K = 3.5, dry = false} = {}) {
  if (dry) K = 1;
  const browser = await chromium.launch({args: [`--force-device-scale-factor=${dpr}`, '--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb', '--disable-smooth-scrolling']});
  const ctx = await browser.newContext({viewport, deviceScaleFactor: dpr, timezoneId: 'Asia/Kolkata', locale: 'en-IN', isMobile: mobile, hasTouch: mobile});
  await ctx.addInitScript(INIT, {arrow: CURSOR_ARROW, hand: CURSOR_HAND, text: CURSOR_TEXT, K, clock0: new Date(clock).getTime(), real0: Date.now()});
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  const S = {dry, browser, ctx, page, cdp, K, kind: 'arrow', cx: viewport.width * 0.62, cy: viewport.height * 0.55, log: [], t0: 0, frames: [], dir: '', viewport, dpr};
  await page.exposeFunction('__kind', (k) => { S.kind = k; if (S.t0) S.log.push({t: S.now(), kind: k}); });
  const anim = async () => { await cdp.send('Animation.enable'); await cdp.send('Animation.setPlaybackRate', {playbackRate: 1 / K}); };
  page.on('load', () => anim().catch(() => {}));
  page.on('framenavigated', (fr) => { if (fr === page.mainFrame() && S.t0) S.log.push({t: S.now(), url: fr.url()}); });
  await anim();

  S.goto = async (path, wait = 900) => {
    await page.goto(BASE + path, {waitUntil: 'networkidle'});
    await page.evaluate(([x, y]) => { window.__cx = x; window.__cy = y; }, [S.cx, S.cy]);
    await page.mouse.move(S.cx, S.cy);
    await page.waitForTimeout(wait * K);
  };
  // all script times are VIRTUAL seconds (= final video seconds); real waits are K times longer
  S.now = () => (performance.now() - S.t0) / 1000 / K;
  S.at = async (t) => { const d = t - S.now(); if (d > 0) await new Promise((r) => setTimeout(r, (dry ? Math.min(d, 0.35) : d) * 1000 * K)); };
  S.snap = async (n) => { if (!dry) return; const dir = '/tmp/claude-0/-home-user/f638ae22-1d2c-5e85-924b-139de4f1c192/scratchpad/dry'; fs.mkdirSync(dir, {recursive: true}); await page.screenshot({path: `${dir}/${S.name}_${n}.png`}); };
  S.wait = (s) => new Promise((r) => setTimeout(r, s * 1000 * K));
  S.mark = (label) => S.log.push({t: S.now(), label, x: S.cx, y: S.cy});
  // human-like move: eased, slight arc, ~60 Hz
  S.move = async (x, y, dur) => {
    const x0 = S.cx, y0 = S.cy, dist = Math.hypot(x - x0, y - y0);
    dur = dur ?? Math.min(0.75, 0.26 + dist / 2400);
    const nx = -(y - y0) / (dist || 1), ny = (x - x0) / (dist || 1), arc = Math.min(60, dist * 0.08) * (x > x0 ? 1 : -1);
    const st = performance.now();
    for (;;) {
      const p = Math.min(1, (performance.now() - st) / (dur * 1000 * K));
      const e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
      const a = Math.sin(Math.PI * e) * arc;
      S.cx = x0 + (x - x0) * e + nx * a; S.cy = y0 + (y - y0) * e + ny * a;
      await page.mouse.move(S.cx, S.cy);
      S.log.push({t: S.now(), x: S.cx, y: S.cy});
      if (p >= 1) break;
      await new Promise((r) => setTimeout(r, 14 * K / 2));
    }
  };
  S.box = async (target) => {
    let loc = target;
    if (typeof target === 'string') {
      const m = target.match(/^(.*?)(?: >> nth=(-?\d+))?$/);
      const sel = m[1].includes('visible=') ? m[1] : `${m[1]} >> visible=true`;
      loc = m[2] !== undefined ? page.locator(sel).nth(+m[2]) : page.locator(sel).first();
    }
    await loc.waitFor({state: 'visible', timeout: 8000});
    const b = await loc.boundingBox();
    if (!b) throw new Error('no box for ' + target);
    return b;
  };
  S.hover = async (target, {dx = 0.5, dy = 0.5, dur} = {}) => {
    let b = await S.box(target);
    const H = S.viewport.height;
    if (b.y + b.height > H - 12 || b.y < 0) {   // off screen: wheel-scroll it into view like a person would
      await S.move(Math.min(S.viewport.width - 20, Math.max(20, b.x + b.width / 2)), H * 0.55, 0.35);
      await S.scroll(Math.round(b.y + b.height / 2 - H * 0.55), 0.6);
      await S.wait(0.15); b = await S.box(target);
    }
    await S.move(b.x + b.width * dx, b.y + b.height * dy, dur);
    // element still animating (sheet/dialog sliding in): settle onto its final position
    for (let i = 0; i < 3; i++) {
      const b2 = await S.box(target);
      const tx = b2.x + b2.width * dx, ty = b2.y + b2.height * dy;
      if (Math.hypot(tx - S.cx, ty - S.cy) < 3) { b = b2; break; }
      await S.wait(0.08); await S.move(tx, ty, 0.18); b = b2;
    }
    return b;
  };
  S.click = async (target, opts = {}) => {
    const b = await S.hover(target, opts);
    await S.wait(opts.pause ?? 0.08);
    S.mark('click');
    await page.mouse.down(); await S.wait(0.07); await page.mouse.up();
    await S.wait(opts.after ?? 0.1);
    return b;
  };
  S.type = async (text, {cps = 9, jitter = 0.45} = {}) => {
    for (const ch of text) {
      S.log.push({t: S.now(), label: 'key'});
      await page.keyboard.type(ch);
      await S.wait((1 / cps) * (1 - jitter / 2 + Math.random() * jitter));
    }
  };
  S.key = async (k) => { await page.keyboard.press(k); };
  // smooth wheel scroll by dy px over dur s
  S.scroll = async (dy, dur = 1.0) => {
    const n = Math.max(6, Math.round(dur * 50)); let done = 0;
    for (let i = 1; i <= n; i++) {
      const p = i / n, e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      const target = Math.round(dy * e); await page.mouse.wheel(0, target - done); done = target;
      await S.wait(dur / n);
    }
  };
  S.app = (fn, arg) => page.evaluate(fn, arg);
  S.cursor = (on) => S.log.push({t: S.now(), cursor: on ? 1 : 0});

  S.start = async (name) => {
    S.name = name;
    if (dry) { S.t0 = performance.now(); S.log = []; return; } S.dir = `${CLIPS}${name}_frames`;
    fs.rmSync(S.dir, {recursive: true, force: true}); fs.mkdirSync(S.dir, {recursive: true});
    S.frames = []; S.log = [];
    let n = 0;
    cdp.on('Page.screencastFrame', (f) => {
      const fn = `${S.dir}/f${String(n++).padStart(5, '0')}.jpg`;
      fs.writeFileSync(fn, Buffer.from(f.data, 'base64'));
      S.frames.push([fn, f.metadata.timestamp]);
      cdp.send('Page.screencastFrameAck', {sessionId: f.sessionId}).catch(() => {});
    });
    await cdp.send('Page.startScreencast', {format: 'jpeg', quality: 93, everyNthFrame: 1, maxWidth: S.viewport.width * S.dpr, maxHeight: S.viewport.height * S.dpr});
    // first frame defines t0 (wall clock); align performance clock
    while (!S.frames.length) await new Promise((r) => setTimeout(r, 5));
    S.wall0 = S.frames[0][1]; S.t0 = performance.now(); S.log.push({t: 0, kind: S.kind, x: S.cx, y: S.cy}); S.log.push({t: 0, url: page.url()});
    // nudge a repaint so idle screens still emit frames
  };
  S.stop = async (tail = 0.4) => {
    if (dry) return;
    await S.wait(tail);
    await cdp.send('Page.stopScreencast');
    await S.wait(0.2);
    const fr = S.frames, end = S.now();
    let txt = '';
    for (let i = 0; i < fr.length; i++) {
      const d = (i < fr.length - 1 ? fr[i + 1][1] - fr[i][1] : Math.max(0.05, end * K - (fr[i][1] - S.wall0))) / K;
      txt += `file '${fr[i][0]}'\nduration ${d.toFixed(5)}\n`;
    }
    txt += `file '${fr.at(-1)[0]}'\n`;
    fs.writeFileSync(`${S.dir}/list.txt`, txt);
    const out = `${CLIPS}${S.name}.mp4`;
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${S.dir}/list.txt`, '-vf', 'fps=30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '13', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]);
    fs.writeFileSync(`${CLIPS}${S.name}.json`, JSON.stringify({vw: S.viewport.width, vh: S.viewport.height, dur: end, log: S.log}));
    const gaps = fr.slice(1).map((f, i) => f[1] - fr[i][1]);
    const sg = [...gaps].sort((a, b) => a - b); console.log(`median gap ${(sg[Math.floor(sg.length / 2)] * 1000 / K).toFixed(1)} ms, p90 ${(sg[Math.floor(sg.length * 0.9)] * 1000 / K).toFixed(1)} ms`);
    console.log(`${S.name}: ${fr.length} frames, ${end.toFixed(2)} s, avg ${(fr.length / end).toFixed(1)} fps, max gap ${(Math.max(...gaps) * 1000 / K).toFixed(0)} ms`);
    fs.rmSync(S.dir, {recursive: true, force: true});
  };
  S.close = () => browser.close();
  return S;
}
