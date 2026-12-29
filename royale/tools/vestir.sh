#!/bin/bash
# Her as every other phone and the PC get her: assets/models/callejera.glb (pictures of 1024, fewer triangles). The one for iPhone: tools/pack2k.py ella
set -euo pipefail; cd "$(dirname "$0")"; T=${TMPDIR:-/tmp}/vestir; mkdir -p "$T"
python3 ella.py "$T/ella.glb"; python3 esculpe.py "$T/ella.glb" "$T/cuerpo.glb" 0 1024; python3 ropa.py "$T/cuerpo.glb" "$T/vestida.glb" 0 1024; python3 cara.py "$T/vestida.glb" "$T/cabeza.glb" 1024; python3 pelo.py "$T/cabeza.glb" ../assets/models/callejera.glb 1024
