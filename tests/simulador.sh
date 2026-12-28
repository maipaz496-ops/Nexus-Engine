#!/bin/bash
bash tests/videos.sh /tmp/lib; U=$(xcrun simctl list devices available | grep -E "iPhone .*Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1; P=com.ixa.anime
xcrun simctl install $U ios/build/sim/IXAAnime.app; D=$(xcrun simctl get_app_container $U $P data); mkdir -p "$D/Documents/videos" "$D/Documents/Serie de prueba zeta"; cp /tmp/lib/videos/* "$D/Documents/videos/"; cp /tmp/lib/musica/* "$D/Documents/Serie de prueba zeta/"
shot(){ xcrun simctl io $U screenshot sim-$1.png > /dev/null 2>&1; echo "$(date +%T) $1"; }
G="wait 14;down 100 418;up 100 418;wait 16;down 460 200;up 460 200;wait 14;back;wait 8;down 255 832;up 255 832;wait 8;down 100 400;up 100 400;wait 12;down 350 832;up 350 832;wait 60"
xcrun simctl launch --console-pty --terminate-running-process $U $P -guion "$G" > sim-log.txt 2>&1 & L=$!; for i in $(seq 1 22); do sleep 4; shot $(printf %02d $i); done; kill $L; grep -vE "vlc|VLC" sim-log.txt | tail -40; for f in ~/Library/Logs/DiagnosticReports/IXA*; do [ -f "$f" ] && head -c 60000 "$f" > sim-crash.txt; done; true
