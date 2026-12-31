#!/bin/bash
# small stills of shots, 4 at a time, then one contact sheet: stills.sh <work> <sheet.jpg> "%.3,%.9" s01 s02 ...
B=$(dirname "$(readlink -f "$0")"); W=$1; O=$2; T=$3; shift 3; mkdir -p $W
for s in "$@"; do rm -f $W/${s}_[0-9]*.png; done
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "timeout 400 python3 $B/scenes.py {} still $W/{}.png '$T' ${SZ:-360 640 8} > $W/{}.log 2>&1 < /dev/null || echo FAIL {}"
for s in "$@"; do grep -hE "Error|error:|line [0-9]+, in s[0-9]" $W/$s.log | tail -3; grep -h " built" $W/$s.log; tail -1 $W/$s.log | cut -c1-120; done
N=0; L=""; for s in "$@"; do for f in $W/${s}_*.png; do [ -f $f ] && L="$L $f" && N=$((N+1)); done; done
python3 - $O $L <<'P'
import sys; from PIL import Image; F=sys.argv[2:]; I=[Image.open(f).convert('RGB') for f in F]; c=min(8,len(I)); w,h=I[0].size; S=Image.new('RGB',(c*w,((len(I)-1)//c+1)*h)); [S.paste(i,((k%c)*w,(k//c)*h)) for k,i in enumerate(I)]; S.thumbnail((2400,2400)); S.save(sys.argv[1],quality=88)
P
