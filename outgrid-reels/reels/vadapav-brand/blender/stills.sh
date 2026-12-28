#!/bin/bash
# quick look: 3 small stills per shot, 4 shots at a time. usage: stills.sh <outdir> <fracs> shots...
B=$(dirname "$(readlink -f "$0")"); O=$1; FR=$2; shift 2; mkdir -p $O
printf '%s\n' "$@" | THREADS=1 xargs -P 4 -I{} sh -c "timeout 100 python3 $B/scenes.py {} still $O/{}.png $FR ${SZ:-216 384 6} > $O/{}.log 2>&1 || echo FAIL {}"
grep -h -B3 -E "^[A-Za-z]*(Error|Exception)" $O/*.log | head -${EL:-30}
