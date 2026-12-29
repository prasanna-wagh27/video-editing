"""captions.json + the shot tags below -> overlay/index.html (HyperFrames composition, transparent).
usage: python3 overlay/build.py [preview_dir]   (preview_dir: folder with s01.jpg... shown behind the text for snapshots only)"""
import json, re, sys, os, html
H = os.path.dirname(os.path.abspath(__file__)); DUR = 97.5
W = [w for c in json.load(open(H+'/../captions.json')) for w in c['w']]; END = {}
i = 0
for c in json.load(open(H+'/../captions.json')): i += len(c['w']); END[i-1] = c['b']
def split(n): return {1:[1],2:[2],3:[3],4:[4],5:[3,2],6:[3,3],7:[4,3],8:[3,3,2],9:[3,3,3],10:[4,3,3],11:[4,4,3],12:[4,4,4]}.get(n) or [4]+split(n-4)
N = [k for c in json.load(open(H+'/../captions.json')) for k in split(len(c['w']))]; assert sum(N) == len(W), (sum(N), len(W))
KEY = {'सुटं','पुरावा','‘ताजं’.','थेंब.','छोटा','चिलर','सातच्या','मार्जिन','मटका','दही,','पनीर','तुपावर.','ट्विस्ट:','वेळ','गावाचं','नाव','टेस्ट','स्ट्रीप','फ्री.','फ्रीमध्ये.','मंथली','पास','रविवारी','अडीच','लाखांचा','परत','बायोमधल्या','लिंकवर'}
SKIP = set()   # (line, word) pairs that stay white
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
 dict(a=.25, b=2.2, l='डेअरीचा ब्रँड', v='असा बनवेन', at=1.08, c=Y),
 dict(a=2.65, b=6.1, l='प्लास्टिकच्या पिशवीत', v='सुटं दूध नाही', at=4.0, c=RD),
 dict(a=7.85, b=11.1, l='शेतातून आल्याचा पुरावा', v='३ सोसायट्यांना', at=9.72, c=G),
 dict(a=11.4, b=13.05, l='पहिली गोष्ट', v='नाव', at=11.95, c=Y),
 dict(a=14.93, b=17.2, l='अनुस्वार म्हणजे', v='दुधाचा थेंब', at=15.91, c=Y),
 dict(a=20.05, b=22.7, l='दुसरी गोष्ट', v='जागा', at=20.3, c=Y),
 dict(a=23.0, b=25.65, l='दुकान नाही, फक्त', v='छोटा चिलर', at=23.44, c=G, s2='आणि स्वच्छ क्रेट्स'),
 dict(a=27.0, b=29.38, l='थेट दारावर', v='सकाळी ७ च्या आत', at=27.55, c=Y),
 dict(a=30.6, b=33.7, l='फक्त दूध विकलं तर', v='मार्जिन कमी', at=32.6, c=RD),
 dict(a=34.3, b=36.28, l='म्हणून भर यावर', v='मटका दही', at=34.94, c=G),
 dict(a=36.42, b=37.24, l='म्हणून भर यावर', v='मऊ पनीर', at=36.50, c=G),
 dict(a=37.36, b=38.2, l='म्हणून भर यावर', v='तूप', at=37.46, c=G),
 dict(a=41.25, b=44.45, l='झाकणावर प्रिंट', v='वेळ + गावाचं नाव', at=42.31, c=Y),
 dict(a=44.8, b=47.8, l='पहिल्या ऑर्डरला', v='टेस्ट स्ट्रीप फ्री', at=46.64, c=G),
 dict(a=53.35, b=55.42, l='रिपीटसाठी', v='मंथली पास', at=54.58, c=Y, s2='प्रीपेड'),
 dict(a=55.85, b=58.7, l='दर रविवारी', v='पनीर / श्रीखंड', at=56.63, c=Y),
 dict(a=59.15, b=61.6, l='फिक्स कुटुंबं', n=(0, 100, 60.1, 61.0, '', ''), v='', at=59.9, c=Y),
 dict(a=64.8, b=68.5, l='एका घरचं सरासरी बिल', n=(0, 2500, 66.2, 67.3, '', ''), v='', at=66.0, c=Y, s2='दर महिना'),
 dict(a=68.8, b=71.6, l='महिन्याचा साधारण सेल', n=(0, 250000, 69.9, 71.1, '', ''), v='', at=69.62, c=G, s2='१०० घरं × ₹२,५००'),
 dict(a=71.85, b=72.74, l='यातूनच निघणारा खर्च', v='दूध खरेदी', at=72.0, c=RD),
 dict(a=72.86, b=74.2, l='यातूनच निघणारा खर्च', v='भाडं + लाईट बिल', at=72.95, c=RD),
 dict(a=74.32, b=75.05, l='यातूनच निघणारा खर्च', v='पॅकिंग', at=74.40, c=RD),
 dict(a=75.17, b=77.5, l='यातूनच निघणारा खर्च', v='डिलिव्हरी स्टाफ', at=75.25, c=RD),
 dict(a=77.95, b=80.08, l='खरा खेळ', v='मोठी गर्दी नाही', at=78.72, c=RD),
 dict(a=80.4, b=82.93, l='रोज परत येणारी', v='१०० कुटुंबं', at=81.54, c=G),
 dict(a=89.75, b=92.6, l='पूर्ण ब्रँड प्लॅन', v='लिंक बायोमध्ये', at=90.95, c=Y),
]
for t in T: t['a'] = round(max(t['a'], t['at']-.45), 3)   # never show an empty card for long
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
o.append('<div id="name" class="name clip" data-start="0.4" data-duration="93.0" data-track-index="3"><span id="nm">Tarun Udyojak</span></div>')
o.append('<div id="end" class="end clip" data-start="93.6" data-duration="3.9" data-track-index="4"><div id="eb"><div class="q" id="q1">रोज परत येणारी</div><div class="a" id="q2">१०० कुटुंबं</div><div class="ln" id="q4"></div><div class="nm" id="q5">Tarun Udyojak</div></div></div>')
js += ['tl.fromTo("#eb",{opacity:0},{opacity:1,duration:.3,ease:"none"},93.62);', 'tl.fromTo("#nm",{opacity:0},{opacity:.82,duration:.5,ease:"none"},.4);', 'tl.to("#nm",{opacity:0,duration:.25,ease:"none"},93.1);',
 'tl.fromTo("#q1",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},93.8);', 'tl.fromTo("#q2",{opacity:0,y:14},{opacity:1,y:0,duration:.4,ease:"power3.out"},94.15);', 'tl.fromTo("#q4",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut"},94.6);', 'tl.fromTo("#q5",{opacity:0},{opacity:1,duration:.45,ease:"none"},94.75);']
pv = ''
if len(sys.argv) > 1:
    C = [v[0] for v in json.load(open(H+'/../blender/shots.json'))['cuts'].values()]+[DUR]
    pv = ''.join(f'<img id="pv{i}" class="pv clip" src="{sys.argv[1]}/s{i+1:02d}.jpg" data-start="{C[i]}" data-duration="{C[i+1]-C[i]:.3f}" data-track-index="0">' for i in range(40))
DV = 'U+0900-0965,U+0970-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+25CC,U+A830-A839,U+A8E0-A8FF'   # Hind without ०-९ (it draws them as 1 2 3) and without ₹
ff = ''.join(f'@font-face{{font-family:Anek;font-weight:{w};src:url(fonts/anek-devanagari-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for s, u in (('devanagari', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
ff += ''.join(f'@font-face{{font-family:Hind;font-weight:{w};src:url(fonts/hind-{x}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for w in (500, 600) for x, u in (('devanagari', DV), ('latin', 'U+0000-00FF,U+2013-2014,U+2018-201D,U+2022,U+2026,U+2212')))
open(H+'/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="mr"><head><meta charset="utf-8"><title>taja-dairy overlay</title><script src="gsap.min.js"></script><style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anek,sans-serif;color:#fff;--y:#ffd25a;--r:#ff8f7a;--g:#8ff0a4}}
.pv{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:120px;width:840px;top:1412px;text-align:center}} .cap p{{font-family:Hind,Anek,sans-serif;font-weight:500;font-size:42px;line-height:1.4;text-shadow:0 1px 4px rgba(0,0,0,.35)}} .cap .w{{display:inline-block}} .cap .k{{color:var(--y);font-weight:600}}
.tag{{position:absolute;left:84px;top:236px;width:max-content;max-width:860px}} .tb{{position:relative;padding:2px 0 2px 26px;text-shadow:0 1px 4px rgba(0,0,0,.35)}} .sh{{position:absolute;inset:-14px -30px -14px -22px;border-radius:20px;background:rgba(11,20,40,.60)}} .gh{{visibility:hidden;grid-area:1/1}} .rv{{grid-area:1/1}} .cap p{{position:relative;display:inline-block;padding:6px 26px 4px;border-radius:18px;background:rgba(11,20,40,.56)}} .bar{{position:absolute;left:0;top:6px;bottom:8px;width:5px;border-radius:3px;background:var(--c);transform-origin:50% 0;box-shadow:0 0 12px rgba(0,0,0,.35)}}
.y{{--c:var(--y)}} .r{{--c:var(--r)}} .g{{--c:var(--g)}}   .l{{font-family:Hind,Anek,sans-serif;font-weight:500;font-size:31px;line-height:1.35}} .v{{display:grid;justify-items:start;font-weight:600;font-size:64px;line-height:1.28;color:var(--c);font-variant-numeric:tabular-nums}} i{{font-style:normal;font-weight:500;font-size:.55em;color:#fff}} u{{color:#fff;opacity:.75;font-size:.7em;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:var(--r)}} .s{{font-family:Hind,Anek,sans-serif;font-weight:500;font-size:28px;line-height:1.4;color:#f3efe6}} .s b{{font-weight:600;color:#fff}}
.name{{position:absolute;left:84px;top:160px}} .name span{{padding:5px 14px 3px;margin-left:-22px;border-radius:12px;background:rgba(11,20,40,.38);font-family:Hind,sans-serif;font-weight:500;font-size:26px;letter-spacing:.3px;text-shadow:0 1px 6px rgba(0,0,0,.75),0 0 2px rgba(0,0,0,.5)}}
.disc{{position:absolute;left:0;width:1080px;top:1512px;text-align:center;font-weight:500;font-size:25px;text-shadow:0 1px 8px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}}
.end{{position:absolute;left:0;top:236px;width:1080px;text-align:center}} #eb{{display:inline-block;padding:26px 60px 24px;border-radius:26px;background:rgba(11,20,40,.62)}} .q{{font-family:Hind,Anek,sans-serif;font-weight:500;font-size:38px}} .a{{font-weight:600;font-size:68px;line-height:1.35;color:var(--y)}} .h{{font-weight:500;font-size:32px;margin-top:6px}} .ln{{width:220px;height:3px;background:var(--y);margin:26px auto 16px;border-radius:2px}} .nm{{font-weight:600;font-size:42px;letter-spacing:.4px}}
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
