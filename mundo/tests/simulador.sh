#!/bin/bash
# Opens build/sim/Mundo.app on a simulated iPhone and leaves pictures and the log
cd "$(dirname "$0")/../.."; B=com.aether.mundo; U=$(xcrun simctl list devices available | grep -E "iPhone .*Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1
xcrun simctl install $U mundo/ios/build/sim/Mundo.app; xcrun simctl launch --console-pty --terminate-running-process $U $B > sim-log.txt 2>&1 &
for i in 1 2 3 4; do sleep 25; xcrun simctl io $U screenshot sim-$i.png; done
xcrun simctl spawn $U launchctl list | grep -i mundo > sim-vivo.txt && echo "alive at the end" >> sim-vivo.txt || echo "THE APP IS NOT RUNNING" > sim-vivo.txt; tail -c 40000 sim-log.txt > s.txt; mv s.txt sim-log.txt; cat sim-vivo.txt; tail -30 sim-log.txt
sleep 6; for f in ~/Library/Logs/DiagnosticReports/Mundo*; do [ -f "$f" ] && head -c 60000 "$f" > "sim-crash.txt"; done; true
