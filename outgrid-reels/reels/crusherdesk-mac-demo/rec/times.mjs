// word times from ../captions.js (Whisper alignment). T('phrase', after) = start (s) of the first word of that phrase after `after` s.
import fs from 'fs';
const src = fs.readFileSync(new URL('../captions.js', import.meta.url), 'utf8');
const CAPS = JSON.parse(src.match(/CAPS = (\[.*?\]);/s)[1]);
const norm = (w) => w.replace(/[*'"!?,.…:‘’“”()]/g, '').replace(/‍/g, '');
export const WORDS = CAPS.flatMap((c) => c.words.map((w) => ({w: norm(w.w), t: w.t / 30})));
export const T = (phrase, after = -1, nth = 0) => {
  const ps = phrase.split(/\s+/).map(norm);
  let k = 0;
  for (let i = 0; i < WORDS.length; i++) {
    if (WORDS[i].t < after) continue;
    if (ps.every((p, j) => WORDS[i + j] && WORDS[i + j].w === p)) { if (k++ === nth) return WORDS[i].t; }
  }
  throw new Error('phrase not found: ' + phrase);
};
// end time of a phrase's last word (≈ start of the next word)
export const Tend = (phrase, after = -1) => {
  const n = phrase.split(/\s+/).length, a = T(phrase, after);
  const i = WORDS.findIndex((w) => w.t === a);
  return WORDS[i + n] ? WORDS[i + n].t : a + 0.5 * n;
};
