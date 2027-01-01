# finds shots whose in-between frames flicker or tear: flicker.py <work>/clips/s*.mp4   (a high sky median = broken in-betweens: put that shot in FAST)
import cv2,sys,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f);F=[]
    while 1:
        k,i=c.read()
        if not k:break
        F.append(cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2))
    d=[np.abs(F[i]-(F[i-1]+F[i+1])/2) for i in range(1,len(F)-1)]
    p=[np.percentile(x,99.5) for x in d]; w=int(np.argmax([x[:200].mean() for x in d]))
    print(f[-7:-4],len(F),'p99.5 med %.1f max %.1f@%d'%(np.median(p),max(p),int(np.argmax(p))+1),'sky mean med %.2f max %.2f'%(np.median([x[:150].mean() for x in d]),max(x[:150].mean() for x in d)))
