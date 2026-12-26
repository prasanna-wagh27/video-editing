// cover scene (blender/cover.py) + title -> out/masala_brand_cover.jpg. node cover/build.mjs
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
import path from 'path'; import { fileURLToPath } from 'url'; import fs from 'fs';
const D = path.dirname(fileURLToPath(import.meta.url)), F = path.resolve(D, '../../jcb-hisab/blender/assets/fonts');
const html = `<style>@font-face{font-family:A;src:url(file://${F}/Anek-500.ttf);font-weight:500}@font-face{font-family:A;src:url(file://${F}/Anek-700.ttf);font-weight:700}
*{margin:0}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:A;color:#fff;text-align:center}img,.g{position:absolute;inset:0;width:1080px;height:1920px}img{filter:contrast(1.10) saturate(1.10) brightness(1.06)}
.f{filter:contrast(1.04) saturate(.98) brightness(1.62);-webkit-mask-image:radial-gradient(ellipse 210px 250px at 510px 770px,#000 35%,transparent 100%)}.g{background:linear-gradient(180deg,rgba(9,12,17,.90) 0,rgba(9,12,17,.84) 24%,rgba(9,12,17,.50) 32%,rgba(9,12,17,0) 43%),radial-gradient(75% 60% at 50% 58%,rgba(9,12,17,0) 60%,rgba(9,12,17,.55) 100%)}
.t{position:absolute;left:0;right:0;top:296px;white-space:nowrap}.a{font-weight:700;font-size:82px;line-height:1.25}.b{font-weight:700;font-size:117px;line-height:1.25;color:#ffd25a}.n{position:absolute;left:0;right:0;top:1748px;font-weight:500;font-size:34px;text-shadow:0 1px 8px #000a}</style>
<img src="file://${D}/scene.png"><img class=f src="file://${D}/scene.png"><div class=g></div><div class=t><div class=a>₹१५ लाखांचं लोन पास,</div><div class=b>तरी चेक का फाडला?</div></div><div class=n>Tarun Udyojak</div>`;
fs.writeFileSync(D + '/_c.html', '<meta charset=utf8>' + html); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + D + '/_c.html'); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: D + '/../out/masala_brand_cover.jpg', type: 'jpeg', quality: 95 });
console.log(await p.evaluate(() => [...document.querySelectorAll('.a,.b')].map(e => { const r = document.createRange(); r.selectNodeContents(e); const q = r.getBoundingClientRect(); return [q.left, q.right, q.top, q.bottom].map(Math.round) }))); await b.close(); fs.unlinkSync(D + '/_c.html');
