// Which second of the real app recording is on the phone at which second of the voice-over.
// clip = [voice_t, rec_in, rec_out, play_for_s]  plays rec_in..rec_out in play_for_s, then holds rec_out until the next clip.
export const FPS = 30, TOTAL_S = 54.2;
export const TRACKS = {
  main: [
    [8.6, 0.2, 0.2, 0.1],
    [10.1, 8.3, 9.4, 0.7],      // plant dropdown opens
    [12.05, 17.9, 18.7, 0.35],  // pick Chakan
    [12.5, 1.0, 6.1, 1.7],      // whole dashboard scrolls by
    [14.42, 161.6, 161.9, 0.3], // day total
    [18.6, 22.9, 25.6, 1.15],   // new trip, vehicle
    [19.75, 28.9, 29.6, 0.45],  // customer
    [20.2, 30.7, 31.5, 0.45],   // material
    [20.65, 32.7, 36.0, 0.85],  // 4 brass, amount fills in
    [21.5, 36.8, 37.5, 0.3],    // save
    [21.8, 38.8, 40.8, 1.6],    // saved
    [24.05, 49.4, 50.9, 0.8],   // trip detail, 4 brass
    [25.2, 52.6, 53.8, 0.35],   // edit sheet
    [25.6, 55.0, 56.7, 0.6],    // 4 -> 5
    [26.25, 56.8, 58.4, 0.35],  // reasons
    [26.7, 60.3, 61.5, 0.4],    // reason picked
    [27.5, 61.9, 63.5, 1.0],    // detail, 5 brass
    [29.35, 66.8, 68.0, 1.0],   // dues
    [32.3, 104.0, 106.7, 0.75], // 20,000
    [33.1, 107.5, 108.4, 0.4],  // UPI
    [33.7, 122.8, 123.0, 0.1],  // balance after
    [35.15, 112.1, 113.6, 1.0], // cash book
    [37.2, 162.8, 164.6, 0.8],  // more menu
    [42.4, 161.6, 161.9, 0.3],
  ],
  diesel: [[37.5, 134.6, 136.2, 0.75], [38.55, 140.3, 142.4, 1.0]],
  kharch: [[38.8, 153.0, 154.6, 0.6], [39.6, 158.2, 160.4, 1.0]],
  hajeri: [[40.2, 166.0, 168.0, 0.6], [41.1, 168.4, 169.3, 0.4]],
  pagar: [[41.4, 204.0, 205.7, 1.0]],
};
// single recorded moments used for the lifted-out pieces
export const FX = {plants: 9.4, day: 161.9, saved: 40.0, d4: 49.8, reason: 61.0, d5: 62.5, dues: 67.6, before: 92.0, after: 123.0, cash: 113.0};
export const srcFrame = (track, f) => {
  const t = f / FPS, L = TRACKS[track];
  const c = L.filter((x) => x[0] <= t + 1e-6).pop() || L[0];
  const k = Math.min(1, Math.max(0, (t - c[0]) / c[3]));
  return Math.round((c[1] + (c[2] - c[1]) * k) * 30);
};
export const fx = (k) => Math.round(FX[k] * 30);
export const needed = () => {
  const s = new Set(Object.keys(FX).map(fx));
  for (const k of Object.keys(TRACKS)) for (let f = 0; f < TOTAL_S * FPS; f++) s.add(srcFrame(k, f));
  return [...s].sort((a, b) => a - b);
};
