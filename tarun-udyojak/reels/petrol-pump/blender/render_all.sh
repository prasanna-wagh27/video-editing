#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]; two workers can share a work dir with different shot lists (THREADS=2)
# X = windows of real in-between frames (local frame f0 even, f1, step 2) where motion is too fast for motion-vector in-betweens
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py; TAG=${TAG:-a}
L=${*:-$(seq -f 's%02g' 1 39)}
declare -A X=([s01]="2 56" [s02]="2 52" [s03]="2 80" [s04]="2 70" [s05]="2 82" [s06]="2 78" [s07]="2 84" [s08]="2 68" [s10]="16 50" [s11]="2 86" [s13]="2 58" [s14]="2 50" [s15]="2 66" [s16]="2 40" [s17]="2 44" [s18]="2 128" [s19]="2 38" [s20]="2 82" [s22]="6 50" [s23]="34 48;98 112" [s24]="18 52" [s27]="2 64" [s29]="6 42" [s30]="36 92" [s31]="8 42" [s32]="2 82" [s33]="2 50" [s34]="2 36" [s35]="2 52" [s36]="2 52" [s39]="2 108")
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 8 $2 < /dev/null 2>&1 | grep -E "built|^  f[0-9]|DONE|Error|error" | grep -v CUEW | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { ok=1; n=$(ls -t $O/exr/$s/*.exr 2>/dev/null | head -1); [ -n "$n" ] && rm -f "$n"   # newest frame may be half written after a kill
    r $s "" || ok=0; IFS=';' read -ra W <<< "${X[$s]}"; for w in "${W[@]}"; do r $s "$w 2" || ok=0; done; [ $ok = 1 ] && touch $O/exr/$s.done || echo "RENDER_FAILED $s" >> $O/progress.txt; }
  [ -f $O/clips/$s.mp4 ] || { nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade_$TAG.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo "ALL $TAG" >> $O/progress.txt
