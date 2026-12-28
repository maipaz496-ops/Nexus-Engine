#!/bin/bash
ADB=$(type -P adb); adb(){ timeout 180 "$ADB" "$@"; }; shoot(){ adb exec-out screencap -p > "emu-$1.png"; echo "$(date +%T) $1"; }; P=com.ixa.anime
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell wm size 720x1612; adb shell wm density 280; sleep 3
adb install -r -g android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb push /tmp/lib/videos /tmp/lib/musica /data/local/tmp/ >/dev/null; adb shell "run-as $P mkdir -p files; for d in videos musica; do run-as $P mkdir -p files/\$d; for f in /data/local/tmp/\$d/*; do cat \"\$f\" | run-as $P sh -c \"cat > 'files/\$d/\$(basename \"\$f\")'\"; done; done; run-as $P ls -la files/videos files/musica"
adb logcat -c; adb shell am start -W -n $P/.MainActivity --es prueba musica; sleep 9; shoot 0; adb shell am start -n $P/.MainActivity --es prueba videos; sleep 12; shoot 1
adb shell input tap 200 766; sleep 6; shoot 2; adb shell dumpsys window displays | grep -E "cur=|mCurrentRotation" | head -2
adb shell input tap 806 200; sleep 2; shoot 3; adb shell input tap 1451 63; sleep 3; shoot 4      # controls, voices and subtitles
adb shell input keyevent BACK; sleep 5; shoot 5; adb shell input tap 443 1493; sleep 3; adb shell input tap 300 519; sleep 6; shoot 6      # music
adb shell input keyevent HOME; sleep 6; adb shell cmd statusbar expand-notifications; sleep 3; shoot 7; adb shell cmd statusbar collapse; adb shell am start -n $P/.MainActivity; sleep 4; shoot 8
adb shell input tap 620 1500; sleep 3; shoot 9; adb shell dumpsys gfxinfo $P | head -5 >/dev/null
# the real way in: the folder picker of Android, then the 10 bit chapter from that folder
text(){ for i in 1 2 3 4 5 6; do adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; b=$(adb exec-out cat /sdcard/u.xml | tr '>' '\n' | grep -iE "text=\"$1\"" | head -1 | grep -oE 'bounds="[^"]*"' | grep -oE '[0-9]+' | tr '\n' ' '); if [ -n "$b" ]; then set -- "$1" $b; adb shell input tap $((($2+$4)/2)) $((($3+$5)/2)); echo "tap $1"; return 0; fi; sleep 2; done; echo "no $1"; return 1; }
adb shell mkdir -p /sdcard/Movies/Anime/Beta; for f in /tmp/lib/videos/*; do n=$(basename "$f"); adb push "$f" "/sdcard/Movies/Anime/Beta/Beta de prueba - ${n#*- }" >/dev/null; done
adb shell input tap 100 1493; sleep 3; adb shell input tap 570 115; sleep 3; shoot a; adb shell input tap 300 1102; sleep 6; shoot b
adb exec-out uiautomator dump /dev/tty | tr '>' '\n' | grep -oE 'text="[^"]+"' | tr '\n' ' '; text "Movies" || { adb shell input tap 50 130; sleep 3; shoot b2; text "(Android SDK|sdk).*"; sleep 2; text "Movies"; }; sleep 3; text "Anime"; sleep 3; shoot c; text "use this folder"; sleep 3; text "allow"; sleep 9; shoot d
adb shell input tap 200 766; sleep 8; shoot e; adb shell input tap 806 200; sleep 1; adb shell input tap 1088 360; sleep 9; shoot f; adb shell input keyevent BACK; sleep 3
# servers on this same machine: WebDAV with a wrong key and with the right one, and a store that speaks S3 like Cloudflare R2 (it checks the signature)
adb shell am force-stop $P; adb shell am start -W -n $P/.MainActivity; sleep 5
join(){ adb shell input tap 570 115; sleep 2; adb shell input tap 300 $1; sleep 3; shoot h$2; text "Direcci.n" || return; adb shell input text "$3"; text "Usuario o correo"; adb shell input text "$4"; text "Contrase.a"; adb shell input text "$5"; adb shell input keyevent BACK; sleep 1; text "conectar"; sleep 10; shoot j$2; }
first(){ adb shell input tap 138 $3; sleep 3; shoot $1; adb shell input tap 360 660; sleep 11; adb shell input tap 806 200; sleep 1; shoot $2; adb shell input keyevent BACK; sleep 3; adb shell input keyevent BACK; sleep 2; adb shell am start -n $P/.MainActivity >/dev/null; sleep 2; }      # the newest anime of the list, its first chapter
join 1207 1 10.0.2.2:8088/Animes%sHD prueba equivocada; text "cancelar"; sleep 1; join 1207 2 10.0.2.2:8088/Animes%sHD prueba clave123; first k0 k 1050
join 1126 3 http://s3.10.0.2.2.nip.io:9000/animes ixaprueba malaclave; text "cancelar"; sleep 1; join 1126 4 http://s3.10.0.2.2.nip.io:9000/animes ixaprueba clavelarga123; first l0 l 1300
adb shell am force-stop $P; adb shell am start -W -n $P/.MainActivity; sleep 5; shoot g      # opened again: everything must still be there
adb shell "run-as $P sh -c 'mkdir -p files/red; cp files/videos/*01* \"files/red/Darling in the FranXX - 01.mkv\"'"; adb shell am start -n $P/.MainActivity --es prueba red; sleep 20      # the real AniList and Wikipedia; only the answers are kept, not a picture
adb logcat -d | grep -E " IXA |FATAL|E AndroidRuntime|DEBUG  |VLC" | grep -vE "ro.vendor|avcodec debug|s_glBind" | tail -90 > emu.txt; cat emu.txt; adb shell "run-as $P cat files/ixa/ixa.json" | head -c 3000 | tee emu-json.txt; adb shell run-as $P ls -la files/ixa files/ixa/tapas | tee -a emu.txt; adb shell pidof $P && echo "alive at the end" | tee -a emu.txt
