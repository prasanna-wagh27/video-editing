#!/bin/bash
# resumable render + grade of every frame; EXRs of a shot are removed once its clip is graded. usage: render_all.sh <work_dir> [shots...]
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; mkdir -p $O/exr $O/clips
L=${*:-$(python3 -c "import json;print(*json.load(open('$B/shots.json'))['cuts'])")}
r(){ for t in 1 2 3; do n=$(ls -t $O/exr/$1/*.exr 2>/dev/null | head -1); [ -n "$n" ] && rm -f "$n"; THREADS=${THREADS:-4} python3 $B/scenes.py $1 render $O/exr/$1 720 1280 ${SPP:-7} < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW|FBX" | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/clips/$s.mp4 ] && continue
  r $s || { echo "RENDER_FAILED $s" >> $O/progress.txt; continue; }
  python3 $B/grade_p.py $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 && rm -rf $O/exr/$s && echo "$s $(date +%H:%M)" >> $O/progress.txt || echo "GRADE_FAILED $s" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
