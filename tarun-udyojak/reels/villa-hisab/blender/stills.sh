#!/bin/bash
# one still per shot, 3 at a time. usage: stills.sh <outdir> <when: mid|u.5> <shots...>
B=$(dirname "$(readlink -f "$0")"); O=$1; T=$2; shift 2; mkdir -p $O
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c "python3 $B/scenes.py {} still $O/{}.png $T ${SZ:-360 640 6} > $O/{}.log 2>&1 || echo FAILED {}; grep -E 'Error|error:|File .*(scenes|villa)' $O/{}.log | tail -3"
