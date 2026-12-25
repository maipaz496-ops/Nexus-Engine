#!/bin/bash
# On an emulator with a software GPU (seconds per picture at full size, so the screen is made small): installs the game, opens it, walks with the joystick,
# goes to the background and comes back; keeps pictures and the log.
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell wm size 480x1040; adb shell wm density 200; sleep 3
adb install -r royale/android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c; adb shell am start -W -n com.aether.royale/.MainActivity; for i in $(seq 80); do sleep 3; adb logcat -d -s Royale | grep -E " ok | error " && break; done
sleep 20; adb exec-out screencap -p > emu1.png; adb shell input swipe 130 350 130 270 9000 & sleep 7; adb exec-out screencap -p > emu2.png; wait
adb shell input keyevent HOME; sleep 5; adb exec-out screencap -p > emu3.png; adb shell am start -n com.aether.royale/.MainActivity; sleep 25; adb exec-out screencap -p > emu4.png
adb shell input swipe 850 200 700 200 1500; sleep 5; adb exec-out screencap -p > emu5.png
adb shell input swipe 889 348 889 348 6000 & sleep 4; adb exec-out screencap -p > emu6.png; wait; adb shell input swipe 74 74 74 74 1500; sleep 6; adb exec-out screencap -p > emu7.png      # the attack button, the map
adb logcat -d | grep -E "Royale|FATAL|AndroidRuntime|DEBUG  " | tail -80 > emu.txt; cat emu.txt; adb shell pidof com.aether.royale && echo "alive at the end" | tee -a emu.txt
