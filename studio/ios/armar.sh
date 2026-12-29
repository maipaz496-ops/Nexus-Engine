#!/bin/bash
# armar.sh phone|sim   On a Mac: the files, the project and the app -> build/<which>/Ragon.app, and build/RAGON.ipa (unsigned) for the phone
set -eo pipefail; cd "$(dirname "$0")"; W=$1; mkdir -p build; if [ "$W" = sim ]; then SDK=iphonesimulator; ARCH=x86_64; else SDK=iphoneos; ARCH=arm64; fi
[ -d build/datos/fuentes ] || NX_NO_SPV=1 bash ../tools/reunir.sh "$PWD/build/datos"
I=build/Assets.xcassets/AppIcon.appiconset; mkdir -p $I; sips -s format jpeg -z 1024 1024 ../arte/icono.png --out build/i.jpg > /dev/null; sips -s format png build/i.jpg --out $I/icon.png > /dev/null      # an icon may not have transparency
echo '{"images":[{"filename":"icon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > $I/Contents.json; echo '{"info":{"author":"xcode","version":1}}' > build/Assets.xcassets/Contents.json
xcodegen generate -q
xcodebuild -project Ragon.xcodeproj -scheme Ragon -configuration Release -sdk $SDK -derivedDataPath build/dd-$W ARCHS=$ARCH ONLY_ACTIVE_ARCH=NO CODE_SIGNING_ALLOWED=NO build -hideShellScriptEnvironment > build/$W.log 2>&1 || { grep -E "error:|error |Undefined|ld: |symbol" build/$W.log | sort -u | head -60; tail -15 build/$W.log; exit 1; }
A=build/$W/Ragon.app; rm -rf build/$W; mkdir -p build/$W; cp -R "$(find build/dd-$W/Build/Products -name Ragon.app -maxdepth 2)" build/$W/; ls $A; du -sh $A
if [ "$W" = sim ]; then codesign -f -s - $A; else rm -rf build/Payload build/RAGON.ipa; mkdir -p build/Payload; cp -R $A build/Payload/; (cd build && zip -qry RAGON.ipa Payload); python3 ../tools/plantillas.py --ipa "$PWD/build/RAGON.ipa"; cp ../plantillas/iphone.zip build/Payload/Ragon.app/datos/plantillas/; rm build/RAGON.ipa; (cd build && zip -qry RAGON.ipa Payload); ls -la build/RAGON.ipa; fi
