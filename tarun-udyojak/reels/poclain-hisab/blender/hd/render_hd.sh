#!/bin/bash
# render_hd.sh <work> [shots...]  every frame at 1080x1920, two shots at a time -> <work>/exr/sNN/*.exr -> <work>/clips/sNN.mp4. Resumable: run it again after a stop.
cd "$(dirname "$0")"; W=$1; shift; mkdir -p $W/exr $W/clips $W/cut $W/log; L=${*:-$(seq -f s%02g 1 36)}; export W SPP=${SPP:-5}
one(){ s=$1; [ -f $W/clips/$s.mp4 ] && exit 0; d=$W/exr/$s; mkdir -p $d; n=$(ls -t $d/*.exr 2>/dev/null | head -1); [ -n "$n" ] && mv "$n" $W/cut/; timeout 7000 python3 scenes_hd.py $s render $d 1080 1920 $SPP > $W/log/$s.log 2>&1 || { echo "$s FAILED"; exit 0; }; python3 grade_hd.py $s $d $W/clips/$s.tmp.mp4 >> $W/log/$s.log 2>&1 && mv $W/clips/$s.tmp.mp4 $W/clips/$s.mp4 && echo "$s ok $(date +%T)"; }
export -f one; printf '%s\n' $L | xargs -P 2 -I{} bash -c 'one {}'
echo ALL DONE; ls $W/clips/s??.mp4 | wc -l
