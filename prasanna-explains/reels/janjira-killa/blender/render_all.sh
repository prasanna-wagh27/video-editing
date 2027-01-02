#!/bin/bash
# render_all.sh <work dir> [shots...] : 2 shots at a time -> EXR (every 2nd frame, every frame for FAST shots) -> graded 1080x1920 clips. Resumable: run the same command again.
B=$(dirname "$(readlink -f "$0")"); W=$1; shift; mkdir -p "$W/exr" "$W/clips" "$W/log"; export B W; export SHOTS="$B/shots.json"
# little disk left and plenty of memory: keep the working frames in memory (only when none are waiting on disk)
[ ! -L "$W/exr" ] && [ -z "$(ls -A "$W/exr")" ] && [ $(df -Pk "$W" | awk "NR==2{print \$4}") -lt 7000000 ] && [ $(awk "/MemAvailable/{print \$2}" /proc/meminfo) -gt 11000000 ] && rmdir "$W/exr" && mkdir -p /dev/shm/janjira_exr && ln -s /dev/shm/janjira_exr "$W/exr"
S=("$@"); [ ${#S[@]} -eq 0 ] && S=($(python3 -c "import json;print(*json.load(open('$B/shots.json'))['cuts'])"))
one(){ s=$1; [ -f "$W/clips/$s.mp4" ] && exit 0
  THREADS=2 python3 "$B/scenes.py" $s render "$W/exr" ${RES:-1080 1920 4} > "$W/log/$s.log" 2>&1; grep -q "DONE" "$W/log/$s.log" || { echo "$s FAILED"; exit 1; }
  python3 "$B/grade_r.py" $s "$W/exr" "$W/clips/$s.tmp.mp4" >> "$W/log/$s.log" 2>&1 && mv "$W/clips/$s.tmp.mp4" "$W/clips/$s.mp4" && { [ -n "$KEEP" ] || rm -f "$W/exr/${s}_"*.exr; echo "$s $(grep DONE "$W/log/$s.log")"; } || echo "$s GRADE FAILED"; }
export -f one; printf "%s\n" "${S[@]}" | xargs -P2 -I{} bash -c 'one {}'
