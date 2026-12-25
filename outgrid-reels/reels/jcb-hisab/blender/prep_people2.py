import numpy as np, os, shutil, glob, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
RB='/home/user/microsoft/microsoft-rocketbox/Assets/'; H='/home/user/video-editing/outgrid-reels/reels/jcb-hisab/blender/assets/people'
for k,(p,amt,tint) in {'w01':('Professions/Delivery_Male_01',.95,(.52,.44,.37)),'w02':('Professions/Wood_Male_01',.95,(.52,.44,.37)),'f09':('Adults/Female_Adult_09',.95,(.55,.46,.38))}.items():
    d=f'{H}/{k}'; os.makedirs(d,exist_ok=True); s=f'{RB}Avatars/{p}'; n=os.path.basename(p); shutil.copy(f'{s}/Export/{n}.fbx',f'{d}/{k}.fbx'); print(k,[os.path.basename(x) for x in glob.glob(s+'/Textures/*')])
    code=os.path.basename(glob.glob(s+'/Textures/*_head_color.tga')[0]).split('_')[0]
    for part in ('head','body'):
        a=Image.open(f'{s}/Textures/{code}_{part}_color.tga').convert('RGB'); a.thumbnail((1024,1024),1); x=np.asarray(a).astype(np.float32)/255; r,g,b=x[...,0],x[...,1],x[...,2]; mx=x.max(2); mn=x.min(2); sat=(mx-mn)/(mx+1e-5)
        m=np.clip((r-g)*14,0,1)*np.clip((g-b)*16+.35,0,1)*np.clip((sat-.10)*7,0,1)*np.clip((mx-.12)*6,0,1); m=gaussian_filter(m,1.5)[...,None]*amt; lin=x**2.2; y=np.clip(lin*(1-m)+lin*np.array(tint,np.float32)*m,0,1)**(1/2.2); Image.fromarray((y*255).astype(np.uint8)).save(f'{d}/{part}_color.jpg',quality=92)
        a=Image.open(f'{s}/Textures/{code}_{part}_normal.tga').convert('RGB'); a.thumbnail((1024,1024),1); a.save(f'{d}/{part}_normal.jpg',quality=92)
    o=f'{s}/Textures/{code}_opacity_color.tga'
    if os.path.exists(o): a=Image.open(o); a.thumbnail((1024,1024),1); a.save(f'{d}/opacity_color.png')
A=RB+'Animations/all_animations_max_motextr'
for f in glob.glob(A+'_xy/*.fbx')+[f'{A}_static/{m}.max.fbx' for m in 'm_cell_phone_talk_01 m_gestic_listen_angry_01 m_idle_angry_01 m_gestic_listen_deny_01 m_gestic_listen_deny_03 m_gestic_listen_nervous_01 m_gestic_talk_nervous_01 m_gestic_talk_sad_01 m_gestic_talk_neutral_02 m_idle_yawn_01 m_sit_chair_idle_relaxed_01 m_hold_bag_idle m_idle_stretch_arms_01 m_gestic_shrug_02 f_gestic_listen_deny_01 f_gestic_listen_angry_01 f_idle_neutral_01 f_idle_angry_01 f_gestic_talk_neutral_01 f_gestic_listen_accept_01 f_gestic_listen_sad_01 f_gestic_listen_neutral_01'.split()]:
    if os.path.exists(f): shutil.copy(f,f'{H}/anim/'+os.path.basename(f).replace('.max',''))
    else: print('missing',f)
# staff colour
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
def save(p,x): Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(p,quality=93)
G=np.array((.10,.36,.24),np.float32)
x=load(H+'/w02/body_color.jpg'); h,w=x.shape[:2]; Y,X=np.mgrid[0:h,0:w]; Y=Y/h; X=X/w; mx=x.max(2); sat=(mx-x.min(2))/(mx+1e-5)
m=((X>.30)&(X<.70)&(Y<.84)|(Y>.42)&(Y<.86))&~((X>.38)&(X<.62)&(Y>.70)&(sat>.4)); skin=np.clip((x[...,0]-x[...,2])*12-.3,0,1); m=gaussian_filter(m.astype(np.float32),2)*(1-gaussian_filter(skin,1))
l=x.mean(2,keepdims=True)**2.2; save(H+'/w02/body_color.jpg', x*(1-m[...,None])+m[...,None]*np.clip(l*.62*G/G.mean()*.42+l*.05,0,1)**(1/2.2))
x=load(H+'/f09/body_color.jpg'); h,w=x.shape[:2]; Y,X=np.mgrid[0:h,0:w]; Y=Y/h; X=X/w; mx=x.max(2); sat=(mx-x.min(2))/(mx+1e-5)
m=(sat<.42)&(sat>.10)&(mx<.62)&(mx>.13)&((X>.31)&(X<.69)|(Y>.27)&(Y<.53)); m=gaussian_filter(m.astype(np.float32),2.5)[...,None]; l=x.mean(2,keepdims=True)**2.2
save(H+'/f09/body_color.jpg', x*(1-m)+m*np.clip(l*3.2*G/G.mean()*.62+l*.1,0,1)**(1/2.2))
x=load(H+'/f09/head_color.jpg'); lum=x.mean(2); m=np.clip((.42-lum)*9,0,1); m=gaussian_filter(m,2)[...,None]; save(H+'/f09/head_color.jpg', x*(1-m)+m*(x.mean(2,keepdims=True)*np.array((.42,.37,.35))))
