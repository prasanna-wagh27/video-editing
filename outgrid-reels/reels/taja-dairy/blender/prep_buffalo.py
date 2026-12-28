"""Sculpts a Maharashtra dairy buffalo (mhais) from smooth-blended volumes -> assets/buffalo.npz. x = forward, metres."""
import numpy as np, os
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
H = float(os.environ.get('VOX', .010)); X = np.arange(-1.15, 1.80, H, np.float32); Y = np.arange(0, .62, H, np.float32); Z = np.arange(-.03, 1.56, H, np.float32); P = np.stack(np.meshgrid(X, Y, Z, indexing='ij'), -1)
def cone(a, ra, b, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b-a; t = np.clip(((P-a)@d)/(d@d), 0, 1); return np.linalg.norm(P-a-t[...,None]*d, axis=-1)-(ra+(rb-ra)*t)
def ell(c, r):
    q = (P-np.array(c, np.float32))/np.array(r, np.float32); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q/np.array(r, np.float32), axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-6)
def su(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def sub(a, b, k): return -su(-a, b, k)
D = cone((-.55,0,.99), .325, (.42,0,.95), .345)
for q, k in ((ell((-.05,0,.83), (.62,.425,.33)), .10), (ell((-.72,0,1.03), (.26,.25,.27)), .10), (ell((-.60,.23,1.25), (.09,.06,.045)), .09), (ell((-.93,.10,1.13), (.07,.06,.07)), .08), (ell((.50,.19,.92), (.25,.155,.36)), .10), (cone((-.5,0,1.31), .035, (.45,0,1.30), .05), .09),
             (cone((.55,0,.98), .27, (1.10,0,1.13), .155), .12), (cone((.62,0,.78), .16, (1.05,0,.98), .09), .10), (cone((1.12,0,1.19), .135, (1.50,0,.965), .082), .06), (ell((1.10,0,1.27), (.12,.12,.07)), .05), (ell((1.22,.095,1.185), (.075,.040,.045)), .03), (cone((1.12,.05,1.06), .075, (1.42,.02,.93), .05), .05), (ell((1.545,0,.955), (.075,.098,.076)), .045),
             (cone((.55,.21,.78), .135, (.56,.205,.46), .072), .09), (cone((.56,.205,.46), .068, (.55,.20,.15), .043), .03), (ell((.565,.205,.44), (.062,.060,.075)), .03), (ell((.555,.20,.13), (.056,.055,.05)), .03),
             (cone((-.66,.21,.88), .20, (-.58,.225,.62), .125), .10), (cone((-.58,.225,.62), .11, (-.80,.21,.43), .058), .07), (cone((-.80,.21,.43), .052, (-.74,.205,.15), .042), .03), (ell((-.735,.205,.13), (.056,.055,.05)), .03),
             (ell((-.40,.03,.57), (.19,.13,.13)), .07), (cone((-.33,.07,.48), .024, (-.33,.075,.40), .014), .02), (cone((-.48,.07,.48), .024, (-.48,.075,.40), .014), .02)): D = su(D, q, k)
for x, y in ((.57,.20),(-.72,.205)): D = su(D, np.maximum(cone((x-.01,y,.09), .052, (x+.012,y,.0), .072), -(P[...,2]-.0)), .012)
D = sub(D, ell((1.607,.048,.975), (.030,.017,.022)), .012); D = sub(D, ell((1.60,0,.915), (.09,.085,.006)), .010); D = sub(D, ell((1.245,.138,1.180), (.030,.016,.020)), .015)
D = sub(D, ell((-.30,.46,1.13), (.13,.10,.09)), .10)   # hollow in front of the hip
for i in range(5): D = D+.0045*np.exp(-((P[...,0]-(.18-.13*i+.10*(P[...,2]-.9)))/.028)**2)*np.clip((P[...,1]-.20)/.1, 0, 1)*np.exp(-((P[...,2]-.95)/.2)**2)   # ribs
rng = np.random.default_rng(1); n = gaussian_filter(rng.standard_normal(D.shape).astype(np.float32), 4); D = D+n/n.std()*.0012
D = np.concatenate([D[:,:0:-1], D], 1); y0 = -Y[-1]; v, f, _, _ = marching_cubes(D, 0, spacing=(H,)*3); v += np.array([X[0], y0, Z[0]]); w = np.zeros((0,3))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'); os.makedirs(out, exist_ok=True); np.savez_compressed(out+'/buffalo.npz', v=v.astype(np.float32), f=f.astype(np.int32)); print(len(v), len(f), v.min(0), v.max(0))
