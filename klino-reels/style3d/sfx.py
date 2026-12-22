"""Synthesised sound effects for the car format (no sample files): whoosh, pop, clink, tick, ding.
mix(vo, events, out_wav, end) decodes the VO, adds each cue quietly under it and writes a 44.1 kHz WAV."""
import subprocess, wave, math
import numpy as np
SR = 44100
def _env(n, a=0.01, r=None):
    t = np.arange(n)/SR; at = np.clip(t/a, 0, 1); dec = np.exp(-t/(r or (n/SR/4))); return at*dec
def _lp(x, k):   # simple one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k*(x[i]-acc); y[i] = acc
    return y
rng = np.random.default_rng(7)
def whoosh(d=0.32):
    n = int(SR*d); t = np.arange(n)/SR; x = rng.normal(0, 1, n)
    x = _lp(x, 0.18) - _lp(x, 0.02); env = np.sin(np.pi*np.clip(t/d, 0, 1))**2
    return x*env*0.9
def pop(f0=900, f1=280, d=0.09):
    n = int(SR*d); t = np.arange(n)/SR; f = f0+(f1-f0)*(t/d); ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*_env(n, 0.002, d/3)*0.8
def clink(d=0.35, base=2100):
    n = int(SR*d); t = np.arange(n)/SR
    x = sum(a*np.sin(2*np.pi*f*t) for f, a in ((base, 1), (base*1.62, 0.6), (base*2.47, 0.4), (base*3.1, 0.25)))
    return x*_env(n, 0.001, 0.07)*0.35
def tick(d=0.05):
    n = int(SR*d); t = np.arange(n)/SR; return (np.sin(2*np.pi*1500*t)*0.6+rng.normal(0, 0.3, n))*_env(n, 0.0005, 0.008)*0.7
def ding(d=0.7):
    n = int(SR*d); t = np.arange(n)/SR
    return (np.sin(2*np.pi*1318.5*t)+0.7*np.sin(2*np.pi*1760*t)*(t > 0.09))*_env(n, 0.003, 0.18)*0.35
KINDS = {'whoosh': (whoosh, 0.10), 'pop': (pop, 0.16), 'clink': (clink, 0.22), 'tick': (tick, 0.10), 'ding': (ding, 0.16)}
def mix(vo, events, out_wav, end):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vo, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, 'f4').astype('f8'); n = int(end*SR)+SR; out = np.zeros(n); out[:len(v)] += v
    cache = {}
    for t, kind in events:
        if kind not in cache: fn, g = KINDS[kind]; cache[kind] = fn()*g
        s = cache[kind]; i = int(t*SR)
        if i < 0 or i >= n: continue
        j = min(n, i+len(s)); out[i:j] += s[:j-i]
    pk = np.abs(out).max()
    if pk > 0.97: out *= 0.97/pk
    st = (np.clip(out, -1, 1)*32767).astype('<i2')
    with wave.open(out_wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return pk
