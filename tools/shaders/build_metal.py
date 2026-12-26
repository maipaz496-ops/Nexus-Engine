#!/usr/bin/env python3
"""The shaders of the engine for native Metal: shaders/glsl -> SPIR-V (build_shaders.py) -> Metal language (spirv-cross), one .metal file per function in platform/ios/Shaders.

The slot numbers survive untouched: binding n of set 0 / 1 is buffer n of the vertex / fragment stage, set 2 textures, set 3 samplers (shaders/glsl/README.md), which is what
platform/ios/App/MetalDevice.mm binds. Run it after any change in shaders/glsl; Xcode compiles the result into the library of the app.   build_metal.py [--check]"""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "platform", "ios", "Shaders")
def main():
    tmp = tempfile.mkdtemp(prefix="nxmtl_")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "shaders", "build_shaders.py"), "--out", tmp], capture_output=True, text=True)
    if r.returncode: print(r.stdout + r.stderr); return 1
    fn = json.load(open(os.path.join(ROOT, "shaders", "manifest.json")))["functions"]
    files, bad = {}, 0
    for n, f in sorted(fn.items()):
        st = {"vertex": "vert", "fragment": "frag", "compute": "comp"}[f["stage"]]
        c = subprocess.run(["spirv-cross", os.path.join(tmp, n + ".spv"), "--msl", "--msl-version", "20300", "--msl-decoration-binding", "--rename-entry-point", "main", n, st], capture_output=True, text=True)
        if c.returncode: print("FAILED", n, c.stderr); bad += 1; continue
        files[n + ".metal"] = "// Made by tools/shaders/build_metal.py from %s %s. Do not edit.\n" % (f["source"], " ".join(f["defines"])) + c.stdout
    shutil.rmtree(tmp)
    if bad: return 1
    if "--check" in sys.argv:
        old = [n for n, t in files.items() if not os.path.exists(os.path.join(OUT, n)) or open(os.path.join(OUT, n)).read() != t]
        print("stale: " + ", ".join(old) if old else "OK: %d Metal shaders up to date" % len(files)); return 1 if old else 0
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    for n, t in files.items(): open(os.path.join(OUT, n), "w").write(t)
    print("OK: %d Metal shaders -> %s" % (len(files), OUT)); return 0
sys.exit(main())
