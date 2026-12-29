#!/usr/bin/env python3
"""Synthesized music bed (112 BPM, G-D-Em-C) + final mix with VO/SFX (public/mix.wav from scripts/sfx_mix.py).
usage (from a brand folder: outgrid/ or tarun-udyojak/): python3 reels/icecup-franchise/music.py  -> public/final.wav
Filtered intro under the hook, drop on the first cut (3.85 s), ducked under speech, fade at the end."""
import subprocess, wave, numpy as np
from scipy import signal
SR = 48000; D = 'reels/icecup-franchise'
TOTAL = 44.6; DROP = 3.85; BPM = 112; B = 60 / BPM
rng = np.random.default_rng(3)
N = int(TOTAL * SR); out = {k: np.zeros(N) for k in ('kick', 'clap', 'hat', 'bass', 'pluck', 'pad')}
def add(k, x, t):
    i = int(t * SR)
    if i >= N or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    out[k][i:i + len(x)] += x[:N - i]
def tt(d): return np.arange(int(d * SR)) / SR
def kick():
    t = tt(0.32); f = 48 + 110 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
def clap():
    t = tt(0.18); n = rng.standard_normal(len(t))
    n = signal.sosfilt(signal.butter(2, [900, 4000], 'band', fs=SR, output='sos'), n)
    e = np.exp(-t / 0.06) * (1 + 0.6 * np.exp(-((t - 0.012) % 0.011) / 0.002) * (t < 0.035))
    return n * e
def hat(open_=False):
    t = tt(0.12 if open_ else 0.04); n = signal.sosfilt(signal.butter(4, 7000, 'high', fs=SR, output='sos'), rng.standard_normal(len(t)))
    return n * np.exp(-t / (0.04 if open_ else 0.012))
def midi(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, d, det=0.0):
    t = tt(d); return sum(signal.sawtooth(2 * np.pi * f * (1 + dd) * t) for dd in (-det, 0, det)) / 3
CH = [[55, 59, 62], [50, 54, 57], [52, 55, 59], [48, 52, 55]]   # G D Em C (root midi in octave 3)
first = DROP - 8 * B * 4                 # bars aligned so a bar starts exactly at the drop
bar = 4 * B; k = 0; t0 = first
lp_pluck = signal.butter(2, 2600, 'low', fs=SR, output='sos')
while t0 < TOTAL:
    ch = CH[k % 4]
    if t0 + bar > 0:
        # pad
        pad = sum(saw(midi(n + 12), bar + 0.05, 0.004) for n in ch) / 3
        pad = signal.sosfilt(signal.butter(2, 1100, 'low', fs=SR, output='sos'), pad) * np.minimum(1, tt(bar + 0.05) / 0.08)
        add('pad', pad, t0)
        # pluck arpeggio (8ths)
        pat = [0, 1, 2, 1, 2, 0, 1, 2]
        for j, p in enumerate(pat):
            n = ch[p] + 24 + (12 if j in (4,) else 0)
            x = saw(midi(n), 0.3) * np.exp(-tt(0.3) / 0.09)
            add('pluck', signal.sosfilt(lp_pluck, x), t0 + j * B / 2)
        # bass on off-beats
        for j in range(4):
            x = np.sin(2 * np.pi * midi(ch[0] - 12) * tt(0.24)) + 0.3 * np.sin(4 * np.pi * midi(ch[0] - 12) * tt(0.24))
            add('bass', x * np.minimum(1, tt(0.24) / 0.01) * np.exp(-tt(0.24) / 0.14), t0 + j * B + B / 2)
        # drums
        for j in range(4):
            tb = t0 + j * B
            add('kick', kick(), tb)
            if j in (1, 3): add('clap', clap(), tb)
            add('hat', hat(j == 3), tb + B / 2)
            add('hat', hat() * 0.5, tb + B / 4 * 3)
    t0 += bar; k += 1
t = np.arange(N) / SR
pre = t < DROP
gain = {'kick': 0.9, 'clap': 0.35, 'hat': 0.16, 'bass': 0.5, 'pluck': 0.32, 'pad': 0.2}
for kk in ('kick', 'clap', 'hat', 'bass'): out[kk][pre] = 0          # intro: no drums/bass
mus = sum(out[kk] * g for kk, g in gain.items())
# intro low-pass that opens up into the drop
lp = signal.sosfilt(signal.butter(2, 650, 'low', fs=SR, output='sos'), mus)
w = np.clip((t - (DROP - 0.9)) / 0.9, 0, 1) ** 2
mus = np.where(pre, lp * (1 - w) + mus * w, mus)
mus *= np.clip((TOTAL - 0.2 - t) / 1.6, 0, 1)                          # fade at the end
mus *= np.minimum(1, t / 0.05)
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
vo = load(f'{D}/public/vo.mp3'); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
mix = load(f'{D}/public/mix.wav'); mix = np.pad(mix, (0, max(0, N - len(mix))))[:N]
speech = vo[np.abs(vo) > 0.02]; vrms = np.sqrt(np.mean(speech ** 2))
env = signal.sosfiltfilt(signal.butter(1, 4, 'low', fs=SR, output='sos'), np.abs(vo))
duck = 1 - 0.45 * np.clip(env / (vrms * 0.6), 0, 1)                   # ~ -5 dB under speech
mrms = np.sqrt(np.mean(mus[~pre] ** 2))
mus = mus / mrms * vrms * 10 ** (-15 / 20) * duck
mus[pre] *= 1.25                                                      # intro bed a touch louder (hook text, less speech)
y = mix + mus
pk = np.max(np.abs(y)); y = y * (0.89 / pk) if pk > 0.89 else y
with wave.open(f'{D}/public/final.wav', 'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([y, y], 1), -1, 1) * 32767).astype('<i2').tobytes())
print('music rms', 20 * np.log10(np.sqrt(np.mean(mus ** 2)) + 1e-9), 'vo rms', 20 * np.log10(vrms), 'peak', 20 * np.log10(np.max(np.abs(y))))
