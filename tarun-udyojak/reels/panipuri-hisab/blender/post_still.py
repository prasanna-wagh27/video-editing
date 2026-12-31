"""colour, sharpening and a calm subtitle for a look-development still. post_still.py in.png out.jpg 'white text|key word|rest'"""
import sys,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
o=cv2.imread(sys.argv[1])[...,::-1].astype(np.float32)/255; o=cv2.resize(o,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
b=cv2.GaussianBlur(np.clip(o-.82,0,1),(0,0),26)*1.1; o=o+b; o=np.clip(o,0,1); o=o+(o*o*(3-2*o)-o)*.55; l=(o@np.array([.3,.59,.11],np.float32))[...,None]; s=(o.max(-1)-o.min(-1))[...,None]; o=l+(o-l)*(1.34-.22*s); o=o+(o-cv2.GaussianBlur(o,(0,0),1.6))*.5; o=np.clip(o,0,1)
im=Image.fromarray((o*255+.5).astype(np.uint8)).convert('RGBA'); F=ImageFont.truetype(__file__.rsplit('/',1)[0]+'/../fonts/Anek-800.ttf' if '/' in __file__ else '../fonts/Anek-800.ttf',58); d=ImageDraw.Draw(im,'RGBA')
P=[p for p in sys.argv[3].split('|')]; W=[F.getlength(p) for p in P]; x=540-sum(W)/2; d.rounded_rectangle((x-30,1396,x+sum(W)+30,1484),20,fill=(12,12,16,205))
for i,p in enumerate(P): d.text((x,1444),p,font=F,fill=('#ffffff','#ffc53a')[i%2],anchor='lm'); x+=W[i]
f=ImageFont.truetype(F.path,34); w=f.getlength('Tarun Udyojak'); d.rounded_rectangle((1040-w-44,130,1040,190),18,fill=(12,12,16,190)); d.text((1018-w,162),'Tarun Udyojak',font=f,fill='#fff',anchor='lm'); im.convert('RGB').save(sys.argv[2],quality=94)
