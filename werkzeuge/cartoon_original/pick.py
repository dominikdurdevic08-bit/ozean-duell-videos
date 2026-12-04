"""Pick the cleanest of the 3 takes per line: whisper transcript vs. script + how German it sounds → ep/<ep>/voice/<id>_cb.wav
HF_HUB_DISABLE_XET=1 "$LIB/.venv/bin/python" pick.py <ep>"""
import json, os, re, shutil, difflib, glob, sys
import soundfile as sf
from faster_whisper import WhisperModel
ROOT = os.path.dirname(os.path.abspath(__file__)); m = WhisperModel('small', device='cpu', compute_type='int8')
NUM = {'eins': '1', 'zwei': '2', 'drei': '3', 'sechs': '6', 'neun': '9', 'zehn': '10', 'zwölf': '12', 'achtzehn': '18', 'dreißig': '30', 'vierzig': '40', 'fünfzig': '50', 'hundert': '100', 'achtzig': '80', 'zweitausend': '2000'}
def norm(s):
    s = re.sub(r'[^a-zäöüß0-9 ]', ' ', s.lower()); return [NUM.get(w, w) for w in s.split()]
EP = sys.argv[1]; HERE = os.path.join(ROOT, 'ep', EP)
for vid, text in json.load(open(os.path.join(HERE, 'lines.json'))):
    best = None
    for f in sorted(glob.glob(os.path.join(HERE, 'voice', vid + '_r*.wav'))):
        segs, info = m.transcribe(f, language=None); hyp = ' '.join(s.text for s in segs)
        de = info.language_probability if info.language == 'de' else 0
        if info.language != 'de': segs, _ = m.transcribe(f, language='de'); hyp = ' '.join(s.text for s in segs)
        x, sr = sf.read(f); d = len(x) / sr; cps = len(text) / d
        score = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio() + .5 * de - (0 if 11 < cps < 19 else .2)
        print(f'{EP} {os.path.basename(f)} {d:.2f}s {cps:.1f}cps de {de:.2f} score {score:.2f} | {hyp.strip()}', flush=True)
        if not best or score > best[0]: best = (score, f)
    shutil.copy(best[1], os.path.join(HERE, 'voice', vid + '_cb.wav')); print('→', os.path.basename(best[1]), round(best[0], 2), flush=True)
