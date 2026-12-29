#!/bin/bash
# Opens build/sim/Ragon.app on a simulated iPhone, lets it make three projects by itself (-prueba) and leaves pictures and the log
cd "$(dirname "$0")/../.."; B=com.aether.ragon; U=$(xcrun simctl list devices available | grep -E "iPhone .*Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1
xcrun simctl install $U studio/ios/build/sim/Ragon.app; xcrun simctl launch --terminate-running-process $U $B; sleep 25; xcrun simctl io $U screenshot sim-0.png
xcrun simctl launch --console-pty --terminate-running-process $U $B -prueba 1 > sim-log.txt 2>&1 &
for i in 1 2 3 4 5 6 7 8; do sleep 25; xcrun simctl io $U screenshot sim-$i.png; done
xcrun simctl spawn $U launchctl list | grep -i ragon > sim-vivo.txt && echo "alive at the end" >> sim-vivo.txt || echo "THE APP IS NOT RUNNING" > sim-vivo.txt; tail -c 40000 sim-log.txt > s.txt; mv s.txt sim-log.txt; cat sim-vivo.txt; tail -30 sim-log.txt
sleep 6; for f in ~/Library/Logs/DiagnosticReports/Ragon*; do [ -f "$f" ] && head -c 60000 "$f" > "sim-crash.txt"; done; true
