# icecup franchise reel v3 (new VO + script, footage-first)

- Same footage as `../icecup-franchise` (`public/footage.mp4` is a hard link to its gitignored proxy; rebuild it there first, then `ln ../../icecup-franchise/public/footage.mp4 public/footage.mp4`).
- Captions: `python3 scripts/align_whisper.py reels/icecup-v3/script_hi.txt reels/icecup-v3/public/vo.mp3 > reels/icecup-v3/captions.js`
- Audio: `python3 scripts/sfx_mix.py reels/icecup-v3 && python3 reels/icecup-v3/music.py`
- Render: `COMP=Clean AUDIO=final.wav CRF=15 PRESET=slow scripts/render_encode.sh reels/icecup-v3 icecup_v3`
- Edit = `CLIPS` / `TRANS` in reel.jsx; on screen only `HookClean`, `Captions`, `CtaClean`.
