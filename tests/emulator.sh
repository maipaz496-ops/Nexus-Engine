#!/bin/bash
ADB=$(type -P adb); adb(){ timeout 180 "$ADB" "$@"; }; shoot(){ adb exec-out screencap -p > "emu-$1.png"; echo "$(date +%T) $1"; }; P=com.ixa.anime
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell wm size 720x1612; adb shell wm density 280; sleep 3
adb install -r -g android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb push /tmp/lib/videos /tmp/lib/musica /data/local/tmp/ >/dev/null; adb shell "run-as $P mkdir -p files; for d in videos musica; do run-as $P mkdir -p files/\$d; for f in /data/local/tmp/\$d/*; do cat \"\$f\" | run-as $P sh -c \"cat > 'files/\$d/\$(basename \"\$f\")'\"; done; done; run-as $P ls -la files/videos files/musica"
adb logcat -c; adb shell am start -W -n $P/.MainActivity --es prueba musica; sleep 9; shoot 0; adb shell am start -n $P/.MainActivity --es prueba videos; sleep 12; shoot 1
adb shell input tap 200 741; sleep 6; shoot 2; adb shell dumpsys window displays | grep -E "cur=|mCurrentRotation" | head -2
adb shell input tap 806 200; sleep 2; shoot 3; adb shell input tap 1451 63; sleep 3; shoot 4      # controls, voices and subtitles
adb shell input keyevent BACK; sleep 5; shoot 5; adb shell input tap 443 1493; sleep 3; adb shell input tap 300 519; sleep 6; shoot 6      # music
adb shell input keyevent HOME; sleep 6; adb shell cmd statusbar expand-notifications; sleep 3; shoot 7; adb shell cmd statusbar collapse; adb shell am start -n $P/.MainActivity; sleep 4; shoot 8
adb shell input tap 620 1500; sleep 3; shoot 9; adb shell dumpsys gfxinfo $P | head -5 >/dev/null
adb shell "run-as $P sh -c 'mkdir -p files/red; cp files/videos/*01* \"files/red/Darling in the FranXX - 01.mkv\"'"; adb shell am start -n $P/.MainActivity --es prueba red; sleep 20      # the real AniList and Wikipedia; only the answers are kept, not a picture
adb logcat -d | grep -E " IXA |FATAL|AndroidRuntime|DEBUG  |VLC" | grep -vE "ro.vendor|avcodec debug" | tail -90 > emu.txt; cat emu.txt; adb shell "run-as $P cat files/ixa/ixa.json" | head -c 3000 | tee emu-json.txt; adb shell run-as $P ls -la files/ixa files/ixa/tapas | tee -a emu.txt; adb shell pidof $P && echo "alive at the end" | tee -a emu.txt
