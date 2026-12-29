#!/bin/bash
# Files that travel with the open world.  reunir.sh [folder]
set -euo pipefail
cd "$(dirname "$0")/../.."; O=${1:-mundo/android/app/build/mundo-assets/mundo}; rm -rf "$O"; mkdir -p "$O"/{shaders,mundo,royale/models,royale/textures,models/park,animations,audio}
[ -n "${NX_NO_SPV:-}" ] || python3 tools/shaders/build_shaders.py --out "$O/shaders/spv"; if [ -f "$O/shaders/spv/manifest.json" ]; then mv "$O/shaders/spv/manifest.json" "$O/shaders/"; else cp shaders/manifest.json "$O/shaders/"; fi
cp -r mundo/assets/* "$O/mundo/"; cp royale/assets/textures/{ui,suelo}.png "$O/royale/textures/"; cp royale/assets/models/callejera.glb "$O/royale/models/"; if [ -n "${NX_ASTC:-}" ]; then cp royale/assets2k/callejera.glb "$O/royale/models/"; fi      # Apple: her pictures of 2048 in ASTC
cp assets/audio/park/{pie_{cesped,tierra,arena}_*,step_water_*,caida_*}.wav "$O/audio/"; for f in models/park/nubes.png animations/NX_{Callejera,Royale,Pack1}.glb animations/NX_{Callejera,Royale}.json; do cp "assets/$f" "$O/$f"; done; du -sh "$O"
