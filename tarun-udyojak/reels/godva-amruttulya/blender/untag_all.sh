#!/bin/bash
# finished render -> same clips without the in-world Tarun Udyojak prints. resumable. usage: untag_all.sh <work_dir>   (reads <work>/exr + clips, writes <work>/exr_c + clips_c)
B=$(dirname "$(readlink -f "$0")"); O=$(readlink -f $1); export B O SHOTS=$B/shots.json THREADS=1 OMP_NUM_THREADS=1; mkdir -p $O/clips_c
one(){ s=$1; [ -f $O/clips_c/$s.mp4 ] && [ ! -L $O/clips_c/$s.mp4 ] && return; python3 $B/untag.py $s $O/exr/$s $O/exr_c/$s > $O/untag_$s.log 2>&1; grep -q DONE $O/untag_$s.log || { echo "FAILED $s"; return; }
  python3 $B/grade_full.py $s $O/exr_c/$s $O/clips_c/_$s.mp4 && mv $O/clips_c/_$s.mp4 $O/clips_c/$s.mp4; }; export -f one
printf '%s\n' s45 s08 s19 s03 s24 s05 s11 s07 s40 s41 s10 s09 s04 s34 s36 s39 s38 | xargs -P4 -I{} bash -c 'one {}'
for i in $(seq -w 1 45); do [ -e $O/clips_c/s$i.mp4 ] || ln -s $O/clips/s$i.mp4 $O/clips_c/s$i.mp4; done; echo ALL
