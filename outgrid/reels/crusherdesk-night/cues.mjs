// Scene list + cue times + sound effects. Times come from timing.mjs (Whisper-aligned words of script_hi.txt).
// w(line, k): start (s) of word k of script_hi line `line` (0-based). CUT[i]: cut before line i.
import {CUT, END, WT} from './timing.mjs';

export const w = (i, k = 0) => WT[i][Math.min(k, WT[i].length - 1)][1];
const SC = [['hook', 0], ['call', 4], ['photo', 9], ['trips', 15], ['money', 21], ['half', 27], ['plants', 31], ['intro', 35], ['gate', 38], ['sync', 44],
  ['dash', 48], ['one', 56], ['nomore', 59], ['special', 64], ['cta', 69]];
const cutAt = ([, i]) => CUT[i];
export const OUTRO_LEN = 3.4;
export const OUTRO_AT = Math.round((END + 0.45) * 100) / 100;
export const TOTAL_S = OUTRO_AT + OUTRO_LEN;
export const SCENES = SC.map((e, n) => [e[0], n === 0 ? 0 : cutAt(e), n + 1 < SC.length ? cutAt(SC[n + 1]) : OUTRO_AT]).concat([['outro', OUTRO_AT, TOTAL_S]]);

export const K = {
  owner: w(1, 0), ratri: w(2, 1), kahani: w(3, 0),
  nine: w(4, 1), sup: w(5, 0), third: w(5, 1), quote: w(7, 0), quote2: w(8, 0),
  wa: w(10, 0), reg: w(11, 0), blur: w(12, 1), read: w(14, 0),
  hyva: w(16, 0), dumper: w(16, 2), tripsQ: w(17, 0), m20: w(18, 0), m10: w(18, 2), sand: w(19, 1), brasQ: w(20, 2),
  party: w(21, 1), rokh: w(22, 0), udhari: w(24, 0), talmel: w(26, 0),
  half1: w(27, 0), half2: w(28, 1), again: w(29, 1),
  two: w(32, 0), headache: w(33, 3), double: w(34, 1),
  desk: w(35, 1), gondhal: w(36, 2), band: w(37, 1),
  gate: w(38, 0), entry: w(39, 0), veh: w(40, 0), mat: w(41, 0), bras: w(42, 0), party2: w(43, 0),
  net: w(44, 1), lagech: w(45, 2), mobile: w(46, 1), dashb: w(47, 0),
  din: w(48, 0), trips2: w(49, 1), mal: w(50, 1), bras2: w(51, 1), rokh2: w(52, 1), udh2: w(54, 0), roy: w(55, 1),
  sagla: w(56, 0), ekach: w(57, 0), clear: w(58, 0),
  reg2: w(59, 1), photo2: w(60, 0), ratri2: w(61, 1), call2: w(63, 0),
  general: w(65, 0), nahi: w(65, 3), stone: w(66, 2), biz: w(67, 0), soft: w(68, 1),
  tumhala: w(69, 0), achuk: w(71, 0), mob: w(73, 0), comment: w(74, 2), crusher: w(75, 0),
};

const S = [
  [0.05, 'pop_lo', -6], [K.owner, 'pop'], [K.ratri, 'sparkle', -6],
  [K.nine, 'tick'], [K.third, 'pop_hi'], [K.quote, 'type', -7],
  [K.wa, 'pop'], [K.blur, 'pop'], [K.read, 'error', -5],
  [K.hyva, 'pop'], [K.dumper, 'pop'], [K.tripsQ, 'pop_hi'], [K.m20, 'pop'], [K.m10, 'pop'], [K.sand, 'pop'], [K.brasQ, 'pop_hi'],
  [K.rokh, 'cash', -4], [K.udhari, 'pop'], [K.talmel, 'stamp', -3],
  [K.half1, 'pop'], [K.again, 'tick', -4],
  [K.two, 'thud', -4], [K.double, 'error', -5],
  [K.desk - 0.4, 'riser', -7], [K.desk, 'sparkle', -3], [K.band, 'whoosh', -5],
  [K.entry, 'thud', -5], [K.veh, 'type', -7], [K.mat, 'tick', -4], [K.bras, 'type', -7], [K.party2, 'tick', -4],
  [K.lagech, 'whoosh', -5], [K.dashb, 'ding', -4],
  [K.trips2, 'pop'], [K.bras2, 'pop'], [K.rokh2, 'cash', -4], [K.udh2, 'pop'], [K.roy, 'pop'],
  [K.ekach, 'sparkle', -4],
  [K.reg2, 'error', -6], [K.call2, 'error', -6],
  [K.nahi, 'stamp', -4], [K.stone, 'pop_hi'],
  [K.comment, 'pop'], [K.crusher, 'pop_hi'],
  [OUTRO_AT + 0.05, 'whoosh'],
];
export const SFX = S.concat(SCENES.slice(1, -1).map(([, a]) => [Math.max(0, a - 0.1), 'swish', -7])).sort((a, b) => a[0] - b[0]);
