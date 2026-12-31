"""finds sky jitter in in-between frames of all clips: python3 jitter.py <work>/clips. Shots marked <<< that are not in FAST must be added to it and rendered again."""
import os,cv2,sys,numpy as np
from multiprocessing import Pool
def f(n):
    c=cv2.VideoCapture(f'{sys.argv[1]}/s{n:02d}.mp4'); F=[]
    while 1:
        ok,x=c.read()
        if not ok: break
        F.append(np.float32(cv2.cvtColor(cv2.resize(x,(360,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)))
    w=cv2.createHanningWindow((120,160),cv2.CV_32F); worst=(0,)
    for y in range(0,640,160):
        for x in range(0,360,120):
            d=[cv2.phaseCorrelate(a[y:y+160,x:x+120],b[y:y+160,x:x+120],w) for a,b in zip(F,F[1:])]
            v=np.array([q[0] for q in d]); r=np.array([q[1] for q in d]); j=np.linalg.norm(np.diff(v,axis=0),axis=1)[(r[1:]>.3)&(r[:-1]>.3)]
            if len(j)>8: worst=max(worst,(round(float(np.median(j)),2),x,y,round(float(np.percentile(j,90)),2)))
    # worst sudden line: in-between unlike both neighbours
    e=[min(np.abs(b-a).mean(),np.abs(b-c).mean()) for a,b,c in zip(F,F[1:],F[2:])]; o=np.array(e); alt=max(np.median(o[::2]),np.median(o[1::2]))/(min(np.median(o[::2]),np.median(o[1::2]))+.3)
    return n,worst,round(float(alt),2)
with Pool(4) as p:
    for r in p.imap(f,sorted(int(p[1:-4]) for p in os.listdir(sys.argv[1]) if p[0]=="s")): print('s%02d'%r[0],r[1],r[2],'<<<' if r[1][0]>1 else '')
