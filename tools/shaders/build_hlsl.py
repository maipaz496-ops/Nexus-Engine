#!/usr/bin/env python3
"""The shaders of the engine for native DirectX 12: shaders/glsl -> SPIR-V (build_shaders.py) -> HLSL (spirv-cross), one .hlsl file per function in platform/windows/Shaders.

Set n of the sources is register space n and the binding is the register, so the slot numbers of the engine survive. `shaders.txt` tells engine/rhi/d3d12 what each function reads:
  function stage  c<slot> (uniforms)  b<slot> (buffer)  u<slot> (written buffer)  t<slot> (picture)  q<slot> (cube)  s<slot> (sampler)
Windows compiles them with dxc (tools/shaders/dxc.py).   build_hlsl.py [--check]"""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "platform", "windows", "Shaders")
def main():
    tmp = tempfile.mkdtemp(prefix="nxhl_")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "shaders", "build_shaders.py"), "--out", tmp], capture_output=True, text=True)
    if r.returncode: print(r.stdout + r.stderr); return 1
    fn = json.load(open(os.path.join(ROOT, "shaders", "manifest.json")))["functions"]
    files, table, bad = {}, [], 0
    for n, f in sorted(fn.items()):
        c = subprocess.run(["spirv-cross", os.path.join(tmp, n + ".spv"), "--hlsl", "--shader-model", "60", "--hlsl-support-nonzero-basevertex-baseinstance", "--hlsl-basevertex-baseinstance-binding", "15", "9"], capture_output=True, text=True)
        if c.returncode: print("FAILED", n, c.stderr); bad += 1; continue
        t = c.stdout; files[n + ".hlsl"] = "// Made by tools/shaders/build_hlsl.py from %s %s. Do not edit.\n" % (f["source"], " ".join(f["defines"])) + t
        cubes = {int(x) for x in re.findall(r"TextureCube<\w+> \w+ : register\(t(\d+), space2\)", t)}; words = []
        for b in f["bindings"]:
            k = {"uniform_buffer": "c", "storage_buffer": "u" if f["stage"] == "compute" else "b", "sampled_image": "q" if b["binding"] in cubes else "t", "sampler": "s"}[b["type"]]; reg = {"c": "b", "b": "t", "u": "u", "t": "t", "q": "t", "s": "s"}[k]
            if not re.search(r"register\(%s%d, space%d\)" % (reg, b["binding"], b["set"]), t):
                if k == "u" and re.search(r"register\(t%d, space%d\)" % (b["binding"], b["set"]), t): k = "b"
                else: print("note:", n, b, "is not in the HLSL"); continue
            words.append(k + str(b["binding"]))
        table.append(" ".join([n, f["stage"]] + sorted(words, key=lambda w: (w[0], int(w[1:])))))
    shutil.rmtree(tmp)
    if bad: return 1
    files["shaders.txt"] = "\n".join(table) + "\n"
    if "--check" in sys.argv:
        old = [n for n, t in files.items() if not os.path.exists(os.path.join(OUT, n)) or open(os.path.join(OUT, n)).read() != t]
        print("stale: " + ", ".join(old) if old else "OK: %d HLSL files up to date" % len(files)); return 1 if old else 0
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    for n, t in files.items(): open(os.path.join(OUT, n), "w").write(t)
    print("OK: %d HLSL files -> %s" % (len(files), OUT)); return 0
sys.exit(main())
