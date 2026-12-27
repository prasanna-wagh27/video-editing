#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json THREADS=${THREADS:-4}; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py
L=${*:-s01 s16 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29 s30 s31 s32 s33 s34 s35}
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 5 < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW" | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { r $s && touch $O/exr/$s.done || { echo "RENDER_FAILED $s" >> $O/progress.txt; continue; }; }
  [ -f $O/clips/$s.mp4 ] || { python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  # frames are 13-19 MB each: once the clip exists, drop this shot's intermediate EXRs (KEEP=1 keeps them)
  [ -f "$O/clips/$s.mp4" ] && [ -z "$KEEP" ] && rm -f "${O:?}/exr/${s:?}/${s}_"*.exr
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
