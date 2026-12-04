#!/bin/sh
# One episode, one command: pick takes → timing → sound events → mix → render 1080x1920 → mux.   sh build.sh <ep> [--skip-pick]
set -e
EP=$1; LIB=${LIB:-/root/lemo-opuscar}; HERE=$(cd "$(dirname "$0")" && pwd); export LIB HF_HUB_DISABLE_XET=1; PY="$LIB/.venv/bin/python"; D="$HERE/ep/$EP"
[ "$2" = "--skip-pick" ] || "$PY" "$HERE/pick.py" "$EP"
"$PY" "$HERE/timing.py" "$EP"
cd "$LIB"
node core/render/events.mjs "$HERE" --q "ep=$EP" --size 540x960 --out "$D/events.json"
"$PY" "$HERE/mix.py" "$EP" "$D/out/mix.wav"
node core/render/video.mjs "$HERE" --fps 30 --workers ${WORKERS:-3} --size 1080x1920 --q "ep=$EP" --out "$D/out/video.mp4"
sh core/render/mux.sh "$D/out/video.mp4" "$D/out/mix.wav" "$D/$EP.mp4" 30 0
echo "done: $D/$EP.mp4"
