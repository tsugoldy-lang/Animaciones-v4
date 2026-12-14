#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
destino=${1:-salida/euforia}
mkdir -p "$destino"
for actor in empleado mateo; do
 blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- "$destino/poses" "$actor"
done
blender -b --factory-startup --python-exit-code 1 -P personajes/saludo.py -- "$destino/poses" "$destino"
blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/verificar_saludo.py
python3 personajes/sonido.py "$destino"
if [[ "${MOTOR:-toon}" == "cycles" ]]; then
 blender -b "$destino/Saludo.blend" -a
 ffmpeg -v error -n -framerate 60 -start_number 1 -i "$destino/f_%04d.png" -i "$destino/saludo.wav" -frames:v 300 -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$destino/Saludo.mp4"
else
 version=$(blender -b --factory-startup --python-expr "import sys;print('pyver=%s.%s'%sys.version_info[:2])" | sed -n 's/^pyver=//p')
 python3 -m pip install --only-binary=:all: --python-version "$version" --target "$destino/lib" moderngl==5.12.0 glcontext==3.0.0
 blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/render_toon.py
fi
