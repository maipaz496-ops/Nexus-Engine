#!/usr/bin/env python3
"""compiles shaders/*.comp and writes them as numbers into src/shaders.inc, so that the program is a single file"""
import os, re, subprocess, tempfile, struct
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = []
def text(f): return re.sub(r'#include "(.+?)"', lambda m: text(m.group(1)), open(f'{H}/shaders/{f}').read())
for f in sorted(os.listdir(H + '/shaders')):
    if not f.endswith('.comp'): continue
    t = tempfile.mktemp('.comp'); open(t, 'w').write(text(f)); r = subprocess.run(['glslangValidator', '-V', '--target-env', 'vulkan1.2', '-Os' if 0 else '-g0', t, '-o', t + '.spv'], capture_output=True, text=True)
    if r.returncode: print(f, *[l for l in r.stdout.split('\n') if 'ERROR' in l][:6], sep='\n  '); raise SystemExit(1)
    b = open(t + '.spv', 'rb').read(); w = struct.unpack(f'<{len(b) // 4}I', b); out.append(f'static const uint32_t k_{f[:-5]}[] = {{' + ','.join(map(str, w)) + '};')
open(H + '/src/shaders.inc', 'w').write('\n'.join(out) + '\n'); print(len(out), 'shaders', sum(map(len, out)) // 1024, 'KB')
