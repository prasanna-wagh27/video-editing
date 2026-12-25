#!/usr/bin/env bash
# usage (from outgrid-reels/): reels/crusherdesk-app-reel/build/mix.sh -> public/final.wav (voice + sfx + music, music dips under the voice)
set -euo pipefail
R=reels/crusherdesk-app-reel/public; D=54.2
python3 scripts/sfx_mix.py reels/crusherdesk-app-reel
g="[0:a]apad,atrim=0:$D,aresample=48000,asplit[v][k];[1:a]aresample=48000,atrim=0.3:$(python3 -c "print($D+.3)"),asetpts=PTS-STARTPTS,volume=${MUSIC_DB:--13}dB,afade=t=out:st=53:d=1.2[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=450[md];[v][md]amix=inputs=2:duration=first:normalize=0"
I=$(ffmpeg -hide_banner -i $R/mix.wav -i $R/music.mp3 -filter_complex "$g,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | grep -oP '"input_i" : "\K[-0-9.]+')
ffmpeg -v error -y -i $R/mix.wav -i $R/music.mp3 -filter_complex "$g,volume=$(python3 -c "print(-14.2-($I))")dB,alimiter=limit=0.80:level=false:attack=2:release=60" -ar 48000 -c:a pcm_s16le $R/final.wav
ffmpeg -hide_banner -i $R/final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
