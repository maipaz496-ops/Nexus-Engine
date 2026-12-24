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
cp assets/animations/*.glb "$O/animations/"
cp assets/textures/terrain/proc_{grass,sand}_1k.jpg "$O/textures/terrain/"
cp assets/textures/*.png assets/textures/*.jpg "$O/textures/"
du -sh "$O"
