"""Re-tone skin of three avatars to a warm brown complexion. usage: python3 prep_people.py <Microsoft-Rocketbox/Assets>"""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
H = os.path.dirname(os.path.abspath(__file__))+'/assets/people'
for k, (p, code, amt, tint) in {'sachin': ('Professions/Business_Male_06', 'm025', .85, (.49,.425,.36)), 'v14': ('Adults/Male_Adult_14', 'm012', 1.0, (.41,.42,.34)), 'v07': ('Adults/Male_Adult_07', 'm013', .75, (.50,.42,.35))}.items():
    for part in ('head', 'body'):
        a = Image.open(f'{sys.argv[1]}/Avatars/{p}/Textures/{code}_{part}_color.tga').convert('RGB'); a.thumbnail((1024, 1024), 1); x = np.asarray(a).astype(np.float32)/255; r, g, b = x[..., 0], x[..., 1], x[..., 2]; mx = x.max(2); mn = x.min(2); sat = (mx-mn)/(mx+1e-5)
        m = np.clip((r-g)*14, 0, 1)*np.clip((g-b)*16+.35, 0, 1)*np.clip((sat-.10)*7, 0, 1)*np.clip((mx-.12)*6, 0, 1); m = gaussian_filter(m, 1.5)[..., None]*amt; lin = x**2.2; y = np.clip(lin*(1-m)+lin*np.array(tint, np.float32)*m, 0, 1)**(1/2.2); Image.fromarray((y*255).astype(np.uint8)).save(f'{H}/{k}/{part}_color.jpg', quality=92)
