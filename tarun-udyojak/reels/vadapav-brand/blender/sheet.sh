#!/bin/bash
# sheet.sh <dir> <out.jpg> <cols> shots... : stills of every shot side by side
O=$1; J=$2; K=$3; shift 3; python3 - "$O" "$J" "$K" "$@" <<'P'
import sys, glob
from PIL import Image, ImageDraw
o, j, k = sys.argv[1], sys.argv[2], int(sys.argv[3]); F = [(s, p) for s in sys.argv[4:] for p in sorted(glob.glob(f'{o}/{s}_[0-9].png'))]
w, h = Image.open(F[0][1]).size; im = Image.new('RGB', (w*k, h*-(-len(F)//k)))
for i, (s, p) in enumerate(F): im.paste(Image.open(p).convert('RGB').resize((w, h)), (i % k*w, i//k*h)); ImageDraw.Draw(im).text((i % k*w+4, i//k*h+2), s, fill='#fff')
im.save(j, quality=88)
P
