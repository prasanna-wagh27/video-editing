"""Hero avatar of the masala-brand reel: Rocketbox v08 with a mustard shirt, warm brown skin, dark hair and brown eyes -> assets/people/h08"""
import os, shutil, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
P = os.path.dirname(os.path.abspath(__file__))+'/../../jcb-hisab/blender/assets/people'; S, H = P+'/v08', P+'/h08'; os.makedirs(H, exist_ok=True)
for f in os.listdir(S): shutil.copy(f'{S}/{f}', f'{H}/{f.replace("v08", "h08")}')
def load(p): return np.asarray(Image.open(f'{S}/{p}_color.jpg').convert('RGB')).astype(np.float32)/255
def skin(x, amt, tint):
    r, g, b = x[..., 0], x[..., 1], x[..., 2]; mx, mn = x.max(2), x.min(2); sat = (mx-mn)/(mx+1e-5)
    m = np.clip((r-g)*14, 0, 1)*np.clip((g-b)*16+.35, 0, 1)*np.clip((sat-.10)*7, 0, 1)*np.clip((mx-.12)*6, 0, 1); m = gaussian_filter(m, 1.5)[..., None]*amt; l = x**2.2; return np.clip(l*(1-m)+l*np.array(tint, np.float32)*m, 0, 1)**(1/2.2)
x = load('body'); lum = x.mean(2); m = np.clip((x[..., 2]-x[..., 0]-.045)*14, 0, 1)*np.clip((lum-.36)*8, 0, 1); m = gaussian_filter(m, 1.0)[..., None]
sh = np.clip((lum/.76)[..., None], 0, 1.25)**1.25*np.array([.74, .53, .17], np.float32); y = skin(x, .95, (.80, .69, .58)); y = y*(1-m)+sh*m; Image.fromarray((np.clip(y, 0, 1)*255).astype(np.uint8)).save(H+'/body_color.jpg', quality=93)
x = load('head'); h, w = x.shape[:2]; lum = x.mean(2); y = skin(x, .95, (.80, .69, .58)); Y, X = np.mgrid[0:h, 0:w]; Y = Y/h; X = X/w
hair = np.clip((.42-lum)*7, 0, 1)*np.clip((.50-Y)*20, 0, 1); hair *= 1-((X > .35) & (X < .65) & (Y > .19)); hair = gaussian_filter(hair, 1.2)[..., None]; y = y*(1-hair*.72)
e = np.clip(1-np.hypot((X-.263)/.022, (Y-.932)/.022), 0, 1)[..., None]; e = np.clip(e*4, 0, 1); y = y*(1-e)+(lum[..., None]*np.array([.62, .36, .20], np.float32))*e
Image.fromarray((np.clip(y, 0, 1)*255).astype(np.uint8)).save(H+'/head_color.jpg', quality=93)
# two women customers from the full Rocketbox checkout: python3 prep_hero.py <Microsoft-Rocketbox/Assets>
import sys, glob
if len(sys.argv) > 1:
    for k, src, hue in (('w01', 'Professions/Medical_Female_01', (.62, .06, .24)), ('w02b', 'Adults/Female_Adult_09', (.07, .36, .33))):
        A, H = f'{sys.argv[1]}/Avatars/{src}', f'{P}/{k}'; os.makedirs(H, exist_ok=True); shutil.copy(next(f for f in glob.glob(A+'/Export/*.fbx') if 'facial' not in f), f'{H}/{k}.fbx')
        for f in glob.glob(A+'/Textures/*'):
            q = os.path.basename(f).split('_', 1)[1].rsplit('.', 1)[0]; im = Image.open(f)
            if 'opacity' in q and 'color' in q: im.convert('RGBA').save(f'{H}/opacity_color.png')
            elif 'normal' in q and 'opacity' not in q: im = im.convert('RGB'); im.thumbnail((1024, 1024), 1); im.save(f'{H}/{q}.jpg', quality=92)
            elif q in ('body_color', 'head_color'):
                im = im.convert('RGB'); im.thumbnail((1024, 1024), 1); x = np.asarray(im).astype(np.float32)/255; y = skin(x, .8, (.60, .50, .42))
                h, w = x.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; Y = Y/h; X = X/w; lum = x.mean(2); sat = x.max(2)-x.min(2); ms = lambda c: gaussian_filter(c.astype(np.float32), 1.2)[..., None]
                if q == 'body_color' and k == 'w01':   # tunic -> maroon kurti with gold motifs and a gold placket, trousers stay cream
                    t = ms((X > .285) & (X < .715) & (lum > .42) & (sat < .10)); st = ms((X > .46) & (X < .54) & (Y > .48) & (Y < .84) & (x[..., 2] > x[..., 0]+.04)); K = np.clip(lum/.86, 0, 1.15)[..., None]
                    gx, gy = (X*26) % 1-.5, ((Y*26)+.5*(np.floor(X*26) % 2)) % 1-.5; dot = ms(np.hypot(gx, gy) < .17); cloth = K**1.3*(np.array(hue, np.float32)*(1-dot)+np.array([.86, .62, .20], np.float32)*dot)
                    y = y*(1-t)+cloth*t; y = y*(1-st)+np.array([.80, .56, .18], np.float32)*(lum[..., None]/.55)*st
                elif q == 'body_color': t = ms((lum > .22) & (lum < .60) & (x[..., 0] > x[..., 2]+.05) & (sat < .20)); y = y*(1-t)+np.array(hue, np.float32)*(lum[..., None]/.38)**1.1*t
                elif k == 'w01': d = ms(np.hypot((X-.4935), (Y-.262)*h/w) < .0065); y = y*(1-d)+np.array([.55, .02, .04], np.float32)*d
                Image.fromarray((np.clip(y, 0, 1)*255).astype(np.uint8)).save(f'{H}/{q}.jpg', quality=92)
# men in everyday Maharashtrian clothes: shopkeeper (cream sadara shirt, jeans, moustache), T-shirt customers, machine seller in a shirt
if len(sys.argv) > 1:
    for k, src in (('dukandar', 'Adults/Male_Adult_11'), ('cust1', 'Adults/Male_Adult_16'), ('cust2', 'Adults/Male_Adult_06'), ('seller', 'Professions/Business_Male_07')):
        A, H = f'{sys.argv[1]}/Avatars/{src}', f'{P}/{k}'; os.makedirs(H, exist_ok=True); shutil.copy(next(f for f in glob.glob(A+'/Export/*.fbx') if 'facial' not in f), f'{H}/{k}.fbx')
        for f in glob.glob(A+'/Textures/*'):
            q = os.path.basename(f).split('_', 1)[1].rsplit('.', 1)[0]
            if q == 'opacity_color':
                im = Image.open(f).convert('RGBA'); z = np.asarray(im).astype(np.float32); z[..., :3] *= .35; Image.fromarray(z.astype(np.uint8)).save(f'{H}/opacity_color.png'); continue   # dark hair cards
            if q not in ('body_color', 'head_color', 'body_normal', 'head_normal'): continue
            im = Image.open(f).convert('RGB'); im.thumbnail((1024, 1024), 1)
            if 'normal' in q: im.save(f'{H}/{q}.jpg', quality=92); continue
            x = np.asarray(im).astype(np.float32)/255; h, w = x.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; Y = Y/h; X = X/w; lum = x.mean(2); ms = lambda c, s=1.2: gaussian_filter(c.astype(np.float32), s)[..., None]; y = skin(x, .97, {'dukandar': (.31, .255, .19), 'cust1': (.34, .285, .215), 'cust2': (.34, .285, .21), 'seller': (.38, .30, .23)}[k]); L = lum[..., None]
            if q == 'body_color':
                if k == 'dukandar': reg = ((X > .315) & (X < .685) & (Y < .855)) | ((X > .375) & (X < .625) & (Y < .97)) | ((Y > .43) & (Y < .605) & ((X < .31) | (X > .69))); t = ms(reg & (lum < .42) & (lum > .012), .8); y = y*(1-t)+np.clip(np.array([.83, .78, .66], np.float32)*(L/.16)**.45, 0, .97)*t
                if k == 'cust2': t = ms((x[..., 1] < .46*x[..., 0]) & (x[..., 0] > .18), .8); y = y*(1-t)+np.array([.20, .52, .30], np.float32)*(L/.32)*t
                if k == 'seller': t = ms((lum > .52) & (x.max(2)-x.min(2) < .12) & (Y > .07) & (Y < .84), .8); y = y*(1-t)+np.array([.56, .72, .90], np.float32)*(L/.86)**1.4*t
            else:
                face = ((X-.5)/.185)**2+((Y-.33)/.20)**2 < 1; ear = (np.abs(np.abs(X-.5)-.255) < .045) & (Y > .29) & (Y < .425)
                if k in ('dukandar', 'cust2'): m = np.clip((.50-lum)*8, 0, 1)*(Y < .56)*(~face)*(~ear)
                elif k == 'cust1': edge = .004*np.sin(X*140)+.003*np.sin(X*331); m = (((Y < .150+edge) | ((np.abs(X-.5) > .172+edge*.5) & (Y < .405-.25*np.clip(.215-np.abs(X-.5), 0, .04)*4+edge))) & ~ear & (lum > .02)).astype(np.float32)
                else: m = np.zeros_like(lum)
                m = ms(m, 1.4 if k != 'cust1' else 5); g = (L**1.6)*np.array([.19, .15, .13], np.float32)*(2.0 if k != 'cust1' else .62); y = y*(1-m)+g*m
                if k == 'cust1': b = ms((lum < .70) & (np.abs(np.abs(X-.5)-.07) < .055) & (np.abs(Y-.257) < .018), 1.5); y = y*(1-b*.35)
                if k in ('dukandar', 'seller'):   # moustache
                    u = np.abs(X-.4985)/.062; c = .379+.016*u**2; r = np.random.default_rng(2); st = gaussian_filter(r.normal(0, 1, (h, w)), (3, .7)); st = st/st.std(); mk = np.clip((1-u)*5, 0, 1)*np.clip(1-np.abs(Y-c)/(.0185*(1.05-.55*u)+1e-4), 0, 1)**.6*(u < 1); mk = gaussian_filter(np.clip(mk*(1+.22*st), 0, 1), .9)[..., None]*.94
                    y = y*(1-mk)+np.array([.075, .062, .055] if k == 'dukandar' else [.20, .185, .17], np.float32)*(1+.25*np.clip(st, -1, 1)[..., None])*mk
                e = np.clip(4-4*np.hypot((X-.263)/.022, (Y-.932)/.022), 0, 1)[..., None]; y = y*(1-e)+(L*np.array([.62, .36, .20], np.float32))*e
            Image.fromarray((np.clip(y, 0, 1)*255).astype(np.uint8)).save(f'{H}/{q}.jpg', quality=93)
