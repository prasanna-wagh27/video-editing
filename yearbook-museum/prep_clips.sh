#!/bin/bash
# phone clips -> upright 30 fps picture sequences for the living frames: prep_clips.sh <uploads> <out>
while read n id ss; do f=$(ls $1/$id*); mkdir -p $2/$n; ffmpeg -v error -y -ss $ss -i "$f" -t 5.4 -an -vf "fps=30,scale='if(gt(iw,ih),1100,-2)':'if(gt(iw,ih),-2,1100)'" -q:v 3 $2/$n/%04d.jpg < /dev/null & done <<L
van 0ec0ae0b 0.4
zip 3d9e9914 0
river 86ee21b4 1
car 9fde5398 1.2
food d09e8b08 0
cup d4917dfa 0.5
boat d5a9b4f9 8
resto ca41f8ee 0.3
L
wait
