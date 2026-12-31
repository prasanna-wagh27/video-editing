#!/bin/bash
# real render frames, graded, with their subtitles. usage: check.sh <outdir> <fractions "0.35 0.85"> <shots...>
B=$(dirname "$(readlink -f "$0")"); O=$1; T=$2; shift 2; mkdir -p $O/exr $O/ov $O/g; export SHOTS=$B/shots.json B O T
one(){ s=$1; python3 - "$s" "$T" <<'P' > $O/$s.f
import json,sys; a,b=json.load(open(__import__('os').environ['SHOTS']))['cuts'][sys.argv[1]]; n=round(b*30)-round(a*30)
for u in sys.argv[2].split(): k=max(1,min(n,round(n*float(u)))); print(k, round(a*30)+k-1)
P
while read k g; do [ -f $O/g/${s}_$k.jpg ] && continue; python3 $B/scenes.py $s render $O/exr/$s 720 1280 5 $k $k < /dev/null > $O/$s.log 2>&1; python3 $B/grade_full.py $s $O/exr/$s $O/g/${s}_$k.png $k 2>> $O/$s.log
node $B/../overlay/render.cjs $O/ov $g $((g+1)); ffmpeg -v error -y -i $O/g/${s}_$k.png -i $O/ov/f_$(printf %05d $g).png -filter_complex "overlay,scale=540:-1" $O/g/${s}_$k.jpg < /dev/null; rm -f $O/g/${s}_$k.png; done < $O/$s.f; grep -hE "Traceback|Error:" $O/$s.log; }
export -f one; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
