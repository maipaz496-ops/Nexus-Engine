#!/bin/bash
# Files that travel with the battle royale.  collect.sh [folder]
set -euo pipefail
cd "$(dirname "$0")/../.."; O=${1:-royale/android/app/build/royale-assets/royale}; rm -rf "$O"; mkdir -p "$O"/{shaders,royale,models/park,animations,textures/terrain,audio}
cp shaders/manifest.json /tmp/nx_manifest_before.json; python3 tools/shaders/build_shaders.py --out "$O/shaders/spv"; cmp shaders/manifest.json /tmp/nx_manifest_before.json; cp shaders/manifest.json "$O/shaders/"
cp -r royale/assets/{textures,models,sounds} "$O/royale/"; cp assets/audio/park/{pie_{vereda,asfalto,piso,madera,cesped}_*,ropa_*,caida_*}.wav "$O/audio/"; for f in models/callejera.glb models/park/park_arboles.glb models/park/nubes.png textures/terrain/proc_grass_1k.jpg animations/NX_{Callejera,Royale,Pack1}.glb animations/NX_{Callejera,Royale}.json; do cp "assets/$f" "$O/$f"; done
du -sh "$O"
