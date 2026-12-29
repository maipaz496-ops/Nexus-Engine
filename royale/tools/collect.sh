#!/bin/bash
# Files that travel with the battle royale.  collect.sh [folder]
set -euo pipefail
cd "$(dirname "$0")/../.."; O=${1:-royale/android/app/build/royale-assets/royale}; rm -rf "$O"; mkdir -p "$O"/{shaders,royale,models/park,animations,textures/terrain,audio}
[ -n "${NX_NO_SPV:-}" ] || python3 tools/shaders/build_shaders.py ${NX_PC:+--pc} --out "$O/shaders/spv";
 if [ -f "$O/shaders/spv/manifest.json" ]; then mv "$O/shaders/spv/manifest.json" "$O/shaders/"; else cp shaders/manifest.json "$O/shaders/"; fi
cp -r royale/assets/{textures,models,sounds} "$O/royale/"; cp assets/audio/park/{pie_{vereda,asfalto,piso,madera,cesped,tierra,arena,grava}_*,step_water_*,ropa_*,caida_*}.wav "$O/audio/"; for f in models/park/nubes.png animations/NX_{Callejera,Royale,Pack1}.glb animations/NX_{Callejera,Royale}.json; do cp "assets/$f" "$O/$f"; done
if [ -n "${NX_ASTC:-}" ]; then T=$O/royale/textures; [ -n "$(ls royale/assets2k/textures/*.ktx 2>/dev/null)" ] || { echo "no assets2k: tools/pack2k.py"; exit 1; }      # Apple: the pictures of 2048 in ASTC take the place of the small ones
  rm -f "$T"/*_2k.ktx "$T/suelo.png"; cp royale/assets2k/textures/*.ktx "$T/"; [ ! -f royale/assets2k/callejera.glb ] || cp royale/assets2k/callejera.glb "$O/royale/models/"; fi
if [ -n "${NX_PC:-}" ] && [ -f royale/assets2k/callejera_pc.glb ]; then cp royale/assets2k/callejera_pc.glb "$O/royale/models/callejera.glb"; fi      # a computer has the memory for her pictures of 2048 as they are
du -sh "$O"
