"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 100.0
L = json.load(open(H+'/../captions.json'))
KEY = {'रोज','खिशात','उरतात?','कर्ज','घेतला.','तीन','टर्नओव्हर','शेठ','खर्च','झीज,','मेंटेनन्ससाठी','पगार','भत्ता','इन्शुरन्स,','टॅक्स','हप्ता,','फक्त','पावसाळ्यात','उलट','तोटा','किमान','फिटलं','बदलतं.','नियमित','नियंत्रणात','जास्त','वर्षभर','कामाचा','अंदाजे','आयकरापूर्वीचा','रेट','कमेंटमध्ये'}
SKIP = set()
lines = []
for i, l in enumerate(L):
    nxt = L[i+1]['w'][0][1] if i+1 < len(L) else 99; lines.append((max(0, l['w'][0][1]-.06), min(nxt-.06, l['b'] or 99), l['w']))
hl = lambda li, j, w: (bool(re.search(r'[₹०-९]', w)) or w in KEY) and (li, j) not in SKIP
# tags: start, end, label, value (text or count spec), colour, small line
Y, RD, G = 'y', 'r', 'g'
def inr(n):
    s = str(abs(int(round(n)))); h, t = s[:-3], s[-3:]
    h = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', h); return ((h+',') if h else '')+t
dev = lambda s: str(s).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
T = [
 dict(a=1.2, b=3.18, l='रोजची कमाई', v='₹१२,०००', at=1.54, c=Y, k=.4),
 dict(a=11.05, b=13.95, l='नवीन १०-टायरी हायवा', v='₹५० लाख', at=11.30, c=Y, k=.4),
 dict(a=14.35, b=16.0, l='एका ट्रिपचे', v='₹४,०००', at=14.96, c=Y, k=1),
 dict(a=16.3, b=19.25, l='येणं-जाणं', v='४० किमी', at=18.22, c=Y, k=.4),
 dict(a=19.5, b=22.4, l='३ ट्रिप × ₹४,०००', v='₹१२,००० रोज', at=20.88, c=Y, k=.4),
 dict(a=24.75, b=27.3, l='₹१२,००० × २५ दिवस', v='', at=26.10, c=G, k=.7, n=(0,300000,25.7,26.7,'','')),
 dict(a=32.95, b=34.95, l='मायलेज', v='३ किमी / लिटर', at=33.10, c=Y, k=.4),
 dict(a=35.2, b=38.4, l='१,००० लिटर × ₹९५', v='', at=35.30, c=RD, k=.9, n=(0,95000,35.4,37.4,'','')),
 dict(a=38.75, b=42.65, l='टायर, सर्व्हिसिंग, मेंटेनन्स', v='₹४०,०००', at=41.54, c=RD, k=1),
 dict(a=43.1, b=45.35, l='डिझेल, मेंटेनन्सनंतर उरले', v='₹१,६५,०००', at=43.80, c=G, k=.9),
 dict(a=46.1, b=48.78, l='ड्रायव्हरचा पगार + भत्ता', v='₹३०,०००', at=48.02, c=RD, k=.6),
 dict(a=49.0, b=52.42, l='इन्शुरन्स, टॅक्स, इतर खर्च', v='₹१५,०००', at=51.24, c=RD, k=.9),
 dict(a=53.45, b=56.24, l='बँकेचा हप्ता', v='₹९०,०००', at=54.70, c=RD, k=.4),
 dict(a=57.6, b=60.62, l='अक्षयच्या हातात', v='', at=57.7, c=Y, k=.9, n=(300000,30000,57.8,59.75,'','')),
 dict(a=61.0, b=63.6, l='पावसाळ्यात काम', v='फक्त १५ दिवस', at=61.82, c=RD, k=.4),
 dict(a=64.75, b=68.2, l='खिशातून भरावे लागतात', v='₹३६,०००', at=66.16, c=RD, k=.5),
 dict(a=70.0, b=72.85, l='तोटा टाळायला किमान', v='२१ दिवस', at=71.02, c=Y, k=.6),
 dict(a=73.1, b=76.1, l='कर्ज फिटल्यावर', v='५ वर्षांनी', at=73.30, c=G, k=.4),
 dict(a=80.8, b=84.45, l='महिन्याची शक्य कमाई', v='₹१ लाख+', at=81.52, c=G, k=.4),
 dict(a=86.2, b=88.25, l='खरा खेळ', v='वर्षभर काम', at=86.40, c=G, k=.6),
]
PAPER = [(35.0, 38.4), (42.7, 45.4), (88.3, 91.7)]  # subtitle can touch the white ledger page here: a dark strip fitted to the text, brighter unspoken words
on_paper = lambda a: any(x <= a < y for x, y in PAPER)
o = []; js = []
for li, (a, b, ws) in enumerate(lines):
    sp = ' '.join(f'<span id="w{li}_{j}" class="w{" k" if hl(li, j, w) else ""}">{html.escape(w)}</span>' for j, (w, t) in enumerate(ws))
    o.append(f'<div id="c{li}" class="cap{" pp" if on_paper(a) else ""} clip" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="1"><p id="p{li}">{sp}</p></div>')
    js.append(f'tl.fromTo("#p{li}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{a:.3f});')
    for j, (w, t) in enumerate(ws):
        if t > a+.1: js.append(f'tl.fromTo("#w{li}_{j}",{{opacity:{.68 if on_paper(a) else .42}}},{{opacity:1,duration:.12,ease:"none"}},{t-.03:.3f});')
for n, t in enumerate(T):
    a, b = t['a'], t['b']; cnt = t.get('n'); val = f'<span id="n{n}">₹{dev(inr(cnt[0]))}</span>{cnt[5]}' if cnt else t['v']; sm = ''
    if 'm' in t: sm = f'<div id="s{n}" class="s">{t["s"]} <b id="m{n}">₹{dev(inr(t["m"][0]))}</b></div>'
    if 's2' in t: sm = f'<div id="s{n}" class="s">{t["s2"]}</div>'
    o.append(f'<div id="t{n}" class="tag clip {t["c"]}" style="left:{t.get("x", 84)}px;top:{t.get("y", 236)}px" data-start="{a}" data-duration="{b-a:.3f}" data-track-index="2"><div id="sh{n}" class="sh"></div><div id="tb{n}" class="tb"><div id="bar{n}" class="bar"></div><div class="l" id="l{n}">{t["l"]}</div><div class="v" id="v{n}">{val}</div>{sm}</div></div>')
    js += [f'tl.fromTo("#sh{n}",{{opacity:0}},{{opacity:{t.get("k", 1)},duration:.3,ease:"none"}},{a});', f'tl.to("#sh{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});', f'tl.fromTo("#bar{n}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power3.out"}},{a});', f'tl.fromTo("#l{n}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a+.08:.3f});', f'tl.fromTo("#v{n}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:.32,ease:"power3.out"}},{t["at"]-.04:.3f});', f'tl.to("#tb{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});']
    if sm: js.append(f'tl.fromTo("#s{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{(t["m"][2]-.35 if "m" in t else t["at"]+.5):.3f});')
    if cnt: js.append(f'count("#n{n}",{cnt[0]},{cnt[1]},{cnt[2]},{cnt[3]},"₹");')
    if 'm' in t: js.append(f'count("#m{n}",{t["m"][0]},{t["m"][1]},{t["m"][2]},{t["m"][3]},"₹");')
# persistent small name, end card
o.append('<div id="name" class="name clip" data-start="0.4" data-duration="95.6" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="96.35" data-duration="3.65" data-track-index="4"><div id="eb"><div class="q" id="q1">तुमच्या भागात १०-टायरी हायवाचा</div><div class="a" id="q2">रेट काय चालू आहे?</div><div class="h" id="q3">कमेंटमध्ये सांगा</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.5,ease:"none"},.4);', 'tl.to("#nm",{opacity:0,duration:.25,ease:"none"},95.75);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},96.42);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},96.62);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},97.3);', 'tl.fromTo("#q3",{opacity:0},{opacity:1,duration:.35,ease:"none"},96.95);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.45,ease:"none"},97.4);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(len(C)-1))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>hyva-hisab overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:120px;width:840px;top:1412px;text-align:center}} .cap p{{font-weight:500;font-size:44px;line-height:1.35;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.65),0 0 30px rgba(0,0,0,.45)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:800px}} .tb{{position:relative;padding:2px 0 2px 26px;text-shadow:0 0 2px rgba(0,0,0,.45),0 2px 12px rgba(0,0,0,.6),0 0 34px rgba(0,0,0,.4)}} .sh{{position:absolute;left:-190px;top:-150px;width:820px;height:470px;background:radial-gradient(closest-side,rgba(8,10,14,.46),rgba(8,10,14,.26) 55%,rgba(8,10,14,0))}} .cap::before{{content:"";position:absolute;left:-20px;right:-20px;top:-50px;bottom:-50px;background:radial-gradient(closest-side,rgba(8,10,14,.40),rgba(8,10,14,.20) 58%,rgba(8,10,14,0))}} .cap.pp::before{{content:none}} .cap.pp p{{display:inline-block;padding:7px 26px 3px;border-radius:12px;background:rgba(14,16,22,.74)}} .cap p{{position:relative}} .bar{{position:absolute;left:0;top:6px;bottom:8px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}} .l{{font-weight:500;font-size:32px;line-height:1.35}} .v{{font-weight:600;font-size:64px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-weight:500;font-size:28px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 8px rgba(0,0,0,.6)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.end::before{{content:"";position:absolute;left:0;top:-250px;width:1080px;height:900px;background:linear-gradient(rgba(8,10,14,.66),rgba(8,10,14,.56) 55%,rgba(8,10,14,0))}} #eb{{position:relative}} .end{{position:absolute;left:0;top:250px;width:1080px;text-align:center;text-shadow:0 0 3px rgba(0,0,0,.4),0 2px 14px rgba(0,0,0,.55)}} .q{{font-weight:500;font-size:40px}} .a{{font-weight:600;font-size:68px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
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
