#!/usr/bin/env bash
# Linux. Ejecutar con bash prototipo/scripts/preparar.sh desde la raíz.
# Requiere Blender 4.3, FFmpeg con libass, Cairo, Python 3.12 y Node con npm.
set -euo pipefail
cd "$(dirname "$0")/../.."
for cmd in blender ffmpeg ffprobe python3 npm; do command -v "$cmd"; done
filters=$(ffmpeg -hide_banner -filters 2>&1)
grep -w subtitles <<< "$filters"
grep -w xfade <<< "$filters"
root="${ANIM_TOOLS:-$PWD/salida/herramientas}"
mkdir -p "$root"
root=$(cd "$root" && pwd)
python3 -m venv "$root/env"
"$root/env/bin/python" -m pip install numpy==2.3.5 pillow==13.0.0 pydantic==2.13.4 \
  pysubs2==1.9.1 cairosvg==2.9.1 faster-whisper==1.2.1
npm install --prefix "$root/cli" --cache "$root/npm-cache" --no-audit --no-fund @anthropic-ai/claude-code@2.1.346
"$root/cli/node_modules/.bin/claude" --version
"$root/env/bin/python" - <<'PY'
import numpy, PIL, pydantic, pysubs2, cairosvg, faster_whisper
assert cairosvg.svg2png(bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"/>').startswith(b'\x89PNG')
PY
# Descargar el modelo multilingüe solo cuando se solicita.
if [[ "${1:-}" == "--voz" ]]; then
  "$root/env/bin/python" - "$root/tiny" <<'PY'
import sys
from faster_whisper import WhisperModel
from faster_whisper.utils import download_model
download_model("tiny", output_dir=sys.argv[1])
WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
PY
fi
printf 'Activa Python con source %q/env/bin/activate\n' "$root"
printf 'Ejecuta Claude Code con %q/cli/node_modules/.bin/claude\n' "$root"
