// Scene list + cue times + sound effects. Times come from timing.mjs (Whisper-aligned words of script_hi.txt).
// w(line, k): start (s) of word k of script_hi line `line` (0-based). CUT[i]: cut before line i.
import {CUT, END, WT} from './timing.mjs';

export const w = (i, k = 0) => WT[i][Math.min(k, WT[i].length - 1)][1];

// [scene, first script line, tight?] tight = the line follows without a VO pause: cut just before its first word
const SC = [['hook', 0], ['day', 3], ['wrong', 6], ['net', 8], ['english', 9], ['diesel', 11], ['intro', 13], ['marathi', 17], ['entry', 19], ['offline', 22],
  ['receipt', 24], ['ledger', 28], ['home', 32], ['hide', 34], ['simple', 38], ['cta', 40]];
const cutAt = ([, i, tight]) => (tight ? Math.round((WT[i][0][1] - 0.12) * 100) / 100 : CUT[i]);
export const OUTRO_LEN = 3.2;
export const OUTRO_AT = Math.round((END + 0.45) * 100) / 100;
export const TOTAL_S = OUTRO_AT + OUTRO_LEN;
export const SCENES = SC.map((e, n) => [e[0], n === 0 ? 0 : cutAt(e), n + 1 < SC.length ? cutAt(SC[n + 1]) : OUTRO_AT]).concat([['outro', OUTRO_AT, TOTAL_S]]);

export const K = {
  tumcha: w(0, 0), plant: w(0, 3), paavti: w(1, 1), vahi: w(2, 1), ka: w(2, 3),
  gadya: w(3, 2), bras: w(4, 1), udhari: w(5, 3),
  pakka: w(6, 1), hishob: w(6, 2), chukto: w(7, 1),
  network: w(8, 1), nasta: w(8, 2),
  operator: w(9, 0), english: w(10, 0), jamat: w(10, 2),
  diesel: w(11, 1), kharch: w(11, 3), nondi: w(12, 1), sutat: w(12, 3),
  yachsathi: w(13, 0), maha: w(14, 0), malak: w(14, 1), banavla: w(15, 0), desk: w(16, 0),
  marathit: w(17, 1), sadha: w(18, 1),
  das: w(19, 2), gaadi: w(20, 0), grahak: w(20, 1), bras21: w(21, 0), entry: w(21, 1),
  internet: w(22, 0), offline: w(23, 1),
  save: w(24, 1), paavti25: w(25, 0), wa: w(25, 2), pathav: w(26, 0), print: w(27, 1),
  udhari28: w(28, 2), rokh: w(29, 1), boulder: w(30, 0), diesel31: w(31, 2),
  ghar: w(32, 2), phone: w(33, 1),
  operator34: w(34, 1), aakde: w(35, 1), click: w(36, 3), lapav: w(37, 1),
  vahipen: w(38, 0), soda: w(38, 1), sopa: w(39, 3),
  demo: w(40, 2), crusherW: w(41, 2), comment: w(41, 3), dm: w(42, 2),
};

const S = [
  [0.05, 'pop_lo', -6], [K.paavti, 'pop'], [K.vahi, 'pop'], [K.ka, 'pop_hi'],
  [K.gadya, 'pop'], [K.bras, 'pop'], [K.udhari, 'cash', -4],
  [K.chukto, 'stamp', -3],
  [K.network, 'error', -5],
  [K.english, 'type', -7], [K.jamat, 'error', -5],
  [K.diesel, 'pop'], [K.kharch, 'pop'], [K.sutat, 'whoosh', -6],
  [K.maha, 'pop'], [K.banavla, 'riser', -7], [K.desk, 'sparkle', -3],
  [K.marathit, 'pop_hi'], [K.sadha, 'pop'],
  [K.das, 'tick'], [K.gaadi, 'type', -6], [K.grahak, 'type', -6], [K.bras21, 'type', -6], [K.entry + 0.3, 'ding', -4],
  [K.internet, 'error', -6], [K.offline, 'ding', -4],
  [K.save, 'pop'], [K.wa, 'pop_hi'], [K.print, 'type', -5],
  [K.udhari28, 'pop'], [K.rokh, 'cash', -4], [K.boulder, 'pop'], [K.diesel31, 'pop'],
  [K.ghar, 'whoosh', -6], [K.phone, 'ding', -5],
  [K.click, 'tick', 0], [K.lapav, 'sparkle', -5],
  [K.vahipen, 'stamp', -4], [K.sopa, 'ding', -4],
  [K.crusherW, 'type', -6], [K.dm, 'pop_hi'],
  [OUTRO_AT + 0.05, 'whoosh'],
];
export const SFX = S.concat(SCENES.slice(1, -1).map(([, a]) => [Math.max(0, a - 0.1), 'swish', -7])).sort((a, b) => a[0] - b[0]);
