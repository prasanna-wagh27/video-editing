"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 57.6
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
N = [2,2, 3,2,3, 4,4, 4,3, 5,3, 3,3, 4,4, 4,4,5, 3,3, 2,5, 4, 3,4, 3,5, 3,2,5, 2,3, 3,4,2,3, 4,3,4,2]; assert sum(N) == len(W), (sum(N), len(W))
KEY = {'ओळखीचेच','आहेत,','देतील','पैसे...','दीड','लाखाला','लाखांचं','ॲडव्हान्स','लिहून','तोंडी','मागण्या','दुप्पट','बिल','अर्धेच','उलटं','लिखित','मेहनत','अडकले','संबंध','यादी','व्हॉट्सॲपवर','पक्का','व्यवहारच','नाती'}
SKIP = set()
lines = []; k = 0
for li, n in enumerate(N):
    ws = W[k:k+n]; nxt = W[k+n][1] if k+n < len(W) else 99; end = END.get(k+n-1, nxt); lines.append((max(0, ws[0][1]-.06), min(nxt-.06, end+.30), ws)); k += n
hl = lambda li, j, w: (bool(re.search(r'[₹०-९]', w)) or w in KEY) and (li, j) not in SKIP
# tags: start, end, label, value (text or count spec), colour, small line
Y, RD, G = 'y', 'r', 'g'
def inr(n):
    s = str(abs(int(round(n)))); h, t = s[:-3], s[-3:]
    h = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', h); return ((h+',') if h else '')+t
dev = lambda s: str(s).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
T = [
 dict(a=.25, b=2.30, l='एका वाक्याची किंमत', v='₹ ?', at=1.23, c=Y, k=.5),
 dict(a=2.60, b=5.84, l='एका वाक्याची किंमत', v='− ₹१,५०,०००', at=4.54, c=RD, k=.6),
 dict(a=6.40, b=9.38, l='ओळखीचं काम', v='₹३,००,०००', at=7.99, c=Y, k=.5),
 dict(a=9.90, b=12.02, l='घेतलेला ॲडव्हान्स', v='₹०', at=11.23, c=RD, k=.7),
 dict(a=12.45, b=14.80, l='लिहून काय घेतलं?', v='काहीच नाही', at=14.09, c=RD, k=.7),
 dict(a=17.60, b=20.90, l='झालेलं काम', v='५०%', at=17.95, c=Y, k=.5),
 dict(a=21.15, b=23.14, l='नवीन मागण्या', v='+ कंपाउंड वॉल', at=21.50, s2='<em>+ पाण्याची टाकी</em>', at2=22.62, c=Y, k=.5),
 dict(a=23.40, b=25.56, l='काम जवळपास', v='× २', at=24.73, c=RD, k=.5),
 dict(a=28.05, b=30.58, l='बिल ₹३,००,०००, पण मिळाले', v='₹१,५०,०००', at=29.20, c=RD, k=.75),
 dict(a=45.30, b=50.30, l='काम सुरू करण्याआधी', v='<img class="wa" src="whatsapp.svg">लिहून ठेवा', at=48.80, c=G, k=.5, top=150),
]
# captions that land on white paper / phone screens: solid pill instead of the soft shadow -> top px
pill = lambda a: 1408 if 45.0 < a < 50.3 else 1520 if 50.3 <= a < 53.55 else 1408 if 34.7 < a < 36.4 else 0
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
    js += [f'tl.fromTo("#sh{n}",{{opacity:0}},{{opacity:{t.get("k", 1)},duration:.3,ease:"none"}},{a});', f'tl.to("#sh{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});', f'tl.fromTo("#bar{n}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power3.out"}},{a});', f'tl.fromTo("#l{n}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a+.08:.3f});', f'tl.fromTo("#v{n}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:.32,ease:"power3.out"}},{t["at"]-.04:.3f});', f'tl.to("#tb{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});']
    if sm: js.append(f'tl.fromTo("#s{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{(t["m"][2]-.35 if "m" in t else t.get("at2", t["at"]+.5)):.3f});')
    if cnt: js.append(f'count("#n{n}",{cnt[0]},{cnt[1]},{cnt[2]},{cnt[3]},"{cnt[4]}");')
    if 'm' in t: js.append(f'count("#m{n}",{t["m"][0]},{t["m"][1]},{t["m"][2]},{t["m"][3]},"₹");')
# persistent small name, end card
o.append('<div id="name" class="name clip" data-start="0.4" data-duration="53.4" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="53.7" data-duration="3.9" data-track-index="4"><div id="esh"></div><div id="eb"><div class="q" id="q1">व्यवहार पक्का,</div><div class="a" id="q2">तर पैसे आणि नाती दोन्ही टिकतात</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.5,ease:"none"},.4);', 'tl.to("#nm",{opacity:0,duration:.2,ease:"none"},45.0);', 'tl.to("#nm",{opacity:.82,duration:.2,ease:"none"},50.45);', 'tl.to("#nm",{opacity:0,duration:.2,ease:"none"},53.35);', 'tl.fromTo("#esh",{opacity:0},{opacity:1,duration:.4,ease:"none"},53.72);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.35,ease:"power3.out"},53.75);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},54.45);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},55.3);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.4,ease:"none"},55.5);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(22))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>olakhiche-kaam overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:90px;width:900px;top:1408px;text-align:center}} .cap p{{font-weight:500;font-size:51px;line-height:1.35;white-space:nowrap;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.65),0 0 30px rgba(0,0,0,.45)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:800px}} .tb{{position:relative;padding:2px 0 2px 26px;text-shadow:0 0 2px rgba(0,0,0,.45),0 2px 12px rgba(0,0,0,.6),0 0 34px rgba(0,0,0,.4)}} .sh{{position:absolute;left:-190px;top:-150px;width:820px;height:470px;background:radial-gradient(closest-side,rgba(8,10,14,.46),rgba(8,10,14,.26) 55%,rgba(8,10,14,0))}} .cap::before{{content:"";position:absolute;left:-20px;right:-20px;top:-50px;bottom:-50px;background:radial-gradient(closest-side,rgba(8,10,14,.40),rgba(8,10,14,.20) 58%,rgba(8,10,14,0))}} .cap p{{position:relative}} .cap.pill::before{{display:none}} .cap.pill p{{display:inline-block;padding:13px 36px 3px;border-radius:40px;background:rgba(14,16,20,.82);text-shadow:none}} .bar{{position:absolute;left:0;top:6px;bottom:8px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}} .l{{font-weight:500;font-size:32px;line-height:1.35}} .v{{font-weight:600;font-size:64px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-weight:500;font-size:28px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 8px rgba(0,0,0,.6)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.wa{{height:62px;width:62px;vertical-align:-10px;margin-right:16px}} em{{font-style:normal;font-weight:600;font-size:64px;line-height:1.28;color:var(--c)}} #esh{{position:absolute;left:-60px;top:-160px;width:1200px;height:640px;background:radial-gradient(closest-side,rgba(8,10,14,.5),rgba(8,10,14,.28) 55%,rgba(8,10,14,0))}} #eb{{position:relative}} .end{{position:absolute;left:0;top:250px;width:1080px;text-align:center;text-shadow:0 0 3px rgba(0,0,0,.4),0 2px 14px rgba(0,0,0,.55)}} .q{{font-weight:500;font-size:40px}} .a{{font-weight:600;font-size:60px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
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
