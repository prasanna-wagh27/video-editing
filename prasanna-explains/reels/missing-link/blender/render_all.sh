#!/bin/bash
# resumable render + grade: finished frames are skipped, EXRs are deleted once the shot is graded. render_all.sh <work> [shots...]   SPP=4
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../../../tarun-udyojak/reels/jcb-hisab/blender/grade.py
L=${*:-$(seq -f 's%02g' 1 41)}
for s in $L; do
  if [ ! -f $O/clips/$s.mp4 ]; then
    for t in 1 2 3; do [ -f $O/exr/$s.done ] && break; python3 $B/scenes.py $s render $O/exr/$s 720 1280 ${SPP:-4} < /dev/null > $O/exr/$s.log 2>&1; grep -q DONE $O/exr/$s.log && touch $O/exr/$s.done; done
    [ -f $O/exr/$s.done ] || { echo "RENDER_FAILED $s" >> $O/progress.txt; continue; }
    nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 && { [ -n "$KEEP" ] || rm -f "${O:?}/exr/${s:?}/${s}_"*.exr; } || echo "GRADE_FAILED $s" >> $O/progress.txt
  fi
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
