#!/bin/bash
# Files that travel inside the APK: SPIR-V shaders and only the models / textures Nexus Park uses.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=platform/android/app/build/nexus-assets/nexus
rm -rf "$O"; mkdir -p "$O/shaders" "$O/models" "$O/animations" "$O/textures/terrain"
cp shaders/manifest.json /tmp/nx_manifest_before.json
python3 tools/shaders/build_shaders.py --out "$O/shaders/spv"
cmp shaders/manifest.json /tmp/nx_manifest_before.json
cp shaders/manifest.json "$O/shaders/"
cp assets/models/personaje.glb "$O/models/"
[ -f assets/models/callejera.glb ] && cp assets/models/callejera.glb "$O/models/"
cp assets/animations/*.glb assets/animations/*.json "$O/animations/"
cp assets/textures/terrain/proc_{grass,sand}_1k.jpg "$O/textures/terrain/"
cp assets/textures/*.png assets/textures/*.jpg "$O/textures/"
mkdir -p "$O/models/park"; cp assets/models/park/* "$O/models/park/"
mkdir -p "$O/audio/madero" "$O/audio/park"
cp assets/audio/park/*.wav "$O/audio/park/"
cp assets/audio/madero/{step_brick_1,step_brick_2,step_brick_3,step_grass_1,step_grass_2,step_grass_3,step_wood_2,amb_lapping,amb_wind,gull_a,gull_b,gull_c}.wav "$O/audio/madero/"
du -sh "$O"
