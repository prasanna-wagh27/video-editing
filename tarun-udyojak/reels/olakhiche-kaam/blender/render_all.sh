#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]
# X = windows of real in-between frames (local frame f0 even, f1, step 2) where motion is too fast for motion-vector in-betweens
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py
L=${*:-s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21 s22}
declare -A X=([s02]="66 100" [s04]="46 62" [s05]="58 78" [s06]="4 34" [s08]="10 26;42 58" [s09]="8 54" [s10]="6 24" [s11]="32 50" [s16]="2 28" [s17]="6 22" [s18]="32 52" [s20]="44 48;68 72;112 116;126 138" [s21]="6 14;36 94")
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 8 $2 < /dev/null 2>&1 | grep -E "built|^  f[0-9]|DONE|Error|error" | grep -v CUEW | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { ok=1; r $s "" || ok=0; IFS=';' read -ra W <<< "${X[$s]}"; for w in "${W[@]}"; do r $s "$w 2" || ok=0; done; [ $ok = 1 ] && touch $O/exr/$s.done || echo "RENDER_FAILED $s" >> $O/progress.txt; }
  [ -f $O/clips/$s.mp4 ] || { nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo ALL >> $O/progress.txt
