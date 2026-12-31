#!/bin/bash
# stills.sh <sheet.jpg> "%.1,%.9" shot...   small stills, 2 at a time
O=$1; T=$2; shift 2; B=$(dirname "$(readlink -f "$0")"); mkdir -p $YB/st; for s in "$@"; do rm -f $YB/st/${s}_?.png; done
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c "timeout ${LIM:-100} python3 $B/blender/render.py {} still $YB/st/{}.png '$T' ${SZ:-324 576 8} > $YB/st/{}.log 2>&1"
for s in "$@"; do echo "$s: $(grep -E ' built|Error|line [0-9]+, in|^[a-z_]+ %' $YB/st/$s.log | tail -4 | tr '\n' '|')"; done
L=$(for s in "$@"; do ls $YB/st/${s}_?.png 2>/dev/null; done); montage $L -tile x1 -geometry +4+4 $O 2>/dev/null || ffmpeg -v error -y $(for i in $L; do echo -i $i; done) -filter_complex hstack=$(echo $L | wc -w) $O
