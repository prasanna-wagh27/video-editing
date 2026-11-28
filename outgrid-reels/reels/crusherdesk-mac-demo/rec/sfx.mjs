// Builds ../sfx.json for scripts/sfx_mix.py: real mouse clicks + keystrokes from the recorder logs, plus graphic accents.
import fs from 'fs';
const D = new URL('../', import.meta.url).pathname;
const {K, SEC} = JSON.parse(fs.readFileSync(D + 'cues.json', 'utf8'));
const cues = [];
for (const name of ['dash', 'trip', 'weigh', 'trips', 'cust', 'roy', 'cash', 'stock', 'rep', 'set', 'off']) {
  const L = JSON.parse(fs.readFileSync(`${D}public/clips/${name}.json`, 'utf8'));
  for (const e of L.log) {
    const t = L.T0 + e.t;
    if (t < SEC[name][0] || t > SEC[name][1] + 0.3) continue;
    if (e.label === 'click') cues.push([+(t + 0.02).toFixed(3), 'click', -1]);
    if (e.label === 'key') cues.push([+t.toFixed(3), 'key', -7]);
  }
}
// omnibox typing (drawn in reel.jsx: 'app.crusherdesk.in' between MAC_A+0.55 and appOpen-0.6) + Enter
const a = SEC.dash[0] + 0.55, b = K.appOpen - 0.6, n = 'app.crusherdesk.in'.length;
for (let i = 1; i <= n; i++) cues.push([+(a + ((b - a) * i) / n - 0.02).toFixed(3), 'key', -8]);
cues.push([+(K.appOpen - 0.45).toFixed(3), 'key', -4]);
// hook
cues.push([0.05, 'pop_lo', -4]);
for (const t of [K.chalan, K.pass, K.rokh, K.udhari]) cues.push([t - 0.1, 'pop', -6]);
for (const t of [K.vahya, K.pavtya, K.mobile]) cues.push([t - 0.08, 'pop_hi', -6]);
cues.push([K.scatter, 'swish', -6], [K.nomatch, 'stamp', -3], [K.brand - 0.25, 'sparkle', -6], [K.ekach - 0.4, 'whoosh', -4], [SEC.dash[0] + 0.05, 'swish', -8]);
// graphics inside the demo
cues.push([K.print + 0.5, 'printer', -2], [K.waChallan + 0.9, 'ding', -5], [K.waStmt + 1.1, 'ding', -5], [K.dl + 0.75, 'pop_hi', -8]);
// devices + outro
cues.push([K.devices - 0.1, 'whoosh', -5], [K.recap - 0.3, 'whoosh', -5]);
for (const t of [K.recap, K.rV, K.rR, K.rU, K.rC, K.rS]) cues.push([t - 0.1, 'pop', -6]);
cues.push([K.ekach2, 'swish', -5], [K.brand2 - 0.3, 'sparkle', -4], [K.demo - 0.3, 'pop_lo', -4]);
cues.sort((x, y) => x[0] - y[0]);
fs.writeFileSync(D + 'sfx.json', JSON.stringify({cues}));
console.log(cues.length, 'sfx cues');
