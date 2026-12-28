#!/bin/sh
# ver.sh guion [limpio]: runs a list of taps on the preview
cd /home/claude/ixa/preview/prueba; [ "$2" = limpio ] && { mkdir -p /tmp/ixad; find /tmp/ixad -mindepth 1 -delete; cp fondo.jpg avatar.jpg /tmp/ixad; cp avatar.jpg /tmp/ixad/tapa.jpg; }
/tmp/ixaview /tmp/ixaout/ixaapp.so ../../assets /tmp/ixad ./$1 2>&1
