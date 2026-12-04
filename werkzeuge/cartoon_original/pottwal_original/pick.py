"""Pick the cleanest take per line: whisper transcript vs. script (word similarity), penalise odd lengths → voice/<id>_cb.wav"""
import json, os, re, shutil, difflib, glob, sys
import soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__)); m = WhisperModel('small', device='cpu', compute_type='int8')
norm = lambda s: re.sub(r'[^a-zäöüß0-9 ]', ' ', s.lower().replace('achtzehn', '18').replace('zwölf', '12').replace('zweitausend', '2000').replace('eins', '1').replace('zwei', '2').replace('drei', '3')).split()
PAT = sys.argv[1] if len(sys.argv) > 1 else '_c*'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for vid, text in json.load(open(os.path.join(HERE, 'lines.json'))):
    if ONLY and vid not in ONLY: continue
    best = None
    for f in sorted(glob.glob(os.path.join(HERE, 'voice', vid + PAT + '.wav'))):
        segs, _ = m.transcribe(f, language='de'); hyp = ' '.join(s.text for s in segs)
        _, info = m.transcribe(f); de = info.language_probability if info.language == 'de' else 0   # how German does it sound?
        x, sr = sf.read(f); d = len(x) / sr; cps = len(text) / d
        score = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio() + .5 * de - (0 if 11 < cps < 19 else .2)
        print(f'{os.path.basename(f)} {d:.2f}s {cps:.1f}cps de {de:.2f} score {score:.2f} | {hyp.strip()}')
        if not best or score > best[0]: best = (score, f)
    shutil.copy(best[1], os.path.join(HERE, 'voice', vid + '_cb.wav')); print('→', os.path.basename(best[1]))
