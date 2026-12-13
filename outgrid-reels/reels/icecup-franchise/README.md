# icecup franchise reel (Marathi, real footage)

- `raw.mov`: the shop walkthrough (720x1280, 60 fps). `public/vo.mp3`: ElevenLabs VO. `public/poster.png`: the franchise poster (contact number, product cup crop `public/cup.png`).
- Footage proxy (gitignored, rebuild with):
  `ffmpeg -i raw.mov -an -vf "hqdn3d=1.2:1.2:2:2,scale=1080:1920:flags=lanczos,eq=contrast=1.07:saturation=1.22:gamma=0.97,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03,unsharp=5:5:0.9:5:5:0.0,cas=0.35,fps=60" -c:v libx264 -preset fast -crf 13 -g 20 -pix_fmt yuv420p public/footage.mp4`
- Captions: `python3 scripts/align_whisper.py reels/icecup-franchise/script_hi.txt reels/icecup-franchise/public/vo.mp3 > reels/icecup-franchise/captions.js`
- Audio: `python3 scripts/sfx_mix.py reels/icecup-franchise && python3 reels/icecup-franchise/music.py` (-> public/final.wav)
- Render: `AUDIO=final.wav scripts/render_encode.sh reels/icecup-franchise icecup_franchise_v1`
- Edit (source clips, speed, zoom) = `CLIPS` in reel.jsx; scene overlays = Hook, Enter, Reveal, Space, Flavour, Support, Compact, Legal, Money, Cta.
