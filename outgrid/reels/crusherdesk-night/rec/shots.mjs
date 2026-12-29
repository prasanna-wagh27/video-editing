// Phone screenshots of the real CrusherDesk app (static build served at localhost:4173/demo) -> ../public/shots/*.png
// usage: node shots.mjs   (needs the app server from ../../crusherdesk-mac-demo/rec/README.md step 1)
import {createRequire} from 'module';
const {chromium} = createRequire(import.meta.url)('playwright');
const OUT = new URL('../public/shots/', import.meta.url).pathname;
const b = await chromium.launch();
const ctx = await b.newContext({viewport: {width: 402, height: 874}, deviceScaleFactor: 3, isMobile: true, hasTouch: true, timezoneId: 'Asia/Kolkata', locale: 'en-IN'});
await ctx.addInitScript(() => { let x = 42; Math.random = () => ((x = (x * 16807) % 2147483647) / 2147483647); });
const p = await ctx.newPage();
const hide = () => p.addStyleTag({content: 'button.fixed.right-6.bottom-6{display:none!important}'});
export const shot = async (name, path, fn) => {
  await p.goto('http://localhost:4173/demo' + path, {waitUntil: 'networkidle'}); await hide(); await p.waitForTimeout(1800);
  // scroll through so lazy charts render, then back to top
  const h = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < h; y += 400) { await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(250); }
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(1500);
  if (fn) await fn(p);
  await p.screenshot({path: OUT + name + '_v.png'});           // what the phone shows (with the tab bar)
  await p.addStyleTag({content: 'nav.fixed, .fixed.bottom-0, [class*="fixed"][class*="bottom-0"]{display:none!important}'});
  await p.screenshot({path: OUT + name + '.png', fullPage: true}); console.log(name);
};
const only = process.argv.slice(2);
const list = [['dash', '/'], ['trips', '/trips/'], ['cust', '/customers/'], ['roy', '/royalty/'], ['weigh', '/weighbridge/'], ['rep', '/reports/'], ['cash', '/cashbook/'], ['stock', '/stock/']];
const vis = (sel) => p.locator(sel + ' >> visible=true').first();
const trip = async (p) => {
  await vis('text=Select vehicle').click(); await p.keyboard.type('8962'); await p.waitForTimeout(400); await vis('[role=dialog] ul button').click();
  await vis('text=Select customer').click(); await p.keyboard.type('Patil'); await p.waitForTimeout(400); await vis('[role=dialog] ul button').click();
  await vis('#sec-material button:has-text("20 mm")').click(); await vis('#sec-material input').click(); await p.keyboard.type('4.5');
  await vis('#sec-payment button:has-text("Cash")').click(); await p.waitForTimeout(600); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
};
list.push(['trip', '/trips/new/', trip]);
for (const [n, path, fn] of list) if (!only.length || only.includes(n)) await shot(n, path, fn);
await b.close();
