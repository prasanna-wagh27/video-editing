# icecup franchise reel v5 (VO with "250 sq ft / ICECUP franchise" opener, v3 clean style)

- Footage: `public/footage.mp4` = hard link to `../icecup-franchise/public/footage.mp4` (gitignored proxy; see that README).
- Captions: `python3 scripts/align_whisper.py reels/icecup-v5/script_hi.txt reels/icecup-v5/public/vo.mp3 > reels/icecup-v5/captions.js`
- Audio: `python3 scripts/sfx_mix.py reels/icecup-v5 && python3 reels/icecup-v5/music.py` (beat drops at 4.95 s)
- Render: `COMP=Clean AUDIO=final.wav CRF=15 PRESET=slow scripts/render_encode.sh reels/icecup-v5 icecup_v5`
- Hook (0-11 s) = `HookClean` (yellow-led kinetic type, 3 shots); then v3's edit shifted to the new VO.
