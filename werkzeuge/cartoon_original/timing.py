"""Lay an episode out on its narration: transcribe ep/<ep>/voice/<id>_cb.wav with word timestamps, place each line,
derive section starts + every cue named in ep.json, and the word-by-word captions → ep/<ep>/captions.json.
HF_HUB_DISABLE_XET=1 "$LIB/.venv/bin/python" timing.py <ep> [<ep> …]"""
import json, os, re, sys
import soundfile as sf
from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.abspath(__file__))
m = WhisperModel('small', device='cpu', compute_type='int8')

for EP in sys.argv[1:]:
    HERE = os.path.join(ROOT, 'ep', EP)
    lines = dict(json.load(open(os.path.join(HERE, 'lines.json')))); cfg = json.load(open(os.path.join(HERE, 'ep.json')))
    words = {}
    for vid in lines:
        f = os.path.join(HERE, 'voice', vid + '_cb.wav')
        segs, _ = m.transcribe(f, language='de', word_timestamps=True)
        words[vid] = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
        print(EP, vid, ' '.join(w[0] for w in words[vid]))

    def find(vid, pat, which='start'):
        for w, a, b in words[vid]:
            if re.search(pat, w.strip('.,!?:'), re.I): return a if which == 'start' else b
        sw = lines[vid].split()              # whisper misheard the word: estimate from its place in the script
        i = next((i for i, w in enumerate(sw) if re.search(pat, w.strip('.,!?:'), re.I)), len(sw) // 2)
        a0, b0 = words[vid][0][1], words[vid][-1][2]; L = sum(len(w) + 1 for w in sw); pre = sum(len(w) + 1 for w in sw[:i + (which != 'start')])
        print(f'  (cue {pat!r} in {vid} estimated)'); return a0 + (b0 - a0) * pre / L
    end = lambda vid: words[vid][-1][2]
    S = {}; T = {}; cue = {}
    def at(c): vid, pat = c[0], c[1]; which = c[2] if len(c) > 2 else 'start'; off = c[3] if len(c) > 3 else 0; return S[vid] + find(vid, pat, which) + off

    S['v1'] = .25;            T['r1'] = S['v1'] + end('v1') + .35
    S['v2'] = T['r1'] + .25;  T['r2'] = S['v2'] + end('v2') + .4
    S['v3'] = T['r2'] + .15;  T['r3'] = S['v3'] + end('v3') + .4
    S['v4'] = T['r3'] + .15;  T['fight'] = S['v4'] + end('v4') + .4
    S['v5'] = T['fight'] + .15
    for i, h in enumerate(cfg['fight']): cue[f'h{i}'] = at(h['cue'])
    fling = cue['h2'] + (.9 if cfg['fight'][2]['type'] == 'roll' else 0)
    T['win'] = max(S['v5'] + end('v5') + .4, fling + 1.7)
    S['v6'] = T['win'] + .15
    for i, r in enumerate(cfg['rounds']):
        for j, c in enumerate(r['cue']): cue[f'r{i}_{j}'] = at(c)
    cue['fact'] = at(cfg['fact']['cue']); cue['cta'] = at(cfg['cta']['cue'])
    DUR = round(S['v6'] + end('v6') + 1.3, 2)

    caps = []
    for vid, text in lines.items():
        sw, ww = text.split(), words[vid]
        if len(sw) == len(ww): times = [(a, b) for _, a, b in ww]
        else:
            a0, b0 = ww[0][1], ww[-1][2]; L = sum(len(w) + 1 for w in sw); acc = 0; times = []
            for w in sw: a = a0 + (b0 - a0) * acc / L; acc += len(w) + 1; times.append((a, a0 + (b0 - a0) * acc / L))
        chunk = []
        def flush():
            caps.append({'t0': round(S[vid] + chunk[0][1], 2), 't1': round(S[vid] + chunk[-1][2], 2), 'w': [[x, round(S[vid] + y, 2)] for x, y, _ in chunk]})
        for w, (a, b) in zip(sw, times):
            chunk.append((w, a, b))
            if len(chunk) == 3 or w[-1] in '.,!?:' or len(''.join(x for x, _, _ in chunk)) > 16: flush(); chunk = []
        if chunk: flush()
    r2 = lambda d: {k: round(v, 2) for k, v in d.items()}
    out = {'dur': DUR, 'start': r2(S), 'T': r2(T), 'cue': r2(cue), 'caps': caps}
    json.dump(out, open(os.path.join(HERE, 'captions.json'), 'w'), ensure_ascii=False)
    print(EP, json.dumps({k: out[k] for k in ('dur', 'T', 'cue')}))
