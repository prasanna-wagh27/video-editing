"""beats, loudness per 4 s and section changes of the song: beats.py m.wav"""
import sys, json, librosa, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
y, sr = librosa.load(sys.argv[1], sr=None); t, b = librosa.beat.beat_track(y=y, sr=sr, units='time'); print('tempo', t, 'beats', len(b), b[:6].round(2))
r = librosa.feature.rms(y=y)[0]; tr = librosa.times_like(r, sr=sr); S = np.abs(librosa.stft(y)); f = librosa.fft_frequencies(sr=sr); low = S[f < 150].mean(0); ch = librosa.feature.chroma_cqt(y=y, sr=sr); mf = librosa.feature.mfcc(y=y, sr=sr); n = min(ch.shape[1], mf.shape[1])
k = librosa.segment.agglomerative(np.vstack([librosa.util.normalize(mf[:, :n], axis=1)*2, ch[:, :n]]), 14); print('sections', librosa.frames_to_time(k, sr=sr).round(1))
for a in np.arange(0, len(y)/sr, 4): m = (tr >= a) & (tr < a+4); print(f'{a:5.0f}s rms {20*np.log10(r[m].mean()+1e-6):6.1f} low {low[m[:len(low)]].mean():6.2f}', '#'*int(r[m].mean()*120))
json.dump(dict(tempo=float(np.ravel(t)[0]), beats=b.tolist()), open('beats.json', 'w'))
