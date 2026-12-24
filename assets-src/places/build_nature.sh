#!/bin/bash
# Rebuild every nature asset. Needs the Poly Haven downloads (see fetch.sh) in $ENVART/dl
set -e; H=$(cd $(dirname $0)&&pwd); N=$H/../../public/assets/nature; W=${ENVART:-/tmp/claude-0/s/517447042431/scratchpad/envart}/work
P="nice -n 10 python"
if [ "$1" = all ]; then $P $H/terrain/grass_tiles.py meadow moor forest; $P $H/terrain/build_terrain.py; $P $H/nature/bark.py; $P $H/nature/atlas_conifer.py; $P $H/nature/rocks.py; fi
$P $H/nature/atlas_ground.py; $P $H/nature/ground.py; $P $H/nature/trees.py; $P $H/nature/impostors.py
nice node $H/lib/pack.mjs $W/trees_raw.glb $N/trees.glb $W/rocks_raw.glb $N/rocks.glb $W/deadwood_raw.glb $N/deadwood.glb $W/cover_raw.glb $N/cover.glb
$P $H/nature/manifest_nature.py
