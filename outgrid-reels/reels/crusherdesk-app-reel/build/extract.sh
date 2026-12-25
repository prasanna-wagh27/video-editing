#!/usr/bin/env bash
# usage (from outgrid-reels/): reels/crusherdesk-app-reel/build/extract.sh
# Cuts the phone's screen area out of the real recording and saves only the frames the reel uses -> public/scr/<n>.jpg (n = 30 fps frame).
set -euo pipefail
R=reels/crusherdesk-app-reel; REC=${REC:-reels/crusherdesk-app-demo/public/recording.mp4}
mkdir -p $R/public/scr
node --input-type=module -e "import('./$R/cues.mjs').then(m=>console.log(m.needed().join('\n')))" > /tmp/need.txt
python3 - "$REC" $R/public/scr <<'P'
import cv2,sys,os
need=[int(x) for x in open('/tmp/need.txt')]; todo=[n for n in need if not os.path.exists(f'{sys.argv[2]}/{n}.jpg')]
c=cv2.VideoCapture(sys.argv[1]); fps=c.get(5); pos=None
for n in todo:
    k=round(n/30*fps)
    if pos is None or k<pos or k-pos>90: c.set(1,k); pos=k
    while pos<k: c.grab(); pos+=1
    ok,f=c.read(); pos+=1
    assert ok,n
    cv2.imwrite(f'{sys.argv[2]}/{n}.jpg',f[149:149+1622,177:177+726],[1,94])
print(len(need),'frames,',len(todo),'new')
P
