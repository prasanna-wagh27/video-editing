#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json THREADS=${THREADS:-4}; mkdir -p $O/exr $O/clips; G=$B/grade_full.py
L=${*:-$(seq -f s%02g 1 45)}
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 6 < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW" | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { r $s && touch $O/exr/$s.done || { echo "RENDER_FAILED $s" >> $O/progress.txt; continue; }; }
  [ -f $O/clips/$s.mp4 ] || { python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
