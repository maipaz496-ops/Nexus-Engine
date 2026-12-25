#!/bin/bash
# On an emulator with a software GPU: installs the game, opens it, moves with the joystick, goes to the background and comes back; keeps pictures and the log.
adb install -r royale/android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c; adb shell am start -W -n com.aether.royale/.MainActivity; for i in $(seq 40); do sleep 3; adb logcat -d -s Royale | grep -E " ok | error " && break; done
sleep 15; adb exec-out screencap -p > emu1.png; adb shell input swipe 420 780 420 560 6000; adb exec-out screencap -p > emu2.png
adb shell input keyevent HOME; sleep 4; adb shell am start -n com.aether.royale/.MainActivity; sleep 12; adb exec-out screencap -p > emu3.png
adb logcat -d | grep -E "Royale|FATAL|DEBUG  |libc    " | tail -80 > emu.txt; cat emu.txt; adb shell pidof com.aether.royale && echo "alive at the end" | tee -a emu.txt
