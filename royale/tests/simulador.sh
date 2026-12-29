#!/bin/bash
# Opens build/sim/Loodline.app on a simulated iPhone and leaves pictures and the log
cd "$(dirname "$0")/../.."; B=com.aether.loodline; xcrun simctl list devices available | grep -E "iPhone .*(Pro|Pro Max) " | tail -4; U=$(xcrun simctl list devices available | grep -E "iPhone .*Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1
xcrun simctl install $U royale/ios/build/sim/Loodline.app; (xcrun simctl io $U recordVideo --codec h264 -f sim-inicio.mov & R=$!; sleep 45; kill -INT $R; wait $R) & sleep 4; xcrun simctl launch --console-pty --terminate-running-process $U $B -fps 1 > sim-log.txt 2>&1 &
for i in 1; do sleep 1; done; for i in 1 2 3 4 5 6 7; do sleep 25; xcrun simctl io $U screenshot sim-$i.png; done
xcrun simctl spawn $U launchctl list | grep -i loodline > sim-vivo.txt && echo "alive at the end" >> sim-vivo.txt || echo "THE APP IS NOT RUNNING" > sim-vivo.txt; tail -c 60000 sim-log.txt > s.txt; mv s.txt sim-log.txt; cat sim-vivo.txt; tail -40 sim-log.txt
sleep 8; for f in ~/Library/Logs/DiagnosticReports/Loodline*; do [ -f "$f" ] && head -c 60000 "$f" > "sim-crash.txt"; done; true
