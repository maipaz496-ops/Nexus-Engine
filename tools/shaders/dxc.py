#!/usr/bin/env python3
"""Windows: platform/windows/Shaders/*.hlsl -> <out>/*.dxil with the dxc of the Windows SDK (it signs them).   dxc.py <out>"""
import concurrent.futures as cf, glob, os, shutil, subprocess, sys
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "platform", "windows", "Shaders")); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
found = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\dxc.exe")); dxc = found[-1] if found else shutil.which("dxc")
if not dxc: sys.exit("no dxc")
print(dxc); table = [l.split() for l in open(os.path.join(S, "shaders.txt")) if l.strip()]
def one(w):
    n, st = w[0], w[1]; t = {"vertex": "vs_6_0", "fragment": "ps_6_0", "compute": "cs_6_0"}[st]; r = subprocess.run([dxc, "-nologo", "-T", t, "-E", "main", "-O3", "-Qstrip_debug", "-Qstrip_reflect", "-Fo", os.path.join(out, n + ".dxil"), os.path.join(S, n + ".hlsl")], capture_output=True, text=True); return n, r.returncode, (r.stdout + r.stderr).strip()
bad = 0
with cf.ThreadPoolExecutor() as p:
    for n, c, t in p.map(one, table):
        if c: bad += 1; print("FAILED", n, "\n".join(t.splitlines()[:12]))
shutil.copy(os.path.join(S, "shaders.txt"), out); print(len(table) - bad, "of", len(table), "shaders"); sys.exit(1 if bad else 0)
