#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=salida/revision
mkdir -p "$out"
if [[ ! -d "$out/lib/moderngl" ]]; then
 /usr/bin/python3 -m pip install --target "$out/lib" moderngl==5.12.0 glcontext==3.0.0
fi
blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- "$out" empleado
blender -b "$out/empleado.blend" --python-exit-code 1 -P personajes/capas_casa.py
/usr/bin/python3 personajes/revision.py "$@"
