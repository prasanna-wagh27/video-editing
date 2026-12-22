"""python3 main.py stills t1 t2 ...  -> stills/sheet.jpg
   python3 main.py video out/name.mp4 public/vo.mp3 [start end]"""
import sys, os, subprocess, time
RD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, RD)
from scenes import *
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(os.path.join(RD, 'stills'), exist_ok=True); ims = []
        for t in map(float, sys.argv[2:]):
            im = frame(t); im.save(os.path.join(RD, 'stills', f'{t:06.2f}.jpg'), quality=90); ims.append(im.resize((360, 640)))
        cols = 6; rows = (len(ims)+cols-1)//cols; sheet = Image.new('RGB', (360*cols, 640*rows), (0, 0, 0))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols)*360, (i//cols)*640))
        sheet.save(os.path.join(RD, 'stills', 'sheet.jpg'), quality=85)
    elif mode == 'audio':
        import sfx
        pk = sfx.mix(os.path.join(RD, 'public', 'vo.mp3'), sfx_events(), sys.argv[2], END); print('peak', round(pk, 3), 'cues', len(sfx_events()))
    else:
        out = sys.argv[2]; a0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; a1 = float(sys.argv[5]) if len(sys.argv) > 5 else END
        n0, n1 = int(round(a0*FPS)), int(round(a1*FPS))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(n0, n1):
            p.stdin.write(frame(i/FPS).tobytes())
            if (i-n0) % 300 == 0: print(i, n1, round(time.time()-t0), flush=True)
        p.stdin.close(); p.wait(); print('done', round(time.time()-t0))
