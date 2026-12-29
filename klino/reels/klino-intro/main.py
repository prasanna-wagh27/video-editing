import sys, subprocess, time
import os; HERE=os.path.dirname(os.path.abspath(__file__)); STYLE=os.path.join(HERE,'..','..','style')
sys.path.insert(0,HERE)
from scenes import *
BG=bg().reduce(2)
TOP=M(lambda im,d: topbar(im,d))
for i,(a,b,els) in enumerate(scenes):
    for e in els:
        if e.out is None or e.out>b: e.out=b; e.kout='fade'; e.dout=0.2
chunks=chunk_words(WORDS)
SUBS=[]
for ci,c in enumerate(chunks):
    st=sub_states([w['w'] for w in c])
    show=c[0]['s']-0.05
    nxt=chunks[ci+1][0]['s']-0.05 if ci+1<len(chunks) else END+0.8
    hide=min(nxt, c[-1]['e']+0.6) if nxt-c[-1]['e']>0.9 else nxt
    SUBS.append((show,hide,c,st))
def frame(t):
    base=BG.copy(); paste(base,*TOP)
    for a,b,els in scenes:
        if t<a-0.01 or t>b+0.25: continue
        for e in els: e.draw(base,t)
    for show,hide,c,st in SUBS:
        if show<=t<hide:
            act=-1
            for i,w in enumerate(c):
                if w['s']<=t: act=i
            spr,x,y=st[act]; paste(base,spr,x,y)
    return base.convert('RGB')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='stills':
        import os; os.makedirs(os.path.join(HERE,'stills'),exist_ok=True)
        for t in map(float,sys.argv[2:]): frame(t).save(os.path.join(HERE,'stills',f'{t:06.2f}.png'))
    else:
        out=sys.argv[2]; dur=END+1.0; n=int(dur*FPS)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-',
            '-i',sys.argv[3],'-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p',
            '-c:a','aac','-b:a','192k','-af','apad','-t',f'{dur:.2f}','-movflags','+faststart',out],stdin=subprocess.PIPE)
        t0=time.time()
        for i in range(n):
            p.stdin.write(frame(i/FPS).tobytes())
            if i%300==0: print(i,n,round(time.time()-t0),flush=True)
        p.stdin.close(); p.wait(); print('done',round(time.time()-t0))
