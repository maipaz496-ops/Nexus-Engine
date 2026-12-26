#!/usr/bin/env bash
# On a Mac: builds play_preview on native Metal (same device and shaders as the iPhone).  metal_preview.sh <build dir>   -> <build dir>/play_metal, <build dir>/nexus.metallib
set -euo pipefail
cd "$(dirname "$0")/../.."; B=${1:-build-metal}; mkdir -p "$B/air"
for f in platform/ios/Shaders/*.metal; do n=$(basename "$f" .metal); xcrun -sdk macosx metal -std=macos-metal2.3 -O2 -Wno-unused-variable -Wno-missing-prototypes -c "$f" -o "$B/air/$n.air" & [ $(jobs -r | wc -l) -lt 4 ] || wait -n 2>/dev/null || wait; done; wait
xcrun -sdk macosx metallib "$B"/air/*.air -o "$B/nexus.metallib"; ls -la "$B/nexus.metallib"
cmake -S . -B "$B" -DCMAKE_BUILD_TYPE=Release -DNX_BUILD_TESTS=OFF -DNX_BUILD_VULKAN=OFF > /dev/null; cmake --build "$B" --parallel --target nexus_editor 2>&1 | grep -E "error|Built target" || true
I="-Iengine -I. -Iplatform/play -Iplatform/ios/App -Iplatform/macos -std=c++17 -O2 -w"
for f in platform/play/*.cpp tools/preview/play_preview.cpp; do clang++ $I -DNX_METAL=1 -c "$f" -o "$B/$(basename "$f").o" & done; wait
for f in platform/ios/App/MetalDevice.mm platform/macos/MetalPreview.mm; do clang++ $I -fobjc-arc -c "$f" -o "$B/$(basename "$f").o"; done
clang++ "$B"/*.cpp.o "$B"/*.mm.o $(find "$B" -name "libnexus_editor.a") $(find "$B" -name "libnexus_*.a" ! -name "libnexus_editor.a") $(find "$B" -name "*.a" ! -name "libnexus_*") $(find "$B" -name "libnexus_core.a") -framework Metal -framework MetalKit -framework QuartzCore -framework Foundation -framework CoreGraphics -framework AppKit -o "$B/play_metal"; ls -la "$B/play_metal"
