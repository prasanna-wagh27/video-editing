Rebuild (S = any scratch dir, run from the reel folder):
1. `ffmpeg -i public/recording.mp4 -vf "crop=726:1622:177:149,fps=30" -an -c:v libx264 -crf 8 -g 1 $S/screen.mp4`
2. `python3 build/captions.py align.log $S/caps.json; node build/layers.mjs $S/L; node build/layers.mjs $S/L $S/caps.json.w`
3. VO to 48 kHz mono `vo.wav`, `build/cut_word.py 105.27 105.585 vo_cut.wav` (removes "रोख"; its vo.wav path is hardcoded at the top), then loudnorm -> `$S/a.m4a`
4. `build/build.sh $S out.mp4`. All cut points and zooms are in `build/edit.py`.
