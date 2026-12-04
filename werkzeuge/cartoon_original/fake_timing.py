"""Rough captions.json from the script alone (no audio) — only for previewing visuals before the voices exist."""
import json, re, sys, os
ROOT = os.path.dirname(os.path.abspath(__file__))
for EP in sys.argv[1:]:
    H = os.path.join(ROOT, 'ep', EP); lines = dict(json.load(open(H + '/lines.json'))); cfg = json.load(open(H + '/ep.json'))
    d = {v: len(t) / 15 for v, t in lines.items()}
    def f(c):
        sw = lines[c[0]].split(); i = next((i for i, w in enumerate(sw) if re.search(c[1], w.strip('.,!?:'), re.I)), len(sw) // 2)
        return S[c[0]] + d[c[0]] * sum(len(w) + 1 for w in sw[:i + (len(c) > 2 and c[2] == 'end')]) / len(lines[c[0]]) + (c[3] if len(c) > 3 else 0)
    S, T, cue = {}, {}, {}
    S['v1'] = .25; T['r1'] = S['v1'] + d['v1'] + .35; S['v2'] = T['r1'] + .25; T['r2'] = S['v2'] + d['v2'] + .4; S['v3'] = T['r2'] + .15; T['r3'] = S['v3'] + d['v3'] + .4
    S['v4'] = T['r3'] + .15; T['fight'] = S['v4'] + d['v4'] + .4; S['v5'] = T['fight'] + .15
    for i, h in enumerate(cfg['fight']): cue[f'h{i}'] = f(h['cue'])
    T['win'] = max(S['v5'] + d['v5'] + .4, cue['h2'] + (.9 if cfg['fight'][2]['type'] == 'roll' else 0) + 1.7); S['v6'] = T['win'] + .15
    for i, r in enumerate(cfg['rounds']):
        for j, c in enumerate(r['cue']): cue[f'r{i}_{j}'] = f(c)
    cue['fact'] = f(cfg['fact']['cue']); cue['cta'] = f(cfg['cta']['cue'])
    json.dump({'dur': S['v6'] + d['v6'] + 1.3, 'start': S, 'T': T, 'cue': cue, 'caps': []}, open(H + '/captions.json', 'w'))
    print(EP, T, cue)
