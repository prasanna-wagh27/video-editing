#!/bin/bash
# resumable: finished frames and shots are skipped. render_all.sh [shots...]  (YB = work folder)
B=$(dirname "$(readlink -f "$0")"); mkdir -p $YB/exr $YB/log; L=${*:-$(python3 -c "import sys;sys.path.insert(0,'$B');import shots;print(*[n for n,_ in shots.L])")}
for s in $L; do
  [ -f $YB/exr/$s.done ] && continue
  f=$(ls -t $YB/exr/$s/*.exr 2>/dev/null | head -1); [ -n "$f" ] && rm -f "$f"
  for t in 1 2; do python3 $B/blender/render.py $s render $YB/exr/$s ${SZ:-720 1280 6} > $YB/log/$s.log 2>&1; grep -q ^DONE $YB/log/$s.log && { touch $YB/exr/$s.done; break; }; done
  echo "$s $(date +%H:%M) $(grep ^DONE $YB/log/$s.log || echo FAILED)" >> $YB/progress.txt
done; echo ALL >> $YB/progress.txt
