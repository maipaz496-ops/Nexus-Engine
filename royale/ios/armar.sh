#!/bin/bash
# armar.sh phone|sim   On a Mac: the C# rules as a framework, the files, the project and the app -> build/<which>/Loodline.app, and build/LOODLINE.ipa (unsigned) for the phone
set -eo pipefail; cd "$(dirname "$0")"; W=$1; mkdir -p build
if [ "$W" = sim ]; then RID=iossimulator-x64; SDK=iphonesimulator; ARCH=x86_64; else RID=ios-arm64; SDK=iphoneos; ARCH=arm64; fi
dotnet publish ../rules/Rules.csproj -c Release -r $RID -o build/cs-$W | tail -4; F=build/$W-fw/rules.framework; rm -rf $F; mkdir -p $F; cp build/cs-$W/rules.dylib $F/rules; install_name_tool -id @rpath/rules.framework/rules $F/rules; file $F/rules
plutil -create xml1 $F/Info.plist; for k in "CFBundleIdentifier com.aether.loodline.rules" "CFBundleExecutable rules" "CFBundleName rules" "CFBundlePackageType FMWK" "CFBundleShortVersionString 1.0" "CFBundleVersion 1" "MinimumOSVersion 16.0"; do set -- $k; plutil -insert $1 -string "$2" $F/Info.plist; done
[ -d build/royale/textures ] || [ -d build/royale/royale ] || NX_ASTC=1 NX_NO_SPV=1 ../tools/collect.sh "$PWD/build/royale"
I=build/Assets.xcassets/AppIcon.appiconset; mkdir -p $I; sips -s format jpeg -z 1024 1024 ../android/app/src/main/res/drawable/icon.png --out build/i.jpg > /dev/null; sips -s format png build/i.jpg --out $I/icon.png > /dev/null      # an icon may not have transparency
echo '{"images":[{"filename":"icon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > $I/Contents.json; echo '{"info":{"author":"xcode","version":1}}' > build/Assets.xcassets/Contents.json
xcodegen generate -q
xcodebuild -project Loodline.xcodeproj -scheme Loodline -configuration Release -sdk $SDK -derivedDataPath build/dd-$W ARCHS=$ARCH ONLY_ACTIVE_ARCH=NO CODE_SIGNING_ALLOWED=NO build -hideShellScriptEnvironment > build/$W.log 2>&1 || { grep -E "error:|error |Undefined|ld: |symbol" build/$W.log | sort -u | head -60; tail -15 build/$W.log; exit 1; }
A=build/$W/Loodline.app; rm -rf build/$W; mkdir -p build/$W; cp -R "$(find build/dd-$W/Build/Products -name Loodline.app -maxdepth 2)" build/$W/; mkdir -p $A/Frameworks; cp -R $F $A/Frameworks/; ls $A; du -sh $A
if [ "$W" = sim ]; then codesign -f -s - $A/Frameworks/rules.framework; codesign -f -s - $A; else rm -rf build/Payload build/LOODLINE.ipa; mkdir -p build/Payload; cp -R $A build/Payload/; (cd build && zip -qry LOODLINE.ipa Payload); ls -la build/LOODLINE.ipa; fi
