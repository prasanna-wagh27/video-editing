"""Women in kurti + leggings for the reel, recoloured from Rocketbox (MIT) adults f09 / f03. Writes people/{w21,w22,w23} next to the shared avatars."""
import numpy as np, os, shutil, glob
from PIL import Image
from scipy.ndimage import gaussian_filter
RB = '/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/Adults/'; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../jcb-hisab/blender/assets/people')
def go(k, src, top, leg, tint, code):
    d = f'{H}/{k}'; os.makedirs(d, exist_ok=True); s = RB+src; shutil.copy(f'{s}/Export/{src}.fbx', f'{d}/{k}.fbx')
    for part in ('head', 'body'):
        a = Image.open(f'{s}/Textures/{code}_{part}_color.tga').convert('RGB'); a.thumbnail((1024,1024), 1); x = np.asarray(a).astype(np.float32)/255; r, g, b = x[...,0], x[...,1], x[...,2]; mx = x.max(2); sat = (mx-x.min(2))/(mx+1e-5)
        skin = np.clip((r-g)*14, 0, 1)*np.clip((g-b)*16+.35, 0, 1)*np.clip((sat-.10)*7, 0, 1)*np.clip((mx-.30)*6, 0, 1); skin = gaussian_filter(skin, 1.5)[...,None]; lin = x**2.2; y = lin*(1-skin*.95)+lin*np.array(tint, np.float32)*skin*.95
        if part == 'head': hair = gaussian_filter(np.clip((.42-mx)*9, 0, 1), 2)[...,None]; y = y*(1-hair)+hair*lin.mean(2, keepdims=True)*np.array((.32,.28,.27))
        Image.fromarray((np.clip(y, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(f'{d}/{part}_color.jpg', quality=92); Image.open(f'{s}/Textures/{code}_{part}_normal.tga').convert('RGB').resize((1024,1024), 1).save(f'{d}/{part}_normal.jpg', quality=92)
    o = f'{s}/Textures/{code}_opacity_color.tga'
    if os.path.exists(o): a = Image.open(o); a.thumbnail((1024,1024), 1); a.save(f'{d}/opacity_color.png')
for a in (('w21','Female_Adult_09',0,0,(.55,.46,.38),'f009'), ('w22','Female_Adult_03',0,0,(.55,.46,.38),'f003')):
    a = list(a); a[-1] = os.path.basename(glob.glob(RB+a[1]+'/Textures/*_head_color.tga')[0]).split('_')[0]; go(*a); print(a)
# ---- kurti colours with a small block print
def lin(h): return np.array([int(h[i:i+2], 16)/255 for i in (1,3,5)], np.float32)**2.2
def dye(src, dst, base, motif, leg, kind):
    if src != dst: shutil.copytree(f'{H}/{src}', f'{H}/{dst}', dirs_exist_ok=True); os.replace(f'{H}/{dst}/{src}.fbx', f'{H}/{dst}/{dst}.fbx')
    x = np.asarray(Image.open(f'{RAW}/{src}.png')).astype(np.float32)/255; n = x.shape[0]; Y, X = np.mgrid[0:n,0:n]/n; l = x**2.2; lum = l.mean(2); mx = x.max(2); sat = (mx-x.min(2))/(mx+1e-5); skin = (x[...,0]-x[...,2] > .16)&(sat > .28)&(x[...,0] > x[...,1]+.05)&(x[...,1] > x[...,2])
    if kind == 9: top = ((X > .30)&(X < .70)&(Y < .92)|(Y > .285)&(Y < .515))&~skin | (Y > .90)&(X > .27)&(X < .73); legm = ((X < .305)|(X > .695))&(Y > .515)&(X > .0)&~top; ref = np.where(mx > .42, .55, .115)
    else: top = (X > .30)&(X < .70)&((Y < .27)|(Y > .50))&~skin | (Y > .255)&(Y < .53)&(np.abs(X-.5) < .33)&(np.hypot((X-.5)*1.0, Y-.42) > .085); legm = ((X < .305)|(X > .695))&(Y > .56); ref = np.where(skin, .28, .17)
    f = gaussian_filter(np.clip(lum/ref, .25, 1.9), 1.0); g = 1/40; u = (X % g)/g-.5; v = ((Y+(np.floor(X/g) % 2)*g/2) % g)/g-.5; m = (np.hypot(u, v) < .17)|((np.abs(u) < .05)&(np.abs(v) < .30)); col = np.where(m[...,None], lin(motif), lin(base)); a = gaussian_filter(top.astype(np.float32), 1.2)[...,None]; b = gaussian_filter(legm.astype(np.float32), 1.2)[...,None]*(1-a)
    y = l*(1-a-b)+a*col*np.clip(f, .3, 1.6)[...,None]+b*lin(leg)*np.clip(lum/.012, .45, 1.5)[...,None]; Image.fromarray((np.clip(y, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(f'{H}/{dst}/body_color.jpg', quality=92)
import tempfile; RAW = tempfile.mkdtemp()
for w in ('w21','w22'): Image.open(f'{H}/{w}/body_color.jpg').save(f'{RAW}/{w}.png')
dye('w21','w23','#d99a1e','#8c2f1c','#f0e6d2',9); dye('w21','w21','#a8244e','#f0c050','#efe3cc',9); dye('w22','w24','#2a8f6d','#f3dc8c','#243a5a',3); dye('w22','w22','#1f6fae','#f5f0e0','#f0ead8',3); shutil.rmtree(RAW)
