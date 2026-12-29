// Document-space boxes (CSS px, 402-wide page) of the UI parts the reel highlights -> ../public/shots/boxes.json
import {createRequire} from 'module';
import fs from 'fs';
const {chromium} = createRequire(import.meta.url)('playwright');
const b = await chromium.launch();
const ctx = await b.newContext({viewport: {width: 402, height: 874}, deviceScaleFactor: 1, isMobile: true, hasTouch: true, timezoneId: 'Asia/Kolkata', locale: 'en-IN'});
await ctx.addInitScript(() => { let x = 42; Math.random = () => ((x = (x * 16807) % 2147483647) / 2147483647); });
const p = await ctx.newPage();
const Q = {
  dash: {trips: 'text=Trips today', brass: 'text=Brass sold', sales: 'text=Sales today', udhari: 'text=Total udhari', money: "text=Today's money", cash: 'text=Cash received', royalty: 'text=Royalty balance is low'},
  stock: {mat: 'text=Material stock', m20: 'text=/^20 mm$/', crush: 'text=/^Crush Sand$/'},
  cust: {collect: 'text=To collect', first: 'text=Kale RMC'},
  roy: {bal: 'text=Royalty balance', nopass: 'text=Trips without pass'},
};
const out = {};
for (const [pg, sels] of Object.entries(Q)) {
  await p.goto('http://localhost:4173/demo/' + (pg === 'dash' ? '' : (pg === 'cust' ? 'customers' : pg === 'roy' ? 'royalty' : pg) + '/'), {waitUntil: 'networkidle'}); await p.waitForTimeout(1200);
  out[pg] = {};
  for (const [k, sel] of Object.entries(sels)) {
    // box of the nearest card-like ancestor (rounded border) of the matched text
    out[pg][k] = await p.locator(sel + ' >> visible=true').first().evaluate((el) => {
      let e = el; for (let i = 0; i < 6 && e.parentElement; i++) { const cs = getComputedStyle(e); if (parseFloat(cs.borderRadius) >= 10 && (cs.borderStyle !== 'none' || cs.backgroundColor !== 'rgba(0, 0, 0, 0)')) break; e = e.parentElement; }
      const r = e.getBoundingClientRect(), t = el.getBoundingClientRect();
      return {card: [r.x, r.y + scrollY, r.width, r.height].map(Math.round), text: [t.x, t.y + scrollY, t.width, t.height].map(Math.round)};
    });
  }
}
fs.writeFileSync(new URL('../public/shots/boxes.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
await b.close();
