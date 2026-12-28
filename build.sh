#!/bin/sh
# Screens in C# to a shared library, for looking at them on this computer
cd "$(dirname "$0")" && dotnet publish app/ixa.csproj -c Release -p:NuGetAudit=false -r ubuntu.24.04-x64 --source /usr/lib/dotnet/library-packs -o /tmp/ixaout 2>&1 | grep -E "error|warn|->" | sort -u | cut -c1-260 | head -40; ls -la /tmp/ixaout/*.so
