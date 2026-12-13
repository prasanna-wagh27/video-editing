# icecup franchise reel v4 (v3 script/VO, v1-style vectors ~20% lighter)

- Footage: `public/footage.mp4` = hard link to `../icecup-franchise/public/footage.mp4` (gitignored proxy; see that README).
- Captions = v3's (`captions.js`, Whisper-aligned). Audio: `python3 scripts/sfx_mix.py reels/icecup-v4 && python3 reels/icecup-v4/music.py`
- Render: `CRF=15 PRESET=slow AUDIO=final.wav scripts/render_encode.sh reels/icecup-v4 icecup_v4`
- Scenes: Hook, Enter, Reveal, Space, Flavour, Invest (new), Support, Legal, Cta.
