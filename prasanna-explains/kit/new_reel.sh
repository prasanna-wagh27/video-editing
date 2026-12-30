#!/bin/bash
# start a reel from missing-link: kit/new_reel.sh <name> <voice.mp3> <script.txt>
set -euo pipefail; K=$(dirname "$(readlink -f "$0")"); P=$K/../reels; D=$P/$1; S=$P/missing-link
[ -e "$D" ] && { echo "$D already exists" >&2; exit 1; }
[ -f "$2" ] && [ -f "$3" ] || { echo "voice or script file not found" >&2; exit 1; }
mkdir -p "$D"/{audio,public,out,blender,cover}; cp "$S"/{align,vo_edit,timing,sound}.py "$S/assemble.sh" "$S/.gitignore" "$D/"
cp "$S"/blender/*.{py,sh,npz} "$D/blender/"; cp -r "$S/overlay" "$D/"; cp "$S"/cover/*.{html,cjs} "$D/cover/"
cp "$2" "$D/audio/vo_raw.mp3"; cp "$3" "$D/script.txt"
cat <<T
Created $D. These still hold the Missing Link reel's content and must be rewritten:
  align.py        SAY (how numbers and English words are spoken)
  timing.py       shot list          blender/scenes.py  one function per shot, FAST
  overlay/data.py coloured words, concept name, SIGN    overlay/index.html  top-left chip, UP
  sound.py        effect times       cover/cover.html, blender/cover.py
T
