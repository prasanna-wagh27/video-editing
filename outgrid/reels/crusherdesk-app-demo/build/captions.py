"""align.log word times -> caps.json (one script line per caption)."""
import re, json, sys; from edit import v
rows = [[(m[0], float(m[1])) for m in re.findall(r'(\S+)@([\d.]+)', l)] for l in open(sys.argv[1], encoding='utf-8') if '@' in l]
fix = {'८०१०९': ('80109', 231.04), '५०३८०': ('50380', 232.94), 'या': None}
out = []
for r in rows:
    ws = []
    for w, t in r:
        if w == 'रोख' and 105 < t < 106: continue
        if fix.get(w): w, t = fix[w]
        ws.append({'w': w, 't': round(v(t), 3)})
    out.append({'a': round(ws[0]['t'] - .06, 3), 'words': ws})
for i, c in enumerate(out): c['b'] = min(out[i + 1]['a'] if i + 1 < len(out) else 1e9, c['words'][-1]['t'] + 1.3)
out[-1]['b'] = 1e9
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False); json.dump([c['words'] for c in out], open(sys.argv[2] + '.w', 'w'), ensure_ascii=False)
