"""Slow-motion milk crown around a landing bottle (or a burst milk bag): ballistic particles with grid velocity smoothing, surfaced with marching cubes.
One mesh per frame -> assets/<name>/fNNN.npz. usage: prep_splash.py crown|burst [frames] [part/parts]"""
import sys, os, numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); K = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 70; pt, pn = [int(q) for q in sys.argv[3].split('/')] if len(sys.argv) > 3 else (0, 1)
r = np.random.default_rng(4); h = .0026; L = .40; ZT = .46; G = 9.81; nx = int(2*L/h); nz = int(ZT/h)
crown = K == 'crown'; dt = .0040 if crown else .0062; M = 60000 if crown else 52000
th = r.uniform(0, 2*np.pi, M); u = r.random(M); lob = lambda t, n, p, s: np.maximum(0, np.cos(t*n/2+p))**s
fing = .52+.30*lob(th, 9, .4, 6)+.26*lob(th, 13, 1.9, 8)+.20*lob(th, 5, 2.6, 4)+.10*np.sin(3*th+1)
if crown:
    T = .055*u**1.2; vz = 2.55*fing*(1-.80*(T/.055)**.8)*(1+.05*r.standard_normal(M)); vr = (.46+.34*fing)*(1-.25*T/.055)*(1+.05*r.standard_normal(M)); r0 = .046+.010*r.random(M); z0 = .004+.006*r.random(M); vt = .10*np.sin(7*th)+.03*r.standard_normal(M)
else:
    T = .05*u; q = r.random(M); vz = 1.55*fing*(q**1.4)*(1+.10*r.standard_normal(M)); vr = (.55+.75*(1-q))*fing*1.5*(1+.10*r.standard_normal(M)); r0 = .07*np.sqrt(r.random(M)); z0 = .01+.05*r.random(M); vt = .12*np.sin(5*th)+.05*r.standard_normal(M)
c, s = np.cos(th), np.sin(th); X0 = np.stack([r0*c, r0*s, z0], 1); V0 = np.stack([vr*c-vt*s, vr*s+vt*c, vz], 1)
# puddle outline
def puddle(R, seed=3):
    a = np.linspace(0, 2*np.pi, 721)[:-1]; q = np.random.default_rng(seed); k = 1+sum(q.uniform(.02,.07)*np.sin(n*a+q.uniform(0,6)) for n in (2,3,5,7,9)); g = (np.arange(nx)+.5)*h-L; x, y = np.meshgrid(g, g, indexing='ij'); rr = np.hypot(x, y); aa = np.arctan2(y, x) % (2*np.pi); return np.interp(aa, a, R*k)-rr
out = f'{HERE}/assets/splash'; os.makedirs(out, exist_ok=True)
for f in range(1, N+1):
    if f % pn != pt: continue
    t = f*dt; a = t-T; on = a > 0; a = a[on]; x = X0[on]; v = V0[on]; drag = 1-.35*np.minimum(a, .6); p = x+v*(a*drag)[:,None]; p[:,2] = x[:,2]+v[:,2]*a*np.minimum(1, drag+.12)-.5*G*a*a
    land = p[:,2] < .0; tl = np.zeros(len(p))+a
    if land.any():   # landed milk stops where it hits, slides a little
        vz = v[land,2]; ta = (vz+np.sqrt(vz*vz+2*G*x[land,2]))/G; ta = np.minimum(ta, a[land]); d2 = 1-.35*np.minimum(ta, .6); sl = .018*(1-np.exp(-(a[land]-ta)/.05)); xy = x[land,:2]+v[land,:2]*(ta*d2)[:,None]; n_ = np.linalg.norm(v[land,:2], axis=1)+1e-5; p[land,:2] = xy+v[land,:2]/n_[:,None]*sl[:,None]; p[land,2] = .0005
    # pull particles together into strands: move towards the locally smoothed density ridge
    def grid(p, sg):
        q = np.stack([(p[:,0]+L)/h, (p[:,1]+L)/h, p[:,2]/h], 1)-.5; i = np.floor(q).astype(int); w = q-i; g = np.zeros((nx,nx,nz), np.float32)
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1):
                    j = i+(dx,dy,dz); ok = ((j >= 0)&(j < (nx,nx,nz))).all(1); wt = (w[:,0] if dx else 1-w[:,0])*(w[:,1] if dy else 1-w[:,1])*(w[:,2] if dz else 1-w[:,2]); np.add.at(g, tuple(j[ok].T), wt[ok])
        return gaussian_filter(g, sg), q
    for it in range(3):
        g, q = grid(p, 3.2); air = p[:,2] > .004; lg = np.log(g+.004); D = np.stack([map_coordinates(np.gradient(lg, axis=k), q[air].T, order=1, mode='nearest') for k in range(3)], 1); ln = np.linalg.norm(D, axis=1, keepdims=True); p[air] += D/np.maximum(ln, .12)*h*.55*min(1, t/.12)
    g, _ = grid(p, 1.25); g[:,:,:1] = np.maximum(g[:,:,:1], 0)
    if crown: R = .05+.10*(1-np.exp(-t/.10))
    else: R = .06+.17*(1-np.exp(-t/.09))
    e = np.clip(puddle(R)/.010, 0, 1); hgt = .0045*np.sqrt(np.clip(1-(1-e)**2, 0, 1)); z = (np.arange(nz)+.5)*h; g = np.maximum(g, .9*np.clip(.5+(hgt[:,:,None]-z)/(h*1.6), 0, 1)*(e[:,:,None] > 0)); g = np.pad(g, 1)
    v_, t_, _, _ = marching_cubes(g, .40, spacing=(h,)*3); v_ += (-L-h*.5, -L-h*.5, -h*.5); np.savez_compressed(f'{out}/f{f:03d}.npz', v=v_.astype(np.float16), t=t_.astype(np.int32)); print(f, len(v_), v_[:,2].max().round(3), flush=True)
