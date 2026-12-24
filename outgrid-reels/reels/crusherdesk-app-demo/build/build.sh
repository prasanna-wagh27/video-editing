#!/usr/bin/env bash
# build.sh <scratch dir with screen.mp4, L/, caps.json, a.m4a> <out.mp4> : renders 4 parts at once, joins, muxes
set -euo pipefail; cd "$(dirname "$0")"; S=$1; N=$(python3 -c "from edit import TOTAL;print(round(TOTAL*30))"); P=()
for i in 0 1 2 3; do python3 render.py "$S" frames "$S/p$i.mp4" $((N*i/4)) $((N*(i+1)/4)) & P+=($!); done
for p in "${P[@]}"; do wait $p; done
for i in 0 1 2 3; do echo "file '$S/p$i.mp4'"; done > "$S/parts.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$S/parts.txt" -i "$S/a.m4a" -c copy -movflags +faststart "$2"
