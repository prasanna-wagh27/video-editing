"""kaka2 = middle-aged relative in shirt + trousers: copy of v14 with brown skin, dark hair, moustache, brown eyes. usage: python3 prep_kaka2.py"""
import os, shutil, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
H = os.path.dirname(os.path.abspath(__file__))+'/assets/people'; D = H+'/kaka2'; os.makedirs(D, exist_ok=True); shutil.copy(H+'/v14/v14.fbx', D+'/kaka2.fbx')
for f in ('head_normal.jpg', 'body_normal.jpg', 'opacity_color.png'):
    if os.path.exists(f'{H}/v14/{f}'): shutil.copy(f'{H}/v14/{f}', D)
load = lambda p: (np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255)**2.2
def save(p, x): Image.fromarray((np.clip(x, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(p, quality=94)
Y, X = np.mgrid[0:1024, 0:1024].astype(np.float32); SK = np.array((.66, .53, .43), np.float32); rng = np.random.default_rng(3)
x = load(H+'/v14/head_color.jpg'); lum = (x**(1/2.2)).mean(2); face = (Y < 860) & ~((X < 240) & (Y > 580)) & ~((X < 370) & (Y > 850))
hair = np.clip((.36-lum)*9, 0, 1)*((Y < 500) & ((X < 330) | (X > 694) | (Y < 150))); hair = G(hair, 1.2)[..., None]
skin = (face & (lum > .02)).astype(np.float32)[..., None]*(1-hair); x = x*(1-skin)+x*SK*skin
x = x*(1-hair)+hair*(x.mean(2, keepdims=True)*np.array((.42, .38, .36)))
brow = sum(np.exp(-(((X-cx)/52)**4)-((Y-(256+.0016*(X-cx)**2))/9)**2) for cx in (452, 572))
u = np.abs(X-513)/66; top = 371+14*u**2; bot = 398+15*u**1.6; mo = np.clip((Y-top)/4, 0, 1)*np.clip((bot-Y)/4, 0, 1)*np.clip((1-u)*7, 0, 1)*(1-.45*np.exp(-((X-513)/3.5)**2))
st = G(rng.standard_normal((1024, 1024)), (3.2, .55)); st = np.clip(.5+st/st.std()*.32, 0, 1)
m = np.clip(G(mo, 1.3)*(.88+.24*st), 0, .985)[..., None]; x = x*(1-m)+m*(np.array((.007, .006, .0055))*(1+1.5*st[..., None]))
b = np.clip(brow*.72*(.7+.5*st), 0, .8)[..., None]; x = x*(1-b)+b*np.array((.018, .013, .011))
e = load(H+'/sachin/head_color.jpg'); x[864:, 200:362] = e[864:, 200:362]; save(D+'/head_color.jpg', x)
x = load(H+'/v14/body_color.jpg'); s = x**(1/2.2); sk = np.clip((s[..., 0]-s[..., 2])*10-.6, 0, 1)*(Y > 855)*((X < 240) | (X > 775)); sk = G(sk.astype(np.float32), 1.5)[..., None]; x = x*(1-sk)+x*SK*sk
sh = ((s.max(2)-s.min(2) < .07) & (s.max(2) > .16)).astype(np.float32); sh = G(sh, 1.5)[..., None]; x = x*(1-sh)+sh*x*np.array((.80, 1.10, 1.52)); save(D+'/body_color.jpg', x)   # light blue shirt
