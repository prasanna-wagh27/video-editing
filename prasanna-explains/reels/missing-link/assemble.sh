#!/bin/bash
# graded clips + overlay PNGs + mix.wav -> mp4. assemble.sh <work> <out.mp4>
set -euo pipefail; D=$(dirname "$(readlink -f "$0")"); W=$1; L=$(mktemp); for s in $(python3 -c "import json;print(*json.load(open('$D/blender/shots.json'))['cuts'])"); do echo "file '$W/clips/$s.mp4'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -framerate 30 -i "$W/ov/%05d.png" -i $D/public/mix.wav -filter_complex "[0:v]format=gbrp[b];[1:v]format=gbrap[o];[b][o]overlay=format=gbrp:eof_action=pass,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 19 -maxrate 5.4M -bufsize 11M -profile:v high -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart -t $(python3 -c "import json;print(json.load(open('$D/blender/shots.json'))['dur'])") "$2"
rm -f $L; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of compact "$2"
