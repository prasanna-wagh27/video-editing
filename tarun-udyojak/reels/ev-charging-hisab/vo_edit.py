"""audio/vo_raw.mp3 -> audio/vo.mp3: pauses trimmed, 1.15x at the same pitch, -15 LUFS. usage: python3 vo_edit.py (TEMPO=1.15)"""
import os, re, subprocess, tempfile
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; TEMPO = float(os.environ.get('TEMPO', 1.15)); src = H+'/audio/vo_raw.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src, '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = []
for a, b in zip([float(v) for v in re.findall(r'silence_start: ([0-9.]+)', o)], [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', o)]):
    keep = .24 if b-a > .33 else .14                     # sentence end or comma
    if b-a > keep and b < len(x)/SR-.05: cuts.append((a+keep*.45, b-keep*.55))
F = int(.004*SR); parts, p = [], 0.
for a, b in cuts+[(len(x)/SR, 0)]: s = x[int(p*SR):int(a*SR)].copy(); s[:F] *= np.linspace(0, 1, F); s[-F:] *= np.linspace(1, 0, F); parts.append(s); p = b
y = np.concatenate(parts); t = tempfile.NamedTemporaryFile(suffix='.f32', delete=False); t.write(y.astype(np.float32).tobytes()); t.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', t.name, '-af', f'rubberband=tempo={TEMPO}:pitchq=quality:transients=crisp:window=short,highpass=f=70,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-18dB:ratio=2.5:attack=6:release=90:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7', '-ar', '48000', '-b:a', '192k', H+'/audio/vo.mp3'], check=True); os.remove(t.name)
print(f'raw {len(x)/SR:.1f} s, {len(cuts)} pauses trimmed -> {len(y)/SR:.1f} s, x{TEMPO} ->', subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', H+'/audio/vo.mp3'], text=True).strip(), 's')
