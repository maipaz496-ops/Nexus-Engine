#!/usr/bin/env bash
# Arma el motor de PC (C++20).  ./armar.sh [linux|windows|calle] [carpeta]
# Las reglas en C# 14 (juego.dll) las arma GitHub: .github/workflows/pc.yml
set -e; cd "$(dirname "$0")"; OUT=${2:-armado}; mkdir -p "$OUT"
W="-std=c++20 -O2 -Wall -Wextra -Wno-missing-field-initializers -Wno-misleading-indentation"
case "${1:-windows}" in
  linux)   python3 tools/shaders.py; g++ $W src/{gpu,renderer,hud,juego,shot}.cpp -ldl -o "$OUT/shot" ;;
  windows) python3 tools/shaders.py; rm -rf "$OUT/inc"; mkdir -p "$OUT/inc"; cp -r /usr/include/vulkan /usr/include/vk_video "$OUT/inc/"
           x86_64-w64-mingw32-g++ $W -Wno-cast-function-type -Wno-unused-value -isystem "$OUT/inc" -mwindows -static -o "$OUT/BLOODLINE2099.exe" src/{gpu,renderer,hud,juego,main_win}.cpp -luser32 -lgdi32 -lshell32 ;;
  calle)   python3 tools/calle.py "$OUT/calle.nxs" ;;
esac
