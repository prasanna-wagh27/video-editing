#!/bin/bash
# turns finished shots into clips while the rest is rendering; frames of a graded shot stay until the film is approved
B=$(dirname "$(readlink -f "$0")"); mkdir -p $YB/clips3d
for s in $(python3 -c "import sys;sys.path.insert(0,'$B');import shots;print(*[n for n,_ in shots.L])"); do
  until [ -f $YB/exr/$s.done ]; do sleep 10; done
  [ -f $YB/clips3d/$s.mp4 ] || { nice -n 10 python3 $B/blender/finish.py $s $YB/exr/$s $YB/clips3d/_$s.mp4 > $YB/log/fin_$s.log 2>&1 && mv $YB/clips3d/_$s.mp4 $YB/clips3d/$s.mp4; }
  echo "$s $(date +%H:%M) $(tail -1 $YB/log/fin_$s.log)" >> $YB/fin.txt
done
