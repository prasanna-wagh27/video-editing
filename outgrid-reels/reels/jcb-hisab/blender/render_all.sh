#!/bin/bash
# resumable: finished frames are skipped. usage: render_all.sh <exr_root> [shots...]
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; L=${*:-s02 s09 s13 s01 s05 s03 s10 s07 s12 s15 s14 s17 s16 s11 s18 s06 s08 s04 s19}
for s in $L; do [ -f $O/$s.done ] && continue; for t in 1 2 3; do python3 $B/scenes.py $s render $O/$s 720 1280 8 < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW|FBX ver" | tee -a $O/$s.log | grep -q DONE && touch $O/$s.done && break; done; echo "$s $(date +%H:%M)" >> $O/progress.txt; done; echo ALL >> $O/progress.txt
