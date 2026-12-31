#!/bin/bash
# Calcula todas las imagenes de la demo. Se puede cortar y volver a lanzar: salta lo ya hecho. Un solo render a la vez.
cd "$(dirname "$0")/.."; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; f() { grep -E "Error|line |TOTAL"; }
P=0,3,6,9,12,15,18,21
"$B" -b -P 3d/edificio.py -- tarde 1280 24 renders/giro $P 2>&1 | f; "$B" -b -P 3d/edificio.py -- dia 1280 24 renders/giro $P 2>&1 | f
for t in A B D; do "$B" -b -P 3d/edificio.py -- dia 3072 32 renders/360 360:$t 2>&1 | f; done
for h in tarde dia; do "$B" -b -P 3d/edificio.py -- $h 1280 24 renders/giro todas 2>&1 | f; done
python 3d/armar_web.py
