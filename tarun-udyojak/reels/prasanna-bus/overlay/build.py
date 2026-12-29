"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 97.4
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
def split(n): return {1:[1],2:[2],3:[3],4:[4],5:[3,2],6:[3,3],7:[4,3],8:[3,3,2],9:[3,3,3],10:[4,3,3],11:[4,4,3],12:[4,4,4]}.get(n) or [4]+split(n-4)
N = [k for c in json.load(open(H+'/../captions.json')) for k in split(len(c['w']))]; assert sum(N) == len(W), (sum(N), len(W))
KEY = {'ऐंशी','छत्तीस','हजारांची','पाच','खिशातून','कर्ज','गल्ला,','नफा','साडेतीन','लाख.','टोल','कमिशन','हप्ता!','सव्वाआठ','गंमत','उलट','संपलं,','दीड','दोन','रिस्क','रिकाम्या','सीट्सची','अंदाजे','फायद्याचं'}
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
 dict(a=.25, b=2.15, l='एसी स्लीपर बस', v='₹८० लाख', at=.40, c=Y, k=.7),
 dict(a=2.35, b=4.5, l='एका रात्रीची कमाई', n=(0, 36000, 2.75, 3.75, '', ''), v='', at=2.75, c=Y, k=.7),
 dict(a=4.7, b=6.42, l='रिकाम्या सीट फक्त', v='५', at=5.05, c=RD, k=.7),
 dict(a=11.6, b=15.8, l='निलेशची नवीन बस', v='₹८० लाख', at=12.17, c=Y, s2='३६ बर्थ, एसी स्लीपर', k=.5),
 dict(a=24.15, b=26.18, l='रोज सरासरी प्रवासी', n=(0, 30, 24.2, 25.6, '', ' <i>/ ३६</i>'), v='', at=24.2, c=Y, k=.5),
 dict(a=33.95, b=37.22, l='महिन्याचं डिझेल', n=(0, 350000, 34.6, 36.6, '', ''), v='', at=34.6, c=RD, s2='मायलेज ३.५ किमी/लिटर', k=.8),
 dict(a=37.45, b=41.1, l='टोल + बुकिंग कमिशन', v='₹१,२०,०००', at=39.78, c=RD, k=.6),
 dict(a=41.4, b=44.32, l='२ ड्रायव्हर + क्लिनर', v='₹६५,०००', at=43.29, c=RD, k=1.0),
 dict(a=44.6, b=47.45, l='टायर्स + एसी + मेंटेनन्स', v='₹५५,०००', at=46.40, c=RD, k=1.0),
 dict(a=47.75, b=50.05, l='आरटीओ टॅक्स + इन्शुरन्स', v='₹४०,०००', at=49.19, c=RD, k=.5),
 dict(a=50.4, b=53.1, l='सगळ्यात मोठा खर्च', v='बँकेचा हप्ता', at=51.70, c=RD, k=1.0),
 dict(a=55.85, b=60.33, l='खर्च वजा जाता', n=(840000, 70000, 56.0, 60.0, '', ''), v='', at=56.0, c=Y, k=.5),
 dict(a=65.3, b=67.86, l='रोजचे प्रवासी', n=(30, 25, 66.2, 67.5, '', ''), v='', at=65.5, c=RD, k=.5),
 dict(a=71.0, b=74.26, l='दर महिन्याला खिशातून', n=(0, 56000, 71.85, 72.7, '', ''), v='', at=71.85, c=RD, k=.6),
 dict(a=74.6, b=77.8, l='५ वर्षांनी', v='कर्ज संपलं', at=75.28, c=G, k=.5),
 dict(a=85.75, b=88.18, l='खरी रिस्क', v='रिकाम्या सीट्स', at=86.32, c=RD, k=.7),
]
o = []; js = []
for li, (a, b, ws) in enumerate(lines):
    sp = ' '.join(f'<span id="w{li}_{j}" class="w{" k" if hl(li, j, w) else ""}">{html.escape(w)}</span>' for j, (w, t) in enumerate(ws))
    o.append(f'<div id="c{li}" class="cap clip" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="1"><p id="p{li}">{sp}</p></div>')
    js.append(f'tl.fromTo("#p{li}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{a:.3f});')
    for j, (w, t) in enumerate(ws):
        if t > a+.1: js.append(f'tl.fromTo("#w{li}_{j}",{{opacity:.42}},{{opacity:1,duration:.12,ease:"none"}},{t-.03:.3f});')
for n, t in enumerate(T):
    a, b = t['a'], t['b']; cnt = t.get('n'); val = f'<span class="gh">{("₹" if max(cnt[:2]) > 999 else "")+dev(inr(max(cnt[:2])))}{cnt[5]}</span><span class="rv"><span id="n{n}">{("₹" if max(cnt[:2]) > 999 else "")+dev(inr(cnt[0]))}</span>{cnt[5]}</span>' if cnt else t['v']; sm = ''
    if 'm' in t: sm = f'<div id="s{n}" class="s">{t["s"]} <b id="m{n}">₹{dev(inr(t["m"][0]))}</b></div>'
    if 's2' in t: sm = f'<div id="s{n}" class="s">{t["s2"]}</div>'
    o.append(f'<div id="t{n}" class="tag clip {t["c"]}" style="left:{t.get("x", 84)}px;top:{t.get("y", 236)}px" data-start="{a}" data-duration="{b-a:.3f}" data-track-index="2"><div id="sh{n}" class="sh"></div><div id="tb{n}" class="tb"><div id="bar{n}" class="bar"></div><div class="l" id="l{n}">{t["l"]}</div><div class="v" id="v{n}">{val}</div>{sm}</div></div>')
    js += [f'tl.fromTo("#sh{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{a});', f'tl.to("#sh{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});', f'tl.fromTo("#bar{n}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power3.out"}},{a});', f'tl.fromTo("#l{n}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a+.08:.3f});', f'tl.fromTo("#v{n}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:.32,ease:"power3.out"}},{t["at"]-.04:.3f});', f'tl.to("#tb{n}",{{opacity:0,duration:.16,ease:"none"}},{b-.17:.3f});']
    if sm: js.append(f'tl.fromTo("#s{n}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{(t["m"][2]-.35 if "m" in t else t["at"]+.5):.3f});')
    if cnt: js.append(f'count("#n{n}",{cnt[0]},{cnt[1]},{cnt[2]},{cnt[3]},"{"₹" if max(cnt[:2]) > 999 else ""}");')
    if 'm' in t: js.append(f'count("#m{n}",{t["m"][0]},{t["m"][1]},{t["m"][2]},{t["m"][3]},"₹");')
# persistent small name, end card
o.append('<div id="name" class="name clip" data-start="0.4" data-duration="93.4" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="94.1" data-duration="3.3" data-track-index="4"><div id="eb"><div class="q" id="q1">८० लाखांची बस</div><div class="a" id="q2">फायदा की रिस्क?</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#eb",{opacity:0},{opacity:1,duration:.3,ease:"none"},94.12);', 'tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.5,ease:"none"},.4);', 'tl.to("#nm",{opacity:0,duration:.25,ease:"none"},93.6);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},94.25);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},94.55);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},95.0);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.45,ease:"none"},95.15);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(33))
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>prasanna-bus overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:120px;width:840px;top:1412px;text-align:center}} .cap p{{font-weight:500;font-size:44px;line-height:1.35;text-shadow:0 1px 4px rgba(0,0,0,.35)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:max-content;max-width:860px}} .tb{{position:relative;padding:2px 0 2px 26px;text-shadow:0 1px 4px rgba(0,0,0,.35)}} .sh{{position:absolute;inset:-14px -30px -14px -22px;border-radius:20px;background:rgba(11,20,40,.60)}} .gh{{visibility:hidden;grid-area:1/1}} .rv{{grid-area:1/1}} .cap p{{position:relative;display:inline-block;padding:6px 26px 4px;border-radius:18px;background:rgba(11,20,40,.56)}} .bar{{position:absolute;left:0;top:6px;bottom:8px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}} .l{{font-weight:500;font-size:32px;line-height:1.35}} .v{{display:grid;justify-items:start;font-weight:600;font-size:64px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-weight:500;font-size:28px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 6px rgba(0,0,0,.75),0 0 2px rgba(0,0,0,.5)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.end{{position:absolute;left:0;top:236px;width:1080px;text-align:center}} #eb{{display:inline-block;padding:26px 60px 24px;border-radius:26px;background:rgba(11,20,40,.62)}} .q{{font-weight:500;font-size:40px}} .a{{font-weight:600;font-size:68px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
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
