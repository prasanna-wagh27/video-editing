#!/bin/bash
# grade shots as soon as their render is done. usage: grade_wait.sh <exr_root> <clips_dir> shot...
B=$(dirname "$(readlink -f "$0")"); O=$1; C=$2; shift 2; mkdir -p $C
for s in "$@"; do until [ -f $O/$s.done ] || grep -q ALL $O/progress.txt 2>/dev/null; do sleep 15; done; [ -f $C/$s.mp4 ] || nice -n 5 python3 $B/grade.py $s $O/$s $C/$s.mp4 || echo "FAILED $s"; done
