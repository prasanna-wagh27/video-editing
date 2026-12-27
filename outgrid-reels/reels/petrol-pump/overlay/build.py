"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 102.0
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
N = [3, 4, 3, 3, 1, 3, 3, 4, 3, 3, 3, 4, 3, 2, 3, 3, 3, 4, 3, 3, 2, 3, 3, 3, 2, 3, 4, 2, 3, 3, 3, 4, 3, 3, 1, 4, 1, 4, 5, 3, 3, 3, 2, 2, 4, 2, 4, 3, 4, 3, 3, 3, 3, 2, 4, 4, 2, 3, 3, 3, 4, 4, 5, 4, 3, 4, 2, 4, 4, 2]; assert sum(N) == len(W), (sum(N), len(W))
KEY = set('लाखांचा गल्ला खिशात किती कोटी दीड रुपये शेठ ऑइल कंपनी टॅक्समध्ये कमिशन लाख हजार खर्च पगार वजा कर्ज व्याज तिथेच शांत खिशातून भरावे फिटलं हायवेवर लिटरचा नावाचा नफा कमेंटमध्ये अंदाजे'.split())
bare = lambda w: re.sub(r'[^\u0900-\u097F]', '', w)
lines = []; k = 0
for li, n in enumerate(N):
    ws = W[k:k+n]; nxt = W[k+n][1] if k+n < len(W) else 99; end = END.get(k+n-1, nxt); lines.append((max(0, ws[0][1]-.06), min(nxt-.06, end+.30), ws)); k += n
hl = lambda li, j, w: (bool(re.search(r'[₹०-९]', w)) or bare(w) in KEY)
# tags: start, end, label, value (text or count spec), colour, small line
Y, RD, G = 'y', 'r', 'g'
def inr(n):
    s = str(abs(int(round(n)))); h, t = s[:-3], s[-3:]
    h = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', h); return ((h+',') if h else '')+t
dev = lambda s: str(s).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
T = [
 dict(a=.04, b=3.50, l='पंपाचा रोजचा गल्ला', n=(0,500000,.25,1.85,'₹',''), at=.10, c=Y),
 dict(a=3.72, b=6.15, l='मालकाच्या खिशात', v='किती उरतात?', at=4.74, c=Y),
 dict(a=8.56, b=11.36, l='पंप उभारायचा खर्च', v='₹१ कोटी', at=8.60, c=Y),
 dict(a=11.50, b=13.95, l='रोजची इंधन विक्री', n=(0,5000,11.70,12.60,'',' <i>लिटर</i>'), at=11.74, c=G),
 dict(a=14.08, b=17.27, l='पेट्रोल + डिझेल (लिटर)', v='२,००० + ३,०००', at=14.12, c=G),
 dict(a=17.45, b=20.66, l='महिन्याचा टर्नओव्हर', v='₹१.५ कोटी', at=19.40, c=Y),
 dict(a=20.86, b=23.72, l='गावात चर्चा', v='रोहित शेठ झाला!', at=22.13, c=Y),
 dict(a=23.90, b=28.26, l='ऑइल कंपनी आणि टॅक्सला', v='९६% पैसे', at=24.27, c=RD),
 dict(a=28.42, b=30.78, l='मालकाला मिळतं फक्त', v='ठरलेलं कमिशन', at=29.57, c=G),
 dict(a=30.93, b=33.20, l='पेट्रोल: एका लिटरमागे', v='₹४.४०', at=32.05, c=G),
 dict(a=33.36, b=35.27, l='डिझेल: एका लिटरमागे', v='₹३.००', at=34.49, c=G),
 dict(a=35.45, b=39.58, l='महिन्याचं एकूण कमिशन', n=(0,534000,36.20,38.50,'₹',''), at=36.16, c=G, s2='रोज ₹१७,८०० × ३० दिवस', at2=36.4),
 dict(a=39.76, b=41.42, l='आता यातून', v='खर्च सुरू', at=40.27, c=RD),
 dict(a=41.58, b=45.73, l='१० जणांचा स्टाफ + मॅनेजर', v='₹१,६०,०००', at=44.09, c=RD),
 dict(a=45.90, b=49.70, l='लाईट + जनरेटरचं डिझेल', v='₹४५,०००', at=48.35, c=RD),
 dict(a=49.88, b=52.91, l='मेंटेनन्स + इतर खर्च', v='₹५५,०००', at=51.61, c=RD),
 dict(a=53.06, b=57.07, l='खर्च वजा करून उरले', n=(534000,274000,53.40,55.60,'₹',''), at=53.10, c=G, s2='एकूण खर्च ₹२,६०,०००', at2=53.6),
 dict(a=57.26, b=61.44, l='डोक्यावर कर्ज', v='₹८० लाख', at=57.88, c=RD, s2='+ वर्किंग कॅपिटलचं व्याज', at2=59.78),
 dict(a=61.60, b=64.79, l='दर महिन्याला तिथेच जातात', v='₹१,२०,०००', at=62.23, c=RD),
 dict(a=64.98, b=69.79, l='₹१ कोटी लावून हातात', n=(274000,154000,66.30,68.40,'₹',''), at=65.80, c=Y),
 dict(a=69.98, b=71.92, l='पण पंप असेल', v='शांत रोडवर', at=70.54, c=RD),
 dict(a=72.10, b=75.24, l='रोजची विक्री फक्त', n=(5000,2000,72.95,74.05,'',' <i>लिटर</i>'), at=72.55, c=RD),
 dict(a=75.42, b=78.42, l='महिन्याचं कमिशन', v='₹२.१४ लाख', at=75.75, c=RD, s2='खर्च मात्र ₹२.६० लाख', at2=77.0),
 dict(a=78.62, b=82.20, l='हप्त्याचे पैसे', v='स्वतःच्या खिशातून', at=80.62, c=RD),
 dict(a=82.36, b=83.57, l='₹८० लाखांचं कर्ज', v='फिटलं', at=82.70, c=G, top=1120),
 dict(a=83.74, b=86.27, l='हायवेवर रोज', n=(2000,10000,84.20,85.10,'',' <i>लिटर</i>'), at=84.0, c=G),
 dict(a=86.46, b=90.00, l='हाच पंप, दर महिन्याला', v='₹५ ते ₹७ लाख', at=88.01, c=G),
 dict(a=90.17, b=91.76, l='खेळ पंपाच्या नावाचा', v='नाही', at=91.25, c=RD),
 dict(a=91.92, b=93.46, l='खरा खेळ', v='रोजचे लिटर', at=92.30, c=G),
 dict(a=93.62, b=94.99, l='पंपानुसार बदलतात', v='अंदाजे आकडे', at=93.69, c=Y),
 dict(a=95.16, b=98.34, l='ओळखीत कोणाचा', v='पंप आहे का?', at=96.00, c=Y),
]
# captions that land on white paper / phone screens: solid pill instead of the soft shadow -> top px
pill = lambda a: 1560 if a < 3.4 else 1404
o = []; js = []
for li, (a, b, ws) in enumerate(lines):
    sp = ' '.join(f'<span id="w{li}_{j}" class="w{" k" if hl(li, j, w) else ""}">{html.escape(w)}</span>' for j, (w, t) in enumerate(ws))
    o.append(f'<div id="c{li}" class="cap clip{" pill" if pill(a) else ""}"{f' style="top:{pill(a)}px"' if pill(a) else ''} data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="1"><p id="p{li}">{sp}</p></div>')
    js.append(f'tl.fromTo("#p{li}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{a:.3f});')
    for j, (w, t) in enumerate(ws):
        if t > a+.1: js.append(f'tl.fromTo("#w{li}_{j}",{{opacity:.42}},{{opacity:1,duration:.12,ease:"none"}},{t-.03:.3f});')
for n, t in enumerate(T):
    a, b = t['a'], t['b']; cnt = t.get('n'); val = f'<span id="n{n}">{cnt[4]}{dev(inr(cnt[0]))}</span>{cnt[5]}' if cnt else t['v']; sm = ''
    if 'm' in t: sm = f'<div id="s{n}" class="s">{t["s"]} <b id="m{n}">₹{dev(inr(t["m"][0]))}</b></div>'
    if 's2' in t: sm = f'<div id="s{n}" class="s">{t["s2"]}</div>'
    o.append(f'<div id="t{n}" class="tag clip {t["c"]}" style="left:{t.get("x", 84)}px;top:{t.get("top", 236)}px" data-start="{a}" data-duration="{b-a:.3f}" data-track-index="2"><div id="sh{n}" class="sh"></div><div id="tb{n}" class="tb"><div id="bar{n}" class="bar"></div><div class="l" id="l{n}">{t["l"]}</div><div class="v" id="v{n}">{val}</div>{sm}</div></div>')
    js += [f'tl.fromTo("#sh{n}",{{opacity:0}},{{opacity:{t.get("k", 1)},duration:.3,ease:"none"}},{a});', f'tl.to("#sh{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});', f'tl.fromTo("#tb{n}",{{opacity:0}},{{opacity:1,duration:.18,ease:"none"}},{a});', f'tl.fromTo("#bar{n}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power3.out"}},{a});', f'tl.fromTo("#l{n}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a+.08:.3f});', f'tl.fromTo("#v{n}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:.32,ease:"power3.out"}},{t["at"]-.04:.3f});', f'tl.to("#tb{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});']
    if sm: js.append(f'tl.fromTo("#s{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{(t["m"][2]-.35 if "m" in t else t.get("at2", t["at"]+.5)):.3f});')
    if cnt: js.append(f'count("#n{n}",{cnt[0]},{cnt[1]},{cnt[2]},{cnt[3]},"{cnt[4]}");')
    if 'm' in t: js.append(f'count("#m{n}",{t["m"][0]},{t["m"][1]},{t["m"][2]},{t["m"][3]},"₹");')
# persistent small name, end card
o.append('<div id="name" class="name clip" data-start="3.6" data-duration="94.7" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="98.42" data-duration="3.58" data-track-index="4"><div id="esh"></div><div id="eb"><div class="q" id="q1">खरा नफा किती उरतो?</div><div class="a" id="q2">कमेंटमध्ये सांगा</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div><div class="h" id="q6">सगळे आकडे अंदाजे आहेत</div></div></div>')
js += ['tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.4,ease:"none"},3.6);', 'tl.to("#nm",{opacity:0,duration:.2,ease:"none"},98.1);', 'tl.fromTo("#esh",{opacity:0},{opacity:1,duration:.3,ease:"none"},98.44);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.3,ease:"power3.out"},98.46);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.35,ease:"power3.out"},98.72);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},99.3);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.4,ease:"none"},99.5);', 'tl.fromTo("#q6",{opacity:0},{opacity:.85,duration:.4,ease:"none"},99.7);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(len(C)-1))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>petrol-pump overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:90px;width:900px;top:1408px;text-align:center}} .cap p{{font-weight:500;font-size:51px;line-height:1.35;white-space:nowrap;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.65),0 0 30px rgba(0,0,0,.45)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:800px}} .tb{{position:relative;display:inline-block;padding:16px 38px 8px 40px;border-radius:22px;background:rgba(14,16,20,.70);text-shadow:0 1px 6px rgba(0,0,0,.45)}} .sh{{position:absolute;left:-190px;top:-150px;width:820px;height:470px;display:none}} .cap::before{{content:"";position:absolute;left:-20px;right:-20px;top:-50px;bottom:-50px;background:radial-gradient(closest-side,rgba(8,10,14,.40),rgba(8,10,14,.20) 58%,rgba(8,10,14,0))}} .cap p{{position:relative}} .cap.pill::before{{display:none}} .cap.pill p{{display:inline-block;padding:13px 36px 3px;border-radius:40px;background:rgba(14,16,20,.62);text-shadow:0 1px 6px rgba(0,0,0,.45)}} .bar{{position:absolute;left:18px;top:22px;bottom:20px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}} .l{{font-weight:500;font-size:36px;line-height:1.35}} .v{{font-weight:600;font-size:70px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-weight:500;font-size:40px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 8px rgba(0,0,0,.6)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.wa{{height:62px;width:62px;vertical-align:-10px;margin-right:16px}} em{{font-style:normal;font-weight:600;font-size:64px;line-height:1.28;color:var(--c)}} #esh{{position:absolute;left:-60px;top:-160px;width:1200px;height:640px;background:radial-gradient(closest-side,rgba(8,10,14,.62),rgba(8,10,14,.36) 55%,rgba(8,10,14,0))}} #eb{{position:relative}} .end{{position:absolute;left:0;top:250px;width:1080px;text-align:center;text-shadow:0 0 3px rgba(0,0,0,.4),0 2px 14px rgba(0,0,0,.55)}} .q{{font-weight:600;font-size:64px;line-height:1.3}} .a{{font-weight:600;font-size:76px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
</style></head><body><div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-start="0" data-duration="{DUR}">
{pv}{chr(10).join(o)}
</div><script>
const D="०१२३४५६७८९",inr=n=>{{let s=String(Math.round(n)),t=s.slice(-3),h=s.slice(0,-3).replace(/\\B(?=(\\d\\d)+$)/g,",");return ((h?h+",":"")+t).replace(/\\d/g,d=>D[d])}};
const tl=gsap.timeline({{paused:true}});
function count(id,a,b,t0,t1,p){{const e=document.querySelector(id),q={{v:a}};tl.to(q,{{v:b,duration:t1-t0,ease:"power2.inOut",onUpdate(){{e.textContent=p+inr(q.v)}}}},t0)}}
{chr(10).join(js)}
window.__timelines=window.__timelines||{{}};window.__timelines["root"]=tl;
</script></body></html>''')
print(len(lines), 'lines', len(T), 'tags')
