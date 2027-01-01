"""one rock-into-water splash, simulated once and cached (metres, rock about 2 m wide, 11 m/s). Liquid leaves the rim of the hole as a sheet,
gravity and air drag act on every parcel by its size, the sheet tears into drops, drops into mist, everything falls back; later the thin jet from the middle.
python3 splash.py <cache dir>   ->  NNN.npz per frame at 30 fps: sheet mesh (sv, sf), drops (p, r), mist (m, mr), velocities"""
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter, map_coordinates
NF = 78; SUB = 4; G = 9.81
def smooth_noise(q, shape, s): a = gaussian_filter(q.normal(size=shape), s, mode='wrap'); return a/a.std()
def make(out):
    from skimage.measure import marching_cubes
    os.makedirs(out, exist_ok=True); q = np.random.default_rng(11); N = 900000
    th = q.uniform(0, 1, N); te = q.power(1.25, N)*.27; u = te/.27; NT, NE = 720, 90                       # angle, moment of leaving
    f = lambda a: map_coordinates(a, [th*NT, u*(NE-1)], order=1, mode='grid-wrap')
    big = f(smooth_noise(q, (NT, NE), (60, 30))); mid = f(smooth_noise(q, (NT, NE), (13, 22))); fin = f(smooth_noise(q, (NT, NE), (4, 9)))
    k = np.clip(.72+.20*big+.17*mid+.10*fin, .12, 1.5); k = k**1.35; a = th*2*np.pi; lean = 1+.32*np.cos(a-.6)
    r0 = .80+3.0*te+.03*q.normal(size=N); d = 10**q.normal(-1.62, .24, N); d = np.clip(d, .006, .085)     # parcel radius
    vz = (1.5+8.4*(1-u)**.75)*k*(1+.10*q.normal(size=N)*u); vr = (1.3+2.9*(1-u)**.5)*(.55+.55*k)*lean; sw = .5*mid
    P = np.stack([r0*np.cos(a), r0*np.sin(a), np.zeros(N)], 1); V = np.stack([vr*np.cos(a)-sw*np.sin(a), vr*np.sin(a)+sw*np.cos(a), vz], 1); tur = q.normal(size=(N, 3)); V += tur*(.16+.05/d[:, None]*.1)
    nj = 90000; aj = q.uniform(0, 6.283, nj); tj = .42+q.uniform(0, .34, nj); rj = .30*np.sqrt(q.random(nj))*(1-(tj-.42)*1.2); vj = (7.6*(1-(tj-.42)/.40)**.7)*q.uniform(.86, 1.05, nj)                    # jet
    P = np.r_[P, np.stack([rj*np.cos(aj), rj*np.sin(aj), np.zeros(nj)], 1)]; V = np.r_[V, np.stack([.5*rj*np.cos(aj)+.25, .5*rj*np.sin(aj), vj], 1)+q.normal(0, .12, (nj, 3))]; te = np.r_[te, tj]; d = np.r_[d, np.clip(10**q.normal(-1.5, .22, nj), .008, .09)]; n0 = N; N += nj
    nm = 420000; im = q.integers(0, n0, nm); tm = te[im]+q.uniform(.04, .55, nm); mist_on = np.zeros(nm, bool); MP = np.zeros((nm, 3)); MV = np.zeros((nm, 3)); md = np.clip(10**q.normal(-2.25, .16, nm), .003, .012)
    gone = np.zeros(N, bool); dt = 1/30/SUB; ed = smooth_noise(q, (64, 64, 64), 3.0), smooth_noise(q, (64, 64, 64), 3.0), smooth_noise(q, (64, 64, 64), 3.0)
    def eddy(p): c = (p*7+20).T % 64; return np.stack([map_coordinates(e, c, order=1, mode='grid-wrap') for e in ed], 1)
    for fr in range(NF):
        t = fr/30
        for s in range(SUB):
            tt = t+s*dt; on = (te <= tt)&~gone; v = V[on]; sp = np.linalg.norm(v, axis=1, keepdims=True); cd = .00046/d[on][:, None]; V[on] = v*(1/(1+cd*sp*dt*9))+np.array([0, 0, -G])*dt; P[on] += V[on]*dt
            born = (tm <= tt)&~mist_on; j = im[born]; MP[born] = P[j]; MV[born] = V[j]*.62; mist_on |= born; w = mist_on; MV[w] += (np.array([.55, 0, -1.9])-MV[w])*dt*2.6; MP[w] += MV[w]*dt
            if s == 0 and w.any(): MP[w] += eddy(MP[w])*.016; V[on] += eddy(P[on])*(.10*np.clip((tt-te[on])/.5, 0, 1)*np.clip(.02/d[on], .2, 2))[:, None]
            gone |= (P[:, 2] < -.12)&(te < tt-.05)
        on = (te <= t+1/30)&~gone; x = P[on]; age = t-te[on]; S = np.zeros((0, 3), np.float32); F = np.zeros((0, 3), np.int32); keep = np.ones(len(x), bool)
        if len(x) > 3000:                                                    # where the parcels are still dense they are one sheet of water
            h = .055; lo = x.min(0)-.3; lo[2] = -.35; n = np.minimum(((x.max(0)+.3-lo)/h).astype(int)+1, 190); g = np.zeros(n, np.float32); i = ((x-lo)/h); ii = np.clip(i.astype(int), 0, n-1); np.add.at(g, tuple(ii.T), (d[on]/.024)**2*.47); g = gaussian_filter(g, 1.05); lv = .62
            if g.max() > lv*1.2:
                S, F, _, _ = marching_cubes(g, lv); inside = map_coordinates(g, i.T, order=1) > lv*1.7; keep = ~inside|(q.random(len(x)) < .30); S = (S+.5)*h+lo; S = S.astype(np.float32)
        y = x[keep]; rr = d[on][keep]; z = mist_on&(MP[:, 2] > 0); fade = np.clip((t-tm[z])/1.5, 0, 1); zz = q.random(z.sum()) < 1-fade**1.5 if False else (np.arange(nm)[z]*.6180339 % 1) < 1-fade**1.5; M = MP[z][zz]
        np.savez(f'{out}/{fr:03d}.npz', sv=S, sf=F.astype(np.int32), p=y.astype(np.float32), r=(np.clip(rr*.30, .0035, .020)).astype(np.float32), v=V[on][keep].astype(np.float32), m=M.astype(np.float32), mr=md[z][zz].astype(np.float32), mv=MV[z][zz].astype(np.float32))
        if fr % 10 == 0: print(fr, 'sheet', len(F), 'drops', len(y), 'mist', len(M), 'top %.1f' % (x[:, 2].max() if len(x) else 0), flush=True)
if __name__ == '__main__': make(sys.argv[1])
