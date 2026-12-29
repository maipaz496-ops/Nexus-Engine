#!/bin/bash
# armar.sh   On a Mac: RAGON.app for Apple and Intel processors -> build/RAGON.app and build/RAGON-Mac.zip (signed only for running, not by Apple)
set -eo pipefail; cd "$(dirname "$0")"; mkdir -p build; [ -d build/datos/fuentes ] || NX_NO_SPV=1 bash ../tools/reunir.sh "$PWD/build/datos"
I=build/Assets.xcassets/AppIcon.appiconset; mkdir -p $I; S=""; for z in 16 32 128 256 512; do sips -s format png -z $z $z ../arte/icono.png --out $I/$z.png > /dev/null; d=$((z*2)); sips -s format png -z $d $d ../arte/icono.png --out $I/$z@2x.png > /dev/null; S="$S{\"filename\":\"$z.png\",\"idiom\":\"mac\",\"scale\":\"1x\",\"size\":\"${z}x${z}\"},{\"filename\":\"$z@2x.png\",\"idiom\":\"mac\",\"scale\":\"2x\",\"size\":\"${z}x${z}\"},"; done
echo "{\"images\":[${S%,}],\"info\":{\"author\":\"xcode\",\"version\":1}}" > $I/Contents.json; echo '{"info":{"author":"xcode","version":1}}' > build/Assets.xcassets/Contents.json
xcodegen generate -q
xcodebuild -project Ragon.xcodeproj -scheme Ragon -configuration Release -derivedDataPath build/dd ARCHS="arm64 x86_64" ONLY_ACTIVE_ARCH=NO CODE_SIGNING_ALLOWED=NO build -hideShellScriptEnvironment > build/mac.log 2>&1 || { grep -E "error:|error |Undefined|ld: |symbol" build/mac.log | sort -u | head -60; tail -15 build/mac.log; exit 1; }
rm -rf build/RAGON.app build/RAGON-Mac.zip; cp -R build/dd/Build/Products/Release/RAGON.app build/; codesign -f -s - build/RAGON.app; ditto -c -k --keepParent build/RAGON.app build/RAGON-Mac.zip; ls -la build/RAGON-Mac.zip; lipo -info build/RAGON.app/Contents/MacOS/RAGON
