#!/usr/bin/env bash
# Blender 4.3, EGL, FFmpeg, DejaVu Sans Bold y Python con Pillow y NumPy.
set -euo pipefail
cd "$(dirname "$0")/.."
out=salida/luz
mkdir -p "$out"
version=$(blender -b --factory-startup --python-expr "import sys;print('pyver=%s.%s'%sys.version_info[:2])" | sed -n 's/^pyver=//p')
if [[ ! -d "$out/lib/moderngl" ]]; then
 python3 -m pip install --only-binary=:all: --python-version "$version" --target "$out/lib" moderngl==5.12.0 glcontext==3.0.0
fi
blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- "$out" empleado
blender -b "$out/empleado.blend" --python-exit-code 1 -P personajes/capas.py
python3 personajes/luz.py "$@"
