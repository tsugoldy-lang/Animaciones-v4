#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
destino=${1:-salida/gesto}
mkdir -p "$destino"
for actor in empleado mateo; do
 blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- "$destino/poses" "$actor"
done
blender -b --factory-startup --python-exit-code 1 -P personajes/saludo.py -- "$destino/poses" "$destino"
blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/verificar_saludo.py
python3 personajes/sonido.py "$destino"
 version=$(blender -b --factory-startup --python-expr "import sys;print('pyver=%s.%s'%sys.version_info[:2])" | sed -n 's/^pyver=//p')
 python3 -m pip install --only-binary=:all: --python-version "$version" --target "$destino/lib" moderngl==5.12.0 glcontext==3.0.0
blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/estudio.py
blender -b "$destino/Saludo.blend" --python-exit-code 1 -P personajes/vuelo.py -- "$destino" --cine
blender -b "$destino/Encuentro.blend" --python-exit-code 1 -P personajes/verificar_vuelo.py
for toma in Estudio Encuentro; do
 blender -b "$destino/$toma.blend" --python-exit-code 1 -P personajes/render_toon.py
done
