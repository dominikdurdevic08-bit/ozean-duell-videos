"""3 voice takes per line, cloned from the good German reference take → <ep>/voice/<id>_r<k>.wav
/tmp/claude-0/cb-venv/bin/python voices.py ep1 ep2 ..."""
import json, sys, os, torchaudio, torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
for d in sys.argv[1:]:
    ref = d + '/voice/ref_de.wav'
    for vid, text in json.load(open(d + '/lines.json')):
        for k, seed in enumerate([5, 17, 31]):
            f = f'{d}/voice/{vid}_r{k}.wav'
            if os.path.exists(f): continue
            torch.manual_seed(seed)
            wav = m.generate(text, language_id='de', audio_prompt_path=ref, exaggeration=.55, cfg_weight=.5, temperature=.7)
            torchaudio.save(f, wav, m.sr); print(d, vid, k, round(wav.shape[-1] / m.sr, 2), flush=True)
