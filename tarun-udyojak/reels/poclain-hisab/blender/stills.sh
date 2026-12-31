#!/bin/bash
# graded stills with their subtitles -> one sheet. Use a new <outdir> for every run. usage: [SZ="360 640 6"] stills.sh <outdir> <cols> <when: mid|u.5|u.3,u.9> <shots...>   -> <outdir>/sheet.jpg
B=$(dirname "$(readlink -f "$0")"); O=$1; K=$2; T=$3; shift 3; mkdir -p $O; export B O T SZ="${SZ:-360 640 6}" SHOTS=$B/shots.json
one(){ s=$1; python3 $B/scenes.py $s still $O/$s.png $T $SZ > $O/$s.log 2>&1 || echo FAILED $s; grep -E 'Error|error:|File .*(scenes|psets|poclain)' $O/$s.log | tail -3
 for e in $O/${s}_x/*.exr; do k=$(basename $e .exr); k=${k#*_}; k=$((10#$k)); g=$(python3 -c "import json;print(round(json.load(open('$SHOTS'))['cuts']['$s'][0]*30)+$k-1)"); python3 $B/grade_full.py $s $O/${s}_x $O/g_${s}_$k.png $k; echo "$g $(python3 -c "print($g/30)") $O/g_${s}_$k.png $s" >> $O/list; done; }
export -f one; printf '%s\n' "$@" | xargs -P ${N:-4} -I{} bash -c 'one {}'; sort -n $O/list -o $O/list
node $B/../overlay/render.cjs $O/ov test $(awk '{printf "%s%s", (NR>1?",":""), $2}' $O/list)
python3 - $O $K <<'P'
import sys
from PIL import Image, ImageDraw
o, k = sys.argv[1], int(sys.argv[2]); L = [l.split() for l in open(o+'/list')]; w, h = 360, 640; im = Image.new('RGB', (w*k, h*-(-len(L)//k)))
for i, (g, t, p, s) in enumerate(L): a = Image.open(p).convert('RGB').resize((1080,1920)); v = Image.open(f'{o}/ov/f_{int(g):05d}.png').convert('RGBA'); a.paste(v, (0,0), v); im.paste(a.resize((w,h)), (i % k*w, i//k*h)); ImageDraw.Draw(im).text((i % k*w+4, i//k*h+2), s+' '+t[:5], fill='#fff')
im.save(o+'/sheet.jpg', quality=88)
P
