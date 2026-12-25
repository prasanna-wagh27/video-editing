# CrusherDesk app reel (54 s, Marathi)

Short reel cut from the real app recording. Contact number **8010950380** is in the header of every frame and large on the end card.

- `cues.mjs`: which second of the recording plays at which second of the voice-over
- `reel.jsx`: scenes. Everything on the phone, and each piece lifted off it, is the recording. The night hook's slips and chats are illustrative.
- `captions_raw.js`: word times from `scripts/align_whisper.py`

Rebuild (from `outgrid-reels/`):

    reels/crusherdesk-app-reel/build/extract.sh     # app frames from ../crusherdesk-app-demo/public/recording.mp4
    reels/crusherdesk-app-reel/build/mix.sh         # voice + effects + music (MUSIC_DB=-60 for no music)
    AUDIO=final.wav CONC=4 scripts/render_encode.sh reels/crusherdesk-app-reel crusherdesk_app_reel_v1
    # if one frame loses a layer (blink): reels/crusherdesk-app-reel/build/fix_frame.sh <frame>

Music: ElevenLabs Music, generated for this reel.
