#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]
# X = windows of real in-between frames (local frame f0 even, f1, step 2) where motion is too fast for motion-vector in-betweens
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py
L=${*:-s01 s18 s25 s07 s05 s02 s03 s04 s06 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17 s19 s20 s21 s22 s23 s24 s26 s27 s28 s29 s30}
declare -A X=([s03]="28 60;84 122" [s05]="2 58" [s06]="2 98" [s07]="26 94" [s11]="2 78" [s12]="2 66" [s18]="10 38" [s19]="2 74" [s23]="44 82" [s25]="30 138" [s29]="2 134")
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 8 $2 < /dev/null 2>&1 | grep -vE "^$|Fra:|Saved|CUEW|FBX ver" | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { ok=1; r $s "" || ok=0; IFS=';' read -ra W <<< "${X[$s]}"; for w in "${W[@]}"; do r $s "$w 2" || ok=0; done; [ $ok = 1 ] && touch $O/exr/$s.done || echo "RENDER_FAILED $s" >> $O/progress.txt; }
  [ -f $O/clips/$s.mp4 ] || { nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  # frames are 13-19 MB each: once the clip exists, drop this shot's intermediate EXRs (KEEP=1 keeps them)
  [ -f "$O/clips/$s.mp4" ] && [ -z "$KEEP" ] && rm -f "${O:?}/exr/${s:?}/${s}_"*.exr
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
