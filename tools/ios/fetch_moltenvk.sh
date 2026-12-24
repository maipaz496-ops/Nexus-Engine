#!/usr/bin/env bash
# MoltenVK (Khronos, Apache 2.0): official prebuilt release, unpacked as platform/ios/MoltenVK/{MoltenVK.xcframework,include,macos}
set -euo pipefail
V=v1.2.11; cd "$(dirname "$0")/../../platform/ios"; rm -rf MoltenVK; mkdir -p MoltenVK/tmp
curl -fsSL --retry 4 -o MoltenVK/tmp/m.tar "https://github.com/KhronosGroup/MoltenVK/releases/download/$V/MoltenVK-all.tar"
shasum -a 256 MoltenVK/tmp/m.tar
tar -xf MoltenVK/tmp/m.tar -C MoltenVK/tmp; P=$(find MoltenVK/tmp -type d -path "*static/MoltenVK.xcframework" | head -1); ls "$P"
cp -R "$P" MoltenVK/; cp -R "$(find MoltenVK/tmp -type d -name include -path '*MoltenVK/include' | head -1)" MoltenVK/include
mkdir -p MoltenVK/macos; cp "$(find MoltenVK/tmp -name libMoltenVK.dylib -path '*macOS*' | head -1)" MoltenVK/macos/; cp "$(find MoltenVK/tmp -name LICENSE | head -1)" MoltenVK/LICENSE; rm -rf MoltenVK/tmp; ls MoltenVK MoltenVK/include
