# Werkzeuge für Ozean-Duell-Videos

- `animals.py` – gezeichnete Tiere (orca, shark, mega, bull, blue, sperm, squid, octo, mantis, croc)
- `shorts.py` – erzeugt Duell-Shorts (9:16) aus der Liste `SH`
- `long.py` – erzeugt das lange Top-5-Video (16:9)
- `thumb.py`, `brand.py` – Thumbnail, Profilbild, Banner

Benötigt: python3, Pillow, numpy, ffmpeg, `pip install piper-tts` und die Stimme
`de_DE-thorsten-high` von huggingface.co/rhasspy/piper-voices
(erwartet unter `../voice/de_DE-thorsten-high.onnx` relativ zu diesem Ordner).

---

# Cartoon-Shorts – Original-Pipeline (Dezember 2026)

Damit wurden die Cartoon-Shorts auf @OzeanDuelle gebaut: Pottwal vs. Riesenkalmar, Megalodon vs. Blauwal, Krokodil vs. Bullenhai, Fangschreckenkrebs vs. Krake, Orca vs. Pottwal und Megalodon vs. Weißer Hai.
Das ist **nicht** `cartoon.py`, sondern eine eigene Pipeline.

## Dateien
- `cartoon_original.py`: Startskript mit den Befehlen `stimme`, `bauen`, `titel` und `liste`.
- `cartoon_original/main.js`: Die Zeichen-Engine (Canvas 2D).
  - **Alle Tier-Grafiken sind dort als Code gezeichnet**, es gibt keine Bilddateien: megalodon, weisshai, bullenhai, tigerhai, hammerhai, anglerfisch, fangzahnfisch, blauwal, buckelwal, orca, krokodil, krebs (Fangschreckenkrebs), krake, pottwal.
  - Hintergrund, Runden (size, weigh, jaw, race, punch, brain, extinct), Kampf, Sieger, Anzeigetafel, Untertitel und Titelbild (`?cover=1`) stecken ebenfalls dort.
- `cartoon_original/index.html`: Seite, die `main.js` lädt (`?ep=<episode>`).
- `cartoon_original/fonts/`: Schriften Lilita One und Fredoka (SIL Open Font License, siehe `OFL.md`).
- Skripte in `cartoon_original/`:
  - `build.sh`: eine Episode komplett bauen.
  - `voices.py`: 3 Stimm-Takes pro Satz erzeugen.
  - `pick.py`: den besten Take wählen. Bewertet werden Ähnlichkeit zum Text (Whisper), ob Deutsch erkannt wird, und das Sprechtempo.
  - `timing.py`: Wort-Zeitstempel → Schnittpunkte + Wort-für-Wort-Untertitel (`captions.json`).
  - `mix.py`: Musik, Geräusche und Stimme mischen.
  - `fake_timing.py` / `times.py`: Vorschau-Helfer.
- `cartoon_original/ep/<episode>/`: Daten jeder Episode.
  - `ep.json`: Tiere, Runden, Kampf-Aktionen, Sieger, Fakt.
  - `lines.json`: Sprechertext.
  - `captions.json`: Timing.
  - `events.json`: Geräusch-Zeitpunkte.
  - `POST.md`: YouTube-Titel und -Beschreibung.
  - `cover.jpg`: Titelbild.
  - `voice/*_cb.wav`: die verwendeten Stimm-Takes.
  - Episoden: `megalodon-blauwal`, `krokodil-bullenhai`, `krebs-krake`, `orca-pottwal`, `megalodon-weisshai`.
- `cartoon_original/pottwal_original/`: Der allererste Cartoon-Short (Pottwal vs. Riesenkalmar). Er hat eine eigene, ältere Engine samt Daten und Stimmen und wird mit derselben Bibliothek gerendert.
- `cartoon_original/stimme_referenz_de.wav`: Die deutsche Referenzaufnahme (≈ 0,4 MB), aus der alle Stimmen geklont werden.

## Stimme
- **Modell:** Chatterbox Multilingual TTS von **Resemble AI**, Lizenz MIT.
  - Code: https://github.com/resemble-ai/chatterbox (`pip install chatterbox-tts`, benutzt wurde Version 0.1.7).
  - Gewichte: https://huggingface.co/ResembleAI/chatterbox. Sie werden beim ersten Start automatisch geladen, ca. 3 GB, und sind deshalb **nicht** im Repo.
- **Aufruf:** `ChatterboxMultilingualTTS.from_pretrained(device='cpu')`, dann `generate(text, language_id='de', …)`.
- **Referenz-Stimme:**
  - Die Referenzaufnahme wurde einmal mit der eingebauten Standardstimme von Chatterbox erzeugt: `language_id='de'`, ohne Referenz, `exaggeration=0.6`, `cfg_weight=0.5`, `temperature=0.7`, Seed 42.
  - Das ist Satz 3 aus dem Pottwal-Short. Er klang am natürlichsten und liegt als `stimme_referenz_de.wav` bei. Dieselbe Datei liegt auch in jeder Episode unter `voice/ref_de.wav`.
- **Alle weiteren Sätze:**
  - Geklont mit `audio_prompt_path=ref_de.wav`, `exaggeration=0.55`, `cfg_weight=0.5`, `temperature=0.7`.
  - Pro Satz entstehen 3 Takes mit den Seeds 5, 17 und 31. `pick.py` nimmt den besten.
- **Hinweis:** Chatterbox setzt ein unhörbares Wasserzeichen (Perth). Auf der CPU dauert ein Take ca. 2 Minuten.

## Was sonst nötig ist
- **lemo-opuscar** (https://github.com/lemomo-ai/lemo-opuscar), benutzt wurde Commit `439b98a`, Pfad per `LIB=…`. Es liefert:
  - das Rendern (Headless-Chromium/Playwright: `core/render/still.mjs`, `video.mjs`, `events.mjs`, `mux.sh`),
  - die Python-Umgebung `.venv` mit faster-whisper, numpy, soundfile, soxr und scipy,
  - den Instrumenten-Sampler `core/audio/sampler.py` mit den CC0-Samples des VS Chamber Orchestra (ca. 1 GB, nicht im Repo).
- **Werkzeuge:** ffmpeg, Node.js. faster-whisper `small` wird automatisch geladen.

## Ablauf (neue Episode)
1. Ordner `cartoon_original/ep/<tier-a>-<tier-b>/` anlegen. Darin `lines.json` (Sätze v1–v6), `ep.json` (nach Vorlage der anderen Episoden) und `voice/ref_de.wav` ablegen.
2. `CB_PY=<python mit chatterbox> python3 werkzeuge/cartoon_original.py stimme <episode>`
3. `python3 werkzeuge/cartoon_original.py bauen <episode>` erzeugt `ep/<episode>/<episode>.mp4` in 1080x1920 mit 30 fps.
4. `python3 werkzeuge/cartoon_original.py titel <episode>` setzt das Titelbild davor (0,6 s, weiche Überblendung).

Hochformat-Safe-Zones sind eingehalten: Anzeigetafel oben bei y≈150, Texte ab y≈230, das untere Viertel bleibt frei, alles mittig.
