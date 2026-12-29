#!/usr/bin/env python3
"""The templates that turn a project into a game: studio/plantillas/iphone.zip from an IPA of RAGON and windows.zip from its Windows folder and juego.exe.
plantillas.py --ipa RAGON.ipa   |   plantillas.py --windows <folder with juego.exe and datos/shaders>"""
import os, plistlib, sys, zipfile
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D = R + "/studio/plantillas"; COMMON = [("studio/fuentes/" + f, "datos/fuentes/" + f) for f in ("Inter-Medium.otf", "Inter-SemiBold.otf", "Inter-licencia.txt", "iconos.ttf")] + [("assets/models/park/nubes.png", "datos/nubes.png")]
def put(z, name, data, packed=True): i = zipfile.ZipInfo("App/" + name, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED if packed else zipfile.ZIP_STORED; z.writestr(i, data, compresslevel=9 if packed else None)
def common(z):
    for a, b in COMMON: put(z, b, open(os.path.join(R, a), "rb").read())
os.makedirs(D, exist_ok=True); k, src = sys.argv[1:3]
if k == "--ipa":
    q = zipfile.ZipFile(src); app = next(n for n in q.namelist() if n.endswith(".app/Info.plist"))[:-len("Info.plist")]; p = plistlib.loads(q.read(app + "Info.plist")); exe = p["CFBundleExecutable"]
    for g in ("CFBundleIconName", "UIFileSharingEnabled", "LSSupportsOpeningDocumentsInPlace", "CFBundleIcons", "CFBundleIcons~ipad"): p.pop(g, None)
    icons = {"CFBundlePrimaryIcon": {"CFBundleIconFiles": ["icono29x29", "icono40x40", "icono60x60", "icono76x76", "icono83.5x83.5"], "UIPrerenderedIcon": False}}
    p.update(CFBundleExecutable="Juego", CFBundleName="@NOMBRE@", CFBundleDisplayName="@NOMBRE@", CFBundleIdentifier="@ID@", CFBundleShortVersionString="@VERSION@", CFBundleVersion="@VERSION@", LSApplicationCategoryType="public.app-category.games", CFBundleIcons=icons); p["CFBundleIcons~ipad"] = icons
    with zipfile.ZipFile(D + "/iphone.zip", "w") as z:
        put(z, "Info.plist", plistlib.dumps(p, fmt=plistlib.FMT_XML), False); put(z, "Juego", q.read(app + exe)); put(z, "PkgInfo", b"APPL????"); put(z, "default.metallib", q.read(app + "default.metallib")); common(z); put(z, "datos/shaders/manifest.json", q.read(app + "datos/shaders/manifest.json"))
else:
    with zipfile.ZipFile(D + "/windows.zip", "w") as z:
        put(z, "juego.exe", open(src + "/juego.exe", "rb").read(), False); common(z)
        for f in sorted(os.listdir(src + "/datos/shaders")): put(z, "datos/shaders/" + f, open(src + "/datos/shaders/" + f, "rb").read())
print({f: os.path.getsize(D + "/" + f) for f in os.listdir(D)})
