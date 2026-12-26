#!/bin/bash
# Files that travel inside the editor app: her character, the wardrobe, animations, sounds, textures and the scenery of the starters.
# Left out (they stay in the repository): models from other people, their weapons and effects, the old city blocks and the map of the park (another 270 MB; its game is the app NexusPark).
set -euo pipefail
cd "$(dirname "$0")/../.."; O=platform/ios/build/editor/assets; rm -rf "$O"; mkdir -p "$O/models"
cp -R assets/animations assets/audio assets/textures assets/wardrobe "$O/"
cp assets/models/{callejera,callejera_cuerpo,personaje,showcase,Mesa_Madera}.glb "$O/models/"; cp -R assets/models/madero assets/models/props "$O/models/"
if find "$O" | grep -iE "/(quinque|ixa|block_|silent_muse|neon_shadow|fx_|maletin|body_|female_)"; then echo "a model of somebody else is in the bundle" >&2; exit 1; fi
du -sh "$O"
