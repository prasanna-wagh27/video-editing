"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 67.7
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
N = [4,3,3,4,3,5,3,4,3,3,4,3,5,3,3,6,4,3,5,5,1,3,3,2,3,3,1,2,4,6,5,3,2,4,4,3,2]; assert sum(N) == len(W), (sum(N), len(W))
KEY = {'कमावते...','नेमके','किती','सचिनने','लाखांची','तास','लाख','हजार.','सचिन','शेठ','झाला!','खर्च','सुरू','पावसाळ्यात','तासांवर','तासांचा','कर्ज','फिटलं','तासाचं','भाडं','कमेंटमध्ये','भरावे'}
SKIP = {(8,1)}   # (line, word) not highlighted
lines = []; k = 0
for li, n in enumerate(N):
    ws = W[k:k+n]; nxt = W[k+n][1] if k+n < len(W) else 99; end = END.get(k+n-1, nxt); lines.append((max(0, ws[0][1]-.06), min(nxt-.06, end+.30), ws)); k += n
hl = lambda li, j, w: (bool(re.search(r'[₹०-९]', w)) or w in KEY) and (li, j) not in SKIP
# tags: start, end, label, value (text or count spec), colour, small line
Y, RD, G = 'y', 'r', 'g'; UP = ' style="top:1236px"'   # s13: keep the note bundle clear
def inr(n):
    s = str(abs(int(round(n)))); h, t = s[:-3], s[-3:]
    h = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', h); return ((h+',') if h else '')+t
dev = lambda s: str(s).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
T = [
 dict(a=.95, b=3.2, l='JCB चं भाडं', v='₹१,२०० <i>/ तास</i>', at=1.42, c=Y, k=.3),
 dict(a=3.6, b=6.08, l='मालकाच्या खिशात', v='₹ ?', at=4.87, c=Y, k=.35),
 dict(a=7.1, b=10.16, l='नवी JCB', v='₹३४,००,०००', at=7.56, c=Y, k=.3),
 dict(a=10.45, b=15.15, l='महिन्याचं काम', n=(0,200,10.6,11.75,'',' <i>तास</i>'), at=10.5, c=Y, s='कमाई', m=(0,240000,12.6,14.35)),
 dict(a=18.5, b=20.7, l='मशीन सुरू', v='खर्च सुरू', at=19.67, c=RD, k=.6),
 dict(a=20.95, b=23.58, l='डिझेल, ५ लिटर / तास', v='− ₹४९०', at=22.48, c=RD, k=.4, x=622, s='तासाला शिल्लक', m=(1200,710,22.5,23.1)),
 dict(a=23.85, b=25.95, l='मेंटेनन्स + टायर', v='− ₹१००', at=25.1, c=RD, s='तासाला शिल्लक', m=(710,610,25.12,25.5)),
 dict(a=31.5, b=34.5, l='ऑपरेटर: पगार + भत्ता', v='− ₹३०,०००', at=33.62, c=RD, s='शिल्लक', m=(122000,92000,33.65,34.2)),
 dict(a=34.75, b=37.12, l='विमा + इतर खर्च', v='− ₹१५,०००', at=35.99, c=RD, s='शिल्लक', m=(92000,77000,36.0,36.5)),
 dict(a=37.75, b=40.7, l='बँकेचा हप्ता', v='− ₹५८,०००', at=39.38, c=RD, s='शिल्लक', m=(77000,19000,39.42,40.1)),
 dict(a=45.45, b=48.58, l='पावसाळ्यातलं काम', n=(200,160,46.4,47.2,'',' <i>तास</i>'), at=45.7, c=RD, k=.5),
 dict(a=49.75, b=52.6, l='खिशातून भरायचे', v='− ₹५,४००', at=50.34, c=RD, s2='१६० तास × ₹६१० − ₹१,०३,००० खर्च'),
 dict(a=52.95, b=54.95, l='बँकेचा हप्ता', v='<u>₹५८,०००</u> &nbsp;₹०', at=53.31, c=G),
 dict(a=55.4, b=58.32, l='कर्ज फिटल्यावर, दरमहा', v='₹७७,०००', at=56.64, c=G, k=.3),
]
o = []; js = []
for li, (a, b, ws) in enumerate(lines):
    sp = ' '.join(f'<span id="w{li}_{j}" class="w{" k" if hl(li, j, w) else ""}">{html.escape(w)}</span>' for j, (w, t) in enumerate(ws))
    o.append(f'<div id="c{li}" class="cap clip"{UP if 40.9 < a < 44.9 else ""} data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="1"><p id="p{li}">{sp}</p></div>')
    js.append(f'tl.fromTo("#p{li}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{a:.3f});')
    for j, (w, t) in enumerate(ws):
        if t > a+.1: js.append(f'tl.fromTo("#w{li}_{j}",{{opacity:.42}},{{opacity:1,duration:.12,ease:"none"}},{t-.03:.3f});')
for n, t in enumerate(T):
    a, b = t['a'], t['b']; cnt = t.get('n'); val = f'<span id="n{n}">{dev(cnt[0])}</span>{cnt[5]}' if cnt else t['v']; sm = ''
    if 'm' in t: sm = f'<div id="s{n}" class="s">{t["s"]} <b id="m{n}">₹{dev(inr(t["m"][0]))}</b></div>'
    if 's2' in t: sm = f'<div id="s{n}" class="s">{t["s2"]}</div>'
    o.append(f'<div id="t{n}" class="tag clip {t["c"]}" style="left:{t.get("x", 84)}px" data-start="{a}" data-duration="{b-a:.3f}" data-track-index="2"><div id="sh{n}" class="sh"></div><div id="tb{n}" class="tb"><div id="bar{n}" class="bar"></div><div class="l" id="l{n}">{t["l"]}</div><div class="v" id="v{n}">{val}</div>{sm}</div></div>')
    js += [f'tl.fromTo("#sh{n}",{{opacity:0}},{{opacity:{t.get("k", 1)},duration:.3,ease:"none"}},{a});', f'tl.to("#sh{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});', f'tl.fromTo("#bar{n}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power3.out"}},{a});', f'tl.fromTo("#l{n}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a+.08:.3f});', f'tl.fromTo("#v{n}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:.32,ease:"power3.out"}},{t["at"]-.04:.3f});', f'tl.to("#tb{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});']
    if sm: js.append(f'tl.fromTo("#s{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{(t["m"][2]-.35 if "m" in t else t["at"]+.5):.3f});')
    if cnt: js.append(f'count("#n{n}",{cnt[0]},{cnt[1]},{cnt[2]},{cnt[3]},"");')
    if 'm' in t: js.append(f'count("#m{n}",{t["m"][0]},{t["m"][1]},{t["m"][2]},{t["m"][3]},"₹");')
# persistent small name, disclaimer, question card, sign-off
o.append(f'<div id="name" class="name clip" data-start="0.4" data-duration="60.6" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="disc" class="disc clip" data-start="61.15" data-duration="6.4" data-track-index="3"><span id="dc">* अंदाजे आकडे. भाग, मशीन आणि कामानुसार बदलतात.</span></div>')
o.append('<div id="end" class="end clip" data-start="62.6" data-duration="5.1" data-track-index="4"><div id="eb"><div class="q" id="q1">तुमच्या भागात JCB चं भाडं?</div><div class="a" id="q2">₹ <span id="bl">_ _ _ _</span> <i>/ तास</i></div><div class="h" id="q3">कमेंटमध्ये सांगा</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.5,ease:"none"},.4);', 'tl.to("#nm",{opacity:0,duration:.25,ease:"none"},60.7);', 'tl.fromTo("#dc",{opacity:0},{opacity:.85,duration:.3,ease:"none"},61.2);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},62.66);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},64.1);', 'tl.fromTo("#q3",{opacity:0,y:10},{opacity:1,y:0,duration:.35,ease:"power3.out"},65.3);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},65.9);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.45,ease:"none"},66.1);']
pv = ''
if len(sys.argv) > 1:
    C = [0,3.28,6.15,10.24,15.25,18.16,20.78,23.66,26.03,31.1,34.58,37.2,40.78,45.14,48.66,52.67,55.02,58.4,61.04,DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(19))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>jcb-hisab overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:120px;width:840px;top:1412px;text-align:center}} .cap p{{font-weight:500;font-size:44px;line-height:1.35;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.65),0 0 30px rgba(0,0,0,.45)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:800px}} .tb{{position:relative;padding:2px 0 2px 26px;text-shadow:0 0 2px rgba(0,0,0,.45),0 2px 12px rgba(0,0,0,.6),0 0 34px rgba(0,0,0,.4)}} .sh{{position:absolute;left:-190px;top:-150px;width:820px;height:470px;background:radial-gradient(closest-side,rgba(8,10,14,.46),rgba(8,10,14,.26) 55%,rgba(8,10,14,0))}} .cap::before{{content:"";position:absolute;left:-20px;right:-20px;top:-50px;bottom:-50px;background:radial-gradient(closest-side,rgba(8,10,14,.40),rgba(8,10,14,.20) 58%,rgba(8,10,14,0))}} .cap p{{position:relative}} .bar{{position:absolute;left:0;top:6px;bottom:8px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}} .l{{font-weight:500;font-size:32px;line-height:1.35}} .v{{font-weight:600;font-size:64px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-weight:500;font-size:28px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 8px rgba(0,0,0,.6)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.end{{position:absolute;left:0;top:250px;width:1080px;text-align:center;text-shadow:0 0 3px rgba(0,0,0,.4),0 2px 14px rgba(0,0,0,.55)}} .q{{font-weight:500;font-size:40px}} .a{{font-weight:600;font-size:68px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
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
