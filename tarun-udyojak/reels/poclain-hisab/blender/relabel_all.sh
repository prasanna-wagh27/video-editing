#!/bin/bash
# finished shots -> same clips with the new name. resumable. usage: relabel_all.sh <work_dir> <shots...>   (reads <work>/exr, writes <work>/exr_c + clips_c)
B=$(dirname "$(readlink -f "$0")"); O=$(readlink -f $1); shift; export B O SHOTS=$B/shots.json THREADS=1 OMP_NUM_THREADS=1; mkdir -p $O/clips_c
one(){ s=$1; [ -f $O/clips_c/$s.mp4 ] && return; python3 $B/relabel.py $s $O/exr/$s $O/exr_c/$s > $O/relabel_$s.log 2>&1; grep -q DONE $O/relabel_$s.log || { echo "FAILED $s"; return; }
  python3 $B/grade_full.py $s $O/exr_c/$s $O/clips_c/_$s.mp4 && mv $O/clips_c/_$s.mp4 $O/clips_c/$s.mp4 && echo "$s $(date +%H:%M)"; }; export -f one
printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'; echo ALL
