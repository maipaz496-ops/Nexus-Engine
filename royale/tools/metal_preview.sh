#!/usr/bin/env bash
# On a Mac: the preview of the royale (tools/preview.cpp) on native Metal, with the device and the shaders of the iPhone.  metal_preview.sh <build dir> -> play, nexus.metallib, rules.dylib
set -euo pipefail
cd "$(dirname "$0")/../.."; B=${1:-build-metal}; mkdir -p "$B/air" "$B/o"
for f in platform/ios/Shaders/*.metal; do n=$(basename "$f" .metal); xcrun -sdk macosx metal -std=macos-metal2.3 -O2 -w -c "$f" -o "$B/air/$n.air" & [ $(jobs -r | wc -l) -lt 4 ] || wait -n 2>/dev/null || wait; done; wait
xcrun -sdk macosx metallib "$B"/air/*.air -o "$B/nexus.metallib"
cmake -S . -B "$B" -DCMAKE_BUILD_TYPE=Release -DNX_BUILD_TESTS=OFF -DNX_BUILD_VULKAN=OFF > /dev/null; cmake --build "$B" --parallel --target nexus_core 2>&1 | grep -E "error|Built target" || true
I="-Iengine -I. -Iroyale/src -Iplatform/ios/App -Iplatform/macos -std=c++20 -O2 -w -DNX_METAL=1"; N=0
for f in royale/src/*.cpp royale/tools/preview.cpp; do clang++ $I -c "$f" -o "$B/o/$(basename "$f").o" & N=$((N+1)); [ $((N%4)) -ne 0 ] || wait; done; wait
for f in platform/ios/App/MetalDevice.mm platform/macos/MetalPreview.mm; do clang++ $I -fobjc-arc -c "$f" -o "$B/o/$(basename "$f").o"; done
clang++ "$B"/o/*.o $(find "$B" -name "libnexus_*.a" ! -name "libnexus_core.a") $(find "$B" -name "libnexus_core.a") $(find "$B" -name "*.a" ! -name "libnexus_*") -framework Metal -framework MetalKit -framework QuartzCore -framework Foundation -framework CoreGraphics -framework AppKit -o "$B/play"
dotnet publish royale/rules/Rules.csproj -c Release -r osx-x64 -o "$B/rules" | tail -2; ls -la "$B/play" "$B/nexus.metallib" "$B/rules"
