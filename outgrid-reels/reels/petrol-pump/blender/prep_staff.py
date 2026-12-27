"""pump staff avatars: brick-red uniform shirt + charcoal trousers painted over three masala-brand avatars -> assets/people/staff1..3"""
import os, shutil, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
P = os.path.dirname(os.path.abspath(__file__))+'/../../jcb-hisab/blender/assets/people'
for k, src, sl in (('staff1','dukandar',.605), ('staff2','cust1',.585), ('staff3','cust2',.725)):
    H = f'{P}/{k}'; os.makedirs(H, exist_ok=True)
    for f in os.listdir(f'{P}/{src}'): shutil.copy(f'{P}/{src}/{f}', f'{H}/{f.replace(src, k)}')
    x = np.asarray(Image.open(f'{H}/body_color.jpg').convert('RGB')).astype(np.float32)/255; h, w = x.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; Y = Y/h; X = X/w; L = x.mean(2)
    skin = (x[..., 0] > x[..., 2]*1.35) & (x[..., 0] > x[..., 1]*1.15) & (L > .12) & (L < .62)
    sh = ((X > .315) & (X < .685) & (Y < .862)) | ((Y > .43) & (Y < sl) & ((X < .308) | (X > .692)) & ~skin & (L > .10))
    if k == 'staff1': sh |= (X > .375) & (X < .625) & (Y < .97)
    if k == 'staff2': bx = (X > .425) & (X < .575) & (Y > .52) & (Y < .74); L = np.where(bx, gaussian_filter(np.where(bx, np.median(L[bx]) if bx.any() else 0, L), 3), L)
    pt = (Y < .432) & ((X < .308) | (X > .692)) & (L > .03); ms = lambda m: gaussian_filter(m.astype(np.float32), .8)[..., None]
    m0 = np.median(L[sh & (L > .1)]); K = np.clip(L/m0, 0, 1.35)[..., None]; y = x*(1-ms(sh))+np.array([.66, .13, .085], np.float32)*K*ms(sh)
    p0 = np.median(L[pt]); K = np.clip(.55+.45*L/p0, 0, 1.3)[..., None]; y = y*(1-ms(pt))+np.array([.135, .14, .155], np.float32)*K*ms(pt)
    Image.fromarray((np.clip(y, 0, 1)*255).astype(np.uint8)).save(f'{H}/body_color.jpg', quality=93)
