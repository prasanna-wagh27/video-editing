#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]
# X = windows of real in-between frames (local frame f0 even, f1, step 2) where motion is too fast for motion-vector in-betweens
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py
L=${*:-s01 s02 s09 s13 s08 s12 s20 s21 s22 s23 s03 s04 s05 s07 s06 s10 s11 s14 s15 s16 s17 s18 s19 s24}
declare -A X=([s04]="2 76" [s05]="26 50" [s08]="2 14;26 44;80 98" [s09]="68 104" [s10]="2 102" [s11]="2 60" [s12]="10 42" [s13]="10 26;36 54" [s15]="2 78" [s19]="8 60" [s20]="24 60" [s21]="2 12;46 82" [s22]="16 42" [s23]="4 14;52 80" [s24]="2 102")
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 8 $2 < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW|FBX ver" | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { ok=1; r $s "" || ok=0; IFS=';' read -ra W <<< "${X[$s]}"; for w in "${W[@]}"; do r $s "$w 2" || ok=0; done; [ $ok = 1 ] && touch $O/exr/$s.done || echo "RENDER_FAILED $s" >> $O/progress.txt; }
  [ -f $O/clips/$s.mp4 ] || { nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
