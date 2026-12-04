#!/usr/bin/env python3
"""Ozean-Duelle Cartoon-Shorts (Original-Pipeline, Dezember 2026) - Startskript.

Das eigentliche Programm liegt in werkzeuge/cartoon_original/ (Zeichen-Engine main.js + Python-Skripte).
Dieses Skript ruft die Schritte nur der Reihe nach auf. Details: werkzeuge/README.md.

  python3 werkzeuge/cartoon_original.py stimme  <episode>   # 3 Chatterbox-Takes pro Satz (venv mit chatterbox-tts)
  python3 werkzeuge/cartoon_original.py bauen   <episode>   # bester Take -> Timing -> Ton -> Video -> mp4
  python3 werkzeuge/cartoon_original.py titel   <episode>   # Titelbild rendern und vor das Video setzen
  python3 werkzeuge/cartoon_original.py liste                # vorhandene Episoden

Umgebungsvariablen: LIB (Pfad zu lemo-opuscar, Standard /root/lemo-opuscar),
CB_PY (Python mit chatterbox-tts, Standard: python3), WORKERS (Render-Prozesse, Standard 3).
"""
import os, subprocess, sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cartoon_original')
LIB = os.environ.get('LIB', '/root/lemo-opuscar')


def run(cmd, cwd=None):
    print('>', ' '.join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def titel(ep):
    d = os.path.join(HERE, 'ep', ep)
    run(['node', 'core/render/still.mjs', HERE, '0', '--size', '1080x1920', '--q', f'ep={ep}&cover=1',
         '--prefix', 'cover-', '--out', d], cwd=LIB)
    os.replace(os.path.join(d, 'cover-0.jpg'), os.path.join(d, 'cover.jpg'))
    v = os.path.join(d, f'{ep}.mp4'); raw = os.path.join(d, f'{ep}_nocover.mp4')
    if not os.path.exists(raw): os.replace(v, raw)
    # 0,6 s Titelbild, 0,25 s Überblendung ins Intro, Ton um 0,35 s verschoben
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', '0.6', '-i', os.path.join(d, 'cover.jpg'), '-i', raw,
         '-filter_complex', '[0:v]fps=30,format=yuv420p,setsar=1,settb=1/30[c];[1:v]fps=30,format=yuv420p,setsar=1,settb=1/30[v];'
                            '[c][v]xfade=transition=fade:duration=0.25:offset=0.35[vo];[1:a]adelay=350|350[ao]',
         '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
         '-movflags', '+faststart', v])


def main():
    if len(sys.argv) < 2: print(__doc__); return
    cmd, ep = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    if cmd == 'liste': print('\n'.join(sorted(os.listdir(os.path.join(HERE, 'ep'))))); return
    if not ep: sys.exit('Episode fehlt, z. B. orca-pottwal')
    if cmd == 'stimme': run([os.environ.get('CB_PY', 'python3'), 'voices.py', f'ep/{ep}'], cwd=HERE)
    elif cmd == 'bauen': run(['sh', 'build.sh', ep] + sys.argv[3:], cwd=HERE)
    elif cmd == 'titel': titel(ep)
    else: print(__doc__)


if __name__ == '__main__':
    main()
