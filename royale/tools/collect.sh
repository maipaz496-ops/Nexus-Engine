#!/bin/bash
# Files that travel with the battle royale.  collect.sh [folder]
set -euo pipefail
cd "$(dirname "$0")/../.."; O=${1:-royale/android/app/build/royale-assets/royale}; rm -rf "$O"; mkdir -p "$O"/{shaders,royale,models/park,animations,textures/terrain,audio}
python3 tools/shaders/build_shaders.py --out "$O/shaders/spv"; cp shaders/manifest.json "$O/shaders/"
cp -r royale/assets/{textures,models,sounds} "$O/royale/"; cp assets/audio/park/{pie_{vereda,asfalto,piso,madera,cesped,tierra,arena,grava}_*,step_water_*,ropa_*,caida_*}.wav "$O/audio/"; for f in models/callejera.glb models/park/park_arboles.glb models/park/nubes.png animations/NX_{Callejera,Royale,Pack1}.glb animations/NX_{Callejera,Royale}.json; do cp "assets/$f" "$O/$f"; done
du -sh "$O"
