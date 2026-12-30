#!/bin/bash
# Opens build/sim/Ragon.app on a simulated iPhone, lets it make three projects by itself (-prueba) and leaves pictures and the log
cd "$(dirname "$0")/../.."; B=com.aether.ragon; U=$(xcrun simctl list devices available | grep -E "iPhone .*Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1
xcrun simctl install $U studio/ios/build/sim/Ragon.app; xcrun simctl launch --terminate-running-process $U $B; sleep 25; xcrun simctl io $U screenshot sim-0.png
xcrun simctl launch --console-pty --terminate-running-process $U $B -prueba 1 > sim-log.txt 2>&1 &
for i in 1 2 3 4 5 6 7 8 9 10; do sleep 25; xcrun simctl io $U screenshot sim-$i.png; done
J=build-juego; rm -rf $J; mkdir -p $J; cp -R studio/ios/build/sim/Ragon.app $J/; rm -rf $J/Ragon.app/datos/{materiales,plantillas,textures}; (python3 -m venv /tmp/v && /tmp/v/bin/pip -q install numpy pillow shapely mapbox_earcut && /tmp/v/bin/python studio/ejemplos/mendoza/ciudad.py $J/Ragon.app/datos/juego --lado 1024 --modelos studio/ejemplos/mendoza/modelos) > sim-mendoza.txt 2>&1 || cp -R studio/tests/juego $J/Ragon.app/datos/juego; codesign -f -s - $J/Ragon.app      # the same program with a game inside: it has to open playing
xcrun simctl spawn $U launchctl list | grep -i ragon > sim-vivo.txt && echo "alive at the end" >> sim-vivo.txt || echo "THE APP IS NOT RUNNING" > sim-vivo.txt; tail -c 40000 sim-log.txt > s.txt; mv s.txt sim-log.txt; cat sim-vivo.txt; tail -30 sim-log.txt
xcrun simctl terminate $U $B; xcrun simctl install $U $J/Ragon.app; xcrun simctl launch --console-pty --terminate-running-process $U $B > sim-juego.txt 2>&1 & sleep 12; xcrun simctl io $U screenshot sim-juego0.png; for i in 1 2 3; do sleep 50; xcrun simctl io $U screenshot sim-juego$i.png; done; xcrun simctl spawn $U launchctl list | grep -i ragon >> sim-juego.txt
sleep 6; for f in ~/Library/Logs/DiagnosticReports/Ragon*; do [ -f "$f" ] && head -c 60000 "$f" > "sim-crash.txt"; done; true
