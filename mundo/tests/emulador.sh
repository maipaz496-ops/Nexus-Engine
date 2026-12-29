#!/bin/bash
# On an emulator with a software GPU: installs, opens, walks, opens the map, leaves and comes back; pictures and the log.
ADB=$(type -P adb); adb(){ timeout 120 "$ADB" "$@"; }; shoot(){ adb exec-out screencap -p > "$1"; echo "$(date +%T) $1"; }
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell wm size 480x1040; adb shell wm density 200; sleep 3
adb install -r mundo/android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c; adb shell am start -W -n com.aether.mundo/.MainActivity; sleep 3; shoot emu0.png; for i in $(seq 60); do sleep 3; adb logcat -d -s Mundo | grep -E " ok | error |ok " && break; done
sleep 25; shoot emu1.png; adb shell input swipe 130 350 130 250 12000 & sleep 9; shoot emu2.png; wait; adb shell input swipe 75 70 75 70 900; sleep 8; shoot emu3.png; adb shell input swipe 900 440 900 440 900; sleep 6
adb shell input keyevent HOME; sleep 5; adb shell am start -n com.aether.mundo/.MainActivity; sleep 20; shoot emu4.png; adb shell input swipe 850 200 650 200 1500; sleep 6; shoot emu5.png
adb logcat -d | grep -E "Mundo|FATAL|AndroidRuntime|DEBUG  " | tail -60 > emu.txt; adb shell pidof com.aether.mundo && echo "alive at the end" >> emu.txt; cat emu.txt
