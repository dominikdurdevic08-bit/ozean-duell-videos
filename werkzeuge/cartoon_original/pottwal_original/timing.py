"""Lay the film out on the narration: transcribe voice/<id>_cb.wav with word timestamps, place each line, derive
section starts, fight cues and captions → captions.json.  Run with the lemo venv (faster-whisper):
HF_HUB_DISABLE_XET=1 "$LIB/.venv/bin/python" timing.py"""
import json, os, re
import soundfile as sf
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
lines = dict(json.load(open(os.path.join(HERE, 'lines.json'))))
m = WhisperModel('small', device='cpu', compute_type='int8')
words, dur = {}, {}
for vid in lines:
    f = os.path.join(HERE, 'voice', vid + '_cb.wav'); x, sr = sf.read(f); dur[vid] = len(x) / sr
    segs, _ = m.transcribe(f, language='de', word_timestamps=True)
    words[vid] = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    print(vid, round(dur[vid], 2), ' '.join(w[0] for w in words[vid]))

def find(vid, pat, which='start'):
    for w, a, b in words[vid]:
        if re.search(pat, w, re.I): return a if which == 'start' else b
    sw = lines[vid].split()                  # whisper misheard the word: estimate from its place in the script
    i = next(i for i, w in enumerate(sw) if re.search(pat, w.strip('.,!?:'), re.I))
    a0, b0 = words[vid][0][1], words[vid][-1][2]; L = sum(len(w) + 1 for w in sw); pre = sum(len(w) + 1 for w in sw[:i + (which != 'start')])
    print(f'  (cue {pat!r} in {vid} estimated)'); return a0 + (b0 - a0) * pre / L
end = lambda vid: words[vid][-1][2]          # last spoken word (ignores trailing silence)

S = {}; T = {}
S['v1'] = .2;                 T['r1'] = S['v1'] + end('v1') + .3
S['v2'] = T['r1'] + .25;      T['r2'] = S['v2'] + end('v2') + .35
S['v3'] = T['r2'] + .15;      T['r3'] = S['v3'] + end('v3') + .35
S['v4'] = T['r3'] + .2;       T['fight'] = S['v4'] + end('v4') + .35
S['v5'] = T['fight'] + .15
GRAB = S['v5'] + find('v5', r'^packt'); RAM = S['v5'] + find('v5', r'^rammt'); SLAP = S['v5'] + find('v5', r'^schwanz', 'end') + .2
T['win'] = max(S['v5'] + end('v5') + .4, SLAP + 1.6)
S['v6'] = T['win'] + .15
T['size18'] = S['v3'] + find('v3', r'achtzehn|^18'); T['size12'] = S['v3'] + find('v3', r'zwölf|^12')
T['ball'] = S['v4'] + find('v4', r'fußball|fussball') - .1
T['scar'] = S['v6'] + find('v6', r'^narben') - .2; T['cta'] = S['v6'] + find('v6', r'^wer$|^wer\b')
DUR = round(S['v6'] + end('v6') + 1.2, 2)
SCORE = [[round(T['r2'] - .7, 2), 'p'], [round(T['r3'] - .7, 2), 'p'], [round(T['fight'] - .7, 2), 'k'], [round(SLAP + 1.2, 2), 'p']]

# captions: script words, timed by whisper (index-aligned when the counts match, else spread by length)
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
        if len(chunk) == 3 or w[-1] in '.,!?:': flush(); chunk = []
    if chunk: flush()
out = {'dur': DUR, 'start': {k: round(v, 2) for k, v in S.items()}, 'T': {k: round(v, 2) for k, v in T.items()},
       'cue': {'GRAB': round(GRAB, 2), 'RAM': round(RAM, 2), 'SLAP': round(SLAP, 2)}, 'score': SCORE, 'caps': caps}
json.dump(out, open(os.path.join(HERE, 'captions.json'), 'w'), ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('dur', 'start', 'T', 'cue', 'score')}))
