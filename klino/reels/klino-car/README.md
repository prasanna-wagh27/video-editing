# klino-car

Klino reel in the car format (see `../../style3d/README.md`). 69.8 s, 1080x1920, 30 fps. Voiceover = `public/vo.mp3` (same file as klino-intro), word times in `timing.json` (from klino-intro's `align.py`).

```bash
python3 main.py stills 0.5 6.5 12 15.3 19.9 23.9 26.8 32.9 35.6 40.2 44.5 49.2 53.8 56.8 60.8 64.5 68.9
mkdir -p out/parts
for r in "0 23.3" "23.3 46.6" "46.6 69.8"; do set -- $r; python3 main.py video out/parts/p_$1.mp4 public/vo.mp3 $1 $2 & done; wait
printf "file 'p_0.mp4'\nfile 'p_23.3.mp4'\nfile 'p_46.6.mp4'\n" > out/parts/list.txt
python3 main.py audio out/vo_sfx.wav     # VO + sound effects
ffmpeg -y -f concat -safe 0 -i out/parts/list.txt -i out/vo_sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af apad -t 69.8 -movflags +faststart out/klino_car_v2.mp4
```

## Scene timeline

| Shot | Time (s) | What happens |
|---|---|---|
| dive | 0.0-0.95 | Spiralling overhead dive onto the latte art, steam, chip "कॅफे मालकांसाठी" |
| coin | 0.95-3.1 | Low counter shot; a ₹5 coin tumbles down on "फक्त", lands on "५" with a flash and wobbles; "₹5 रोजचा खर्च" |
| card | 3.1-4.45 | A 3D Klino stamp card spins in above the counter with sparkles; chip "Digital Stamp Card" |
| rain | 4.45-7.85 | Coins and notes rain onto the counter, camera pulls back; counter "+₹15,000" then "+₹15-20K" |
| customers | 7.85-13.15 | Street: two customers walk into the cafe, chips "कॉफी ✓", "बिल ₹140", walk out |
| return_rate | 13.15-15.85 | Customer walks away down the street; counter "3 पुन्हा येणारे कस्टमर्स", chip "खूप कमी" |
| review_ask | 15.85-20.45 | Barista asks "Google Review द्याल?", customer says "हो, देतो!" and leaves; Google card "नवीन: 0", chip "विसरले" |
| klino | 20.45-24.6 | Camera swoops to the counter, Klino QR standee pops up; step chip "1 काऊंटरवर फक्त एक QR" |
| scan | 24.6-30.6 | Phone scans the QR, "App डाऊनलोड नको", stamp card opens |
| stamps | 30.6-33.4 | Step 2: big stamp card fills to 9/10, free-coffee slot glows, "१०वी कॉफी फ्री" |
| regular | 33.4-36.2 | Same customer walks back; chip changes from "वन-टाईम कस्टमर" to "Regular ✓" |
| growth | 36.2-42.0 | High wide street shot, customers stream in, "पुन्हा आले" ticks, counter 4 to 73, "+₹15-20K महिना" |
| reviews | 42.0-45.1 | Step 3 "5-Star Google Reviews": five gold stars pop over the cafe sign |
| ai_review | 45.1-52.2 | Phone: tap कॉफी / वातावरण / सर्व्हिस, AI review types, customer taps "Google वर पोस्ट करा" |
| no_fake | 52.2-54.3 | Card: "फेक रिव्ह्यूज ✕", "स्पॅम ✕" |
| safe | 54.3-57.45 | Green shield over the cafe, "बॅनची रिस्क नाही" |
| price | 57.45-61.9 | Cup orbit; "₹1,500 वर्षाला" then "₹5 दिवसाला" |
| cta | 61.9-67.55 | Dark screen with particles, "Comment KLINO" pill, stamp card filling to 10/10 |
| end | 67.55-69.8 | Off-white brand card: Klino logo, "कस्टमर्स परत येतात. रिव्ह्यूज वाढतात.", "Comment KLINO", klino.in |
