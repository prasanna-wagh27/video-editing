#!/bin/bash
# look.sh <outdir> "w h spp" names...   renders look frames side by side, each in its own process
B=$(dirname "$(readlink -f "$0")"); O=$1; Z=$2; shift 2
for w in "$@"; do timeout 170 python3 $B/look.py $w $O/l_$w.png $Z > $O/l_$w.log 2>&1 & done; wait
for w in "$@"; do echo "== $w"; grep -v CUEW $O/l_$w.log | tail -n 5 | cut -c1-300; done
