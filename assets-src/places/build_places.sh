#!/bin/sh
# Rebuild every building and prop. ./build_places.sh [materials] ; needs the venv (numpy scipy pillow trimesh embreex numba) and $ENVART/node (meshoptimizer)
cd "$(dirname "$0")/buildings" || exit 1
[ "$1" = materials ] && nice -n 10 python materials.py
for f in tolven_houses tolven_town tolven_tower tolven_quay props bells_places skerrow lowlantern ashgrave landmarks rind; do [ -f $f.py ] && { nice -n 10 python $f.py || exit 1; }; done
nice -n 10 python manifest_places.py
