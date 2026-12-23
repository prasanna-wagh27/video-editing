#!/bin/bash
# real in-between frames for the windows where motion vectors cannot cope (labels popping in, flying bundles). f0 must be even.
# usage: render_extra.sh <exr_root> "s09 14 36" "s13 12 100" ...   (waits for render_all.sh to finish first)
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; until grep -q ALL $O/progress.txt 2>/dev/null; do sleep 10; done
for w in "$@"; do set -- $w; for t in 1 2 3; do python3 $B/scenes.py $1 render $O/$1 720 1280 8 $2 $3 < /dev/null 2>&1 | grep -q DONE && break; done; echo "extra $1 $2-$3 $(date +%H:%M)" >> $O/progress.txt; done; echo EXTRA_DONE >> $O/progress.txt
