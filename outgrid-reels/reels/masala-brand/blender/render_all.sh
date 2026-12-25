#!/bin/bash
# resumable render + grade: finished frames are skipped. usage: render_all.sh <work_dir> [shots...]; two workers can share a work dir with different shot lists (THREADS=2)
# X = windows of real in-between frames (local frame f0 even, f1, step 2) where motion is too fast for motion-vector in-betweens
B=$(dirname "$(readlink -f "$0")"); O=$1; shift; export SHOTS=$B/shots.json; mkdir -p $O/exr $O/clips; G=$B/../../jcb-hisab/blender/grade.py; TAG=${TAG:-a}
L=${*:-$(seq -f 's%02g' 1 30)}
declare -A X=([s01]="24 60" [s02]="46 64" [s04]="2 32" [s05]="44 64" [s09]="2 68" [s10]="2 36" [s12]="62 82" [s14]="16 26;62 92" [s16]="6 44" [s17]="2 90" [s18]="42 56" [s19]="8 54" [s20]="4 38" [s22]="12 22;24 34;40 50;56 66;70 80" [s23]="2 74" [s24]="8 36" [s25]="24 82" [s26]="72 98" [s27]="2 50" [s28]="2 26" [s29]="46 62")
r(){ for t in 1 2 3; do python3 $B/scenes.py $1 render $O/exr/$1 720 1280 8 $2 < /dev/null 2>&1 | grep -E "built|^  f[0-9]|DONE|Error|error" | grep -v CUEW | tee -a $O/exr/$1.log | grep -q DONE && return 0; done; return 1; }
for s in $L; do
  [ -f $O/exr/$s.done ] || { ok=1; n=$(ls -t $O/exr/$s/*.exr 2>/dev/null | head -1); [ -n "$n" ] && rm -f "$n"   # newest frame may be half written after a kill
    r $s "" || ok=0; IFS=';' read -ra W <<< "${X[$s]}"; for w in "${W[@]}"; do r $s "$w 2" || ok=0; done; [ $ok = 1 ] && touch $O/exr/$s.done || echo "RENDER_FAILED $s" >> $O/progress.txt; }
  [ -f $O/clips/$s.mp4 ] || { nice -n 5 python3 $G $s $O/exr/$s $O/clips/_$s.mp4 >> $O/grade_$TAG.log 2>&1 && mv $O/clips/_$s.mp4 $O/clips/$s.mp4 || echo "GRADE_FAILED $s" >> $O/progress.txt; }
  echo "$s $(date +%H:%M)" >> $O/progress.txt
done; echo "ALL $TAG" >> $O/progress.txt
