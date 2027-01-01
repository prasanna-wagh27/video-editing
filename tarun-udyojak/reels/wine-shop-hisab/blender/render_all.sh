#!/bin/bash
# render_all.sh <work dir> [shots...] : 2 shots at a time -> EXR (every 2nd frame, every frame for FAST shots) -> graded 1080x1920 clips. Resumable: run the same command again.
B=$(dirname "$(readlink -f "$0")"); W=$1; shift; mkdir -p "$W/exr" "$W/clips" "$W/log"; export B W; export SHOTS="$B/shots.json"
S=("$@"); [ ${#S[@]} -eq 0 ] && S=($(python3 -c "import json;print(*json.load(open('$B/shots.json'))['cuts'])"))
one(){ s=$1; [ -f "$W/clips/$s.mp4" ] && exit 0
  THREADS=${TH:-2} python3 "$B/scenes.py" $s render "$W/exr" ${RES:-720 1280 8} > "$W/log/$s.log" 2>&1; grep -q "DONE" "$W/log/$s.log" || { echo "$s FAILED"; exit 1; }
  python3 "$B/grade_r.py" $s "$W/exr" "$W/clips/$s.tmp.mp4" >> "$W/log/$s.log" 2>&1 && mv "$W/clips/$s.tmp.mp4" "$W/clips/$s.mp4" && { [ -n "$KEEP" ] || rm -f "$W/exr/${s}_"*.exr; echo "$s $(grep DONE "$W/log/$s.log")"; } || echo "$s GRADE FAILED"; }
export -f one; printf "%s\n" "${S[@]}" | xargs -P${LANES:-2} -I{} bash -c 'one {}'
