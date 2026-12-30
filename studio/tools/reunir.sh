#!/bin/bash
# Files that travel with RAGON.  reunir.sh [folder]     NX_NO_SPV=1: without the Vulkan shaders (iPhone, Mac, Windows)
set -euo pipefail
cd "$(dirname "$0")/../.."; O=${1:-studio/android/app/build/ragon-assets/ragon}; rm -rf "$O"; mkdir -p "$O"/{fuentes,textures/terrain,shaders}
[ -n "${NX_NO_SPV:-}" ] || python3 tools/shaders/build_shaders.py --out "$O/shaders/spv" > /dev/null; if [ -f "$O/shaders/spv/manifest.json" ]; then mv "$O/shaders/spv/manifest.json" "$O/shaders/"; else cp shaders/manifest.json "$O/shaders/"; fi
cp studio/fuentes/* "$O/fuentes/"; cp assets/textures/terrain/proc_*_2k.jpg "$O/textures/terrain/"; cp assets/models/park/nubes.png "$O/"; mkdir -p "$O/materiales"; cp -r studio/materiales/{materiales.json,efectos.json,fotos,minis} "$O/materiales/"; mkdir -p "$O/plantillas"; cp studio/plantillas/* "$O/plantillas/"; du -sh "$O"
