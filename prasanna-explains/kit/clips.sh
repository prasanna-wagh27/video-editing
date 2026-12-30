#!/bin/bash
# contact sheet of rendered clips, 5 frames each (two are neighbours, so in-between smears show): clips.sh <work> <out.jpg> s01 s02 ...
set -euo pipefail; W=$1; O=$2; shift 2; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; i=0
for s in "$@"; do
  n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$W/clips/$s.mp4")
  for k in 1 $((n/3)) $((n/3+1)) $((n*2/3)) $((n-2)); do ffmpeg -v error -y -i "$W/clips/$s.mp4" -vf "select=eq(n\,$k),scale=360:-1" -frames:v 1 "$T/$(printf %03d $i).png"; i=$((i+1)); done
done
ffmpeg -v error -y -framerate 1 -i "$T/%03d.png" -vf "tile=10x$(((i+9)/10)):padding=4" -frames:v 1 -q:v 3 "$O"; echo "$O"
