"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 71.4
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
N = [3,3, 3,2, 3,2,3, 3,3, 3, 3, 3,3,4, 2,4, 4, 3,3, 3,3,2, 2,3,2, 3,2,2, 4,3,3, 4, 3,3, 3, 4, 3,2, 2, 4,3, 2,2,2, 2,2, 2,4,4,2,3, 4, 3,4, 1,3,3]; assert sum(N) == len(W), (sum(N), len(W))
KEY = set('लाखांचं लोन चेक चेकही थांबवला मसाल्यांचा ब्रँड ठरलं फायनल एकच प्रश्न घेणार कोण झोपच कॅन्सल चालू फॅक्टरीशी हजारांत पॅकिंग बॅग मार्केट लगेच उधारी हवं ग्राउंडवर सहा महिने एकही मशीन पक्क्या ऑर्डर्स सेटअप लाख अडकवले हप्त्यांनी बंद बनवणं सोपं विकणं खरं काम फॅक्टरी कस्टमर'.split())
SKIP = {'मशीन@17', 'लाखांचं@99'}; bare = lambda w: re.sub(r'[^\u0900-\u097F]', '', w)
lines = []; k = 0
for li, n in enumerate(N):
    ws = W[k:k+n]; nxt = W[k+n][1] if k+n < len(W) else 99; end = END.get(k+n-1, nxt); lines.append((max(0, ws[0][1]-.06), min(nxt-.06, end+.30), ws)); k += n
hl = lambda li, j, w: (bool(re.search(r'[₹०-९]', w)) or bare(w) in KEY) and not (bare(w) == 'मशीन' and lines[li][0] < 40)
# tags: start, end, label, value (text or count spec), colour, small line
Y, RD, G = 'y', 'r', 'g'
def inr(n):
    s = str(abs(int(round(n)))); h, t = s[:-3], s[-3:]
    h = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', h); return ((h+',') if h else '')+t
dev = lambda s: str(s).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
T = [
 dict(a=.05, b=2.00, l='मंजूर झालेलं लोन', v='₹१५,००,०००', at=.16, c=Y, k=.6),
 dict(a=2.30, b=4.69, l='मशीनवाल्याला दिला', v='ॲडव्हान्स चेक', at=3.60, c=Y, k=.7),
 dict(a=8.15, b=10.72, l='त्याचं स्वप्न', v='स्वतःचा मसाला ब्रँड', at=8.75, c=Y, k=.7),
 dict(a=15.35, b=17.32, l='अनुभवी मित्राचा', v='एकच प्रश्न', at=16.12, c=Y, k=.4),
 dict(a=17.60, b=19.60, l='मशीन आल्यावर माल', v='रोज बनेल', at=18.90, c=G, k=.75),
 dict(a=19.75, b=20.82, l='पण घेणारे ग्राहक', v='कोण?', at=20.38, c=RD, k=.75),
 dict(a=26.15, b=29.28, l='मशीन घेण्याऐवजी', v='चालू फॅक्टरी', at=27.66, c=G, k=.75),
 dict(a=29.55, b=32.48, l='स्वतःच्या नावाची पॅकिंग', v='₹५०,०००', at=29.76, c=G, k=.75),
 dict(a=36.05, b=38.82, l='स्वतः बॅग घेऊन', v='दुकानोदुकानी', at=36.30, c=Y, k=.8),
 dict(a=39.10, b=40.90, l='नवीन ब्रँड?', v='लगेच ठेवत नाहीत', at=40.00, c=RD, k=.9),
 dict(a=46.65, b=50.02, l='सहा महिन्यांत घेतलेल्या मशीन', v='एकही नाही', at=47.56, c=Y, k=.9, s2='तरी धंदा चालू', at2=49.24),
 dict(a=50.25, b=52.50, l='दर महिन्याला', v='पक्क्या ऑर्डर्स', at=51.01, c=G, k=.8),
 dict(a=52.70, b=54.67, l='ऑर्डर्स आल्यावरच', v='स्वतःचा सेटअप', at=53.21, c=G, k=.75),
 dict(a=54.95, b=57.47, l='पहिल्याच दिवशी अडकले असते', v='₹१५,००,०००', at=55.72, c=RD, k=.75),
 dict(a=57.75, b=61.24, l='कस्टमर शोधता शोधता', v='धंदा बंद', at=59.92, c=RD, k=.75),
 dict(a=61.42, b=62.94, l='माल बनवणं', v='सोपं', at=62.08, c=G, k=.75),
 dict(a=63.20, b=65.18, l='तो विकणं', v='हेच खरं काम', at=64.18, c=Y, k=.9),
]
# captions that land on white paper / phone screens: solid pill instead of the soft shadow -> top px
pill = lambda a: 1404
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
o.append('<div id="name" class="name clip" data-start="2.1" data-duration="65.0" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="67.35" data-duration="4.05" data-track-index="4"><div id="esh"></div><div id="eb"><div class="q" id="q1">आधी कस्टमर तयार करा,</div><div class="a" id="q2">मग फॅक्टरी टाका</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.4,ease:"none"},2.1);', 'tl.to("#nm",{opacity:0,duration:.2,ease:"none"},66.85);', 'tl.fromTo("#esh",{opacity:0},{opacity:1,duration:.4,ease:"none"},67.4);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.35,ease:"power3.out"},67.46);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},68.45);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},69.1);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.4,ease:"none"},69.3);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(30))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>masala-brand overlay</title><script src="gsap.min.js"></script><style>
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
