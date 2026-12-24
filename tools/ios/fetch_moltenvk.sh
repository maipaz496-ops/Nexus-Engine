#!/usr/bin/env bash
# MoltenVK (Khronos, Apache 2.0): official prebuilt release, unpacked as platform/ios/MoltenVK/{MoltenVK.xcframework,include,macos}
set -euo pipefail
V=v1.3.0; cd "$(dirname "$0")/../../platform/ios"; rm -rf MoltenVK; mkdir -p MoltenVK/tmp
curl -fsSL --retry 4 -o MoltenVK/tmp/m.tar "https://github.com/KhronosGroup/MoltenVK/releases/download/$V/MoltenVK-all.tar"
echo "3cfddbc1e55a79e0732b7b857541240a059959487ccdc5dcf5a431825b92dffc  MoltenVK/tmp/m.tar" | shasum -a 256 -c -
tar -xf MoltenVK/tmp/m.tar -C MoltenVK/tmp; P=$(find MoltenVK/tmp -type d -path "*static/MoltenVK.xcframework" | head -1); ls "$P"
cp -R "$P" MoltenVK/; cp -R "$(find MoltenVK/tmp -type d -name include -path '*MoltenVK/include' | head -1)" MoltenVK/include
mkdir -p MoltenVK/macos; cp "$(find MoltenVK/tmp -name libMoltenVK.dylib -path '*macOS*' | head -1)" MoltenVK/macos/; cp "$(find MoltenVK/tmp -name LICENSE | head -1)" MoltenVK/LICENSE; rm -rf MoltenVK/tmp; ls MoltenVK MoltenVK/include
