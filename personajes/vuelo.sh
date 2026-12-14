#!/usr/bin/env bash
# Uso: bash personajes/vuelo.sh salida/saludo salida/vuelo
set -euo pipefail
cd "$(dirname "$0")/.."
base=${1:-salida/euforia}
destino=${2:-salida/vuelo}
test -f "$base/Saludo.blend" && test -f "$base/saludo.wav" || {
 echo 'Falta la escena base. Ejecuta primero bash personajes/saludo.sh' >&2
 exit 1
}
mkdir -p "$destino"
test ! -e "$destino/Vuelo.mp4"
if [[ -d "$base/lib" ]]; then
 mkdir -p "$destino/lib"
 cp -r "$base/lib/." "$destino/lib/"
else
 version=$(blender -b --factory-startup --python-expr "import sys;print('pyver=%s.%s'%sys.version_info[:2])" | sed -n 's/^pyver=//p')
 python3 -m pip install --only-binary=:all: --python-version "$version" --target "$destino/lib" moderngl==5.12.0 glcontext==3.0.0
fi
blender -b "$base/Saludo.blend" --python-exit-code 1 -P personajes/vuelo.py -- "$destino"
blender -b "$destino/Vuelo.blend" --python-exit-code 1 -P personajes/verificar_vuelo.py
python3 personajes/aire.py "$base/saludo.wav" "$destino/saludo.wav"
blender -b "$destino/Vuelo.blend" --python-exit-code 1 -P personajes/render_toon.py
