#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
destino=${1:-salida/saludo}
mkdir -p "$destino"
for actor in empleado mateo; do
 blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- "$destino/poses" "$actor"
done
blender -b --factory-startup --python-exit-code 1 -P personajes/saludo.py -- "$destino/poses" "$destino"
blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/verificar_saludo.py
blender -b "$destino/Saludo.blend" -a
python3 personajes/sonido.py "$destino"
ffmpeg -v error -n -framerate 30 -start_number 1 -i "$destino/f_%04d.png" -i "$destino/saludo.wav" -frames:v 150 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$destino/Saludo.mp4"
