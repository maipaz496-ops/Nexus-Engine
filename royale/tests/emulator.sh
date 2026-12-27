#!/bin/bash
# On an emulator with a software GPU (seconds per picture at full size, so the screen is made small): installs the game, opens it, walks with the joystick,
# goes to the background and comes back; keeps pictures and the log.
ADB=$(type -P adb); adb(){ timeout 120 "$ADB" "$@"; }; shoot(){ adb exec-out screencap -p > "$1"; echo "$(date +%T) $1"; }
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell wm size 480x1040; adb shell wm density 200; sleep 3
adb install -r royale/android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c; adb shell am start -W -n com.aether.royale/.MainActivity; sleep 2; shoot emua.png; sleep 5; shoot emub.png; adb shell input tap 520 240; sleep 3; shoot emuc.png; for i in $(seq 80); do sleep 3; adb logcat -d -s Royale | grep -E " ok | error " && break; done
sleep 5; shoot emu0.png; sleep 25; shoot emu9.png; adb shell input swipe 86 90 86 90 1500; sleep 8; shoot emus.png; adb shell input swipe 86 90 86 90 1500; sleep 6      # the way in, the lobby
adb shell input swipe 92 238 92 238 1500; sleep 14; shoot emu1.png; adb shell input swipe 130 350 130 270 9000 & sleep 7; shoot emu2.png; wait      # to the training ground
adb shell input keyevent HOME; sleep 5; shoot emu3.png; adb shell am start -n com.aether.royale/.MainActivity; sleep 25; shoot emu4.png
adb shell input swipe 850 200 700 200 1500; sleep 5; shoot emu5.png
adb shell input swipe 889 348 889 348 6000 & sleep 4; shoot emu6.png; wait; adb shell input swipe 74 74 74 74 1500; sleep 6; shoot emu7.png      # the attack button, the map
adb shell input swipe 520 240 520 240 1500; sleep 6; adb shell input swipe 520 63 520 63 1500; sleep 12; shoot emu8.png      # closes the map, PLAY: the plane
adb logcat -d | grep -E "Royale|FATAL|AndroidRuntime|DEBUG  " | tail -80 > emu.txt; cat emu.txt; adb shell pidof com.aether.royale && echo "alive at the end" | tee -a emu.txt
