# Werkzeuge für Ozean-Duell-Videos

- `animals.py` – gezeichnete Tiere (orca, shark, mega, bull, blue, sperm, squid, octo, mantis, croc)
- `shorts.py` – erzeugt Duell-Shorts (9:16) aus der Liste `SH`
- `long.py` – erzeugt das lange Top-5-Video (16:9)
- `thumb.py`, `brand.py` – Thumbnail, Profilbild, Banner

Benötigt: python3, Pillow, numpy, ffmpeg, `pip install piper-tts` und die Stimme
`de_DE-thorsten-high` von huggingface.co/rhasspy/piper-voices
(erwartet unter `../voice/de_DE-thorsten-high.onnx` relativ zu diesem Ordner).
