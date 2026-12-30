#!/bin/bash
# resumable render + grade, one shot per core: finished frames are skipped, a shot's EXRs go once its clip is graded. usage: render_all.sh <work_dir> [shots...]
export B=$(dirname "$(readlink -f "$0")") O=$1; shift; export SHOTS=$B/shots.json THREADS=1; mkdir -p $O/exr $O/clips
one(){ s=$1; [ -f $O/clips/$s.mp4 ] && return; for t in 1 2 3; do
    n=$(ls -t $O/exr/$s/*.exr 2>/dev/null | head -1); [ -n "$n" ] && rm -f "$n"   # the last frame may be half written
    python3 $B/scenes.py $s render $O/exr/$s 720 1280 5 < /dev/null > $O/exr/$s.log 2>&1; grep -q DONE $O/exr/$s.log || continue
    python3 $B/grade_full.py $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 && rm -f $O/exr/$s/*.exr && echo "$s $(date +%H:%M)" >> $O/progress.txt && return
  done; echo "FAILED $s" >> $O/progress.txt; }
export -f one; printf '%s\n' ${*:-$(seq -f s%02g 1 44)} | xargs -P 4 -I{} bash -c 'one {}'; echo ALL >> $O/progress.txt
