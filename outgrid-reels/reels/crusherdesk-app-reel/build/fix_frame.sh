#!/usr/bin/env bash
# usage (from outgrid-reels/): reels/crusherdesk-app-reel/build/fix_frame.sh <frame> [video]
# Replaces one badly painted frame (headless Chrome sometimes drops a layer for one frame) with a freshly rendered still.
set -euo pipefail
R=reels/crusherdesk-app-reel; N=$1; V=${2:-$R/out/crusherdesk_app_reel_v1.mp4}; T=$(mktemp -d)
node scripts/stills_fast.mjs $R $T 1 $N >/dev/null 2>&1
ffmpeg -v error -y -i $V -i $T/f_$N.png -filter_complex "[1:v]scale=out_color_matrix=bt601:out_range=tv,format=yuv420p[p];[0:v][p]overlay=0:0:enable='eq(n,$N)'" -map 0:a -c:a copy -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -movflags +faststart $T/o.mp4
mv $T/o.mp4 $V
