#!/usr/bin/env python3
"""Original models of Nexus Park, written as loading zones (park_zonas.py): park_comun.glb (streets), zona_a..p.glb (buildings), zona_*_arboles.glb (three tree species and the street lamp), zona_*_lejos.glb (each zone seen from afar);
plus the walk-in storeys, lift and doors of park_centro.py and park_layout.json (what is solid, where the lamps are, the zones).
Meshes called <name>_LOD1.. are the coarser levels of <name> (AssetManager builds the LOD group); <name>_NOLOD is never simplified.
usage: gen_park_models.py <texture dir> <out dir>"""
import sys, os, json, math, struct, subprocess, tempfile, ctypes
import numpy as np, cv2
T, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
V = lambda *a: np.array(a, np.float64)
def unit(v): return v / max(1e-9, float(np.linalg.norm(v)))

# ---------------------------------------------------------------- mesh + GLB
SIZE = dict(asphalt=4, paint=4, pavers=3.2, tactile=.4, concrete=3, brick=1.2, wood=1.6, int_wood=2.4, int_stone=2.4, soil=2, gravel=2, lobby=4)
class Mesh:
    def __init__(s): s.m = {}
    def part(s, mat): return s.m.setdefault(mat, dict(p=[], n=[], t=[], u=[], i=[]))
    def quad(s, mat, P, N, U, UV):
        """P: 4 corners in order; N: outward normal (or 4 normals); U: tangent; UV: 4 pairs"""
        q = s.part(mat); b = len(q['p']); N4 = np.asarray(N, float); face = N4 if N4.ndim == 1 else N4.mean(0)
        flip = np.dot(np.cross(P[1] - P[0], P[2] - P[0]), face) < 0
        for k in range(4): q['p'].append(P[k]); q['n'].append(N4 if N4.ndim == 1 else N4[k]); q['t'].append((*U, 1.0)); q['u'].append(UV[k])
        q['i'] += [b, b + 2, b + 1, b, b + 3, b + 2] if flip else [b, b + 1, b + 2, b, b + 2, b + 3]
    def rect(s, mat, o, U, W, N, size=None, uv0=(0, 0)):
        """rectangle o, o+U, o+U+W, o+W with W pointing 'up' in the texture; world-anchored UVs"""
        k = size or SIZE.get(mat.split('.')[0], 2); lu, lw = np.linalg.norm(U), np.linalg.norm(W); u, w = U / lu, W / lw
        a, b = (np.dot(o, u) / k, -np.dot(o, w) / k) if uv0 == (0, 0) else uv0; a -= math.floor(a); b -= math.floor(b)
        s.quad(mat, [o, o + U, o + U + W, o + W], N, u, [(a, b), (a + lu / k, b), (a + lu / k, b - lw / k), (a, b - lw / k)])
    def box(s, mat, a, b, faces='xXzZY', top=None):
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); d = b - a; X, Y, Z = V(d[0], 0, 0), V(0, d[1], 0), V(0, 0, d[2])
        if 'z' in faces: s.rect(mat, V(b[0], a[1], a[2]), -X, Y, V(0, 0, -1))
        if 'Z' in faces: s.rect(mat, V(a[0], a[1], b[2]), X, Y, V(0, 0, 1))
        if 'x' in faces: s.rect(mat, V(a[0], a[1], a[2]), Z, Y, V(-1, 0, 0))
        if 'X' in faces: s.rect(mat, V(b[0], a[1], b[2]), -Z, Y, V(1, 0, 0))
        if 'Y' in faces: s.rect(top or mat, V(a[0], b[1], b[2]), X, -Z, V(0, 1, 0))
        if 'y' in faces: s.rect(mat, V(a[0], a[1], a[2]), X, Z, V(0, -1, 0))
    def tris(s): return sum(len(q['i']) // 3 for q in s.m.values())
def glb(path, mats, meshes, nodes):
    """mats: name -> dict(base, tex, normal, emis, emisTex, rough, metal, mask); meshes: name -> Mesh (material order = mats order); nodes: (name, mesh, pos, yaw, scale)"""
    buf = bytearray(); views, acc, imgs, texs, iof = [], [], [], [], {}
    def view(b, target=None):
        while len(buf) % 4: buf.append(0)
        views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b), **({'target': target} if target else {})}); buf.extend(b); return len(views) - 1
    def image(f):
        if f not in iof: iof[f] = len(texs); imgs.append({'bufferView': view(open(f if os.path.isabs(f) else f'{T}/{f}', 'rb').read()), 'mimeType': 'image/png' if f.endswith('png') else 'image/jpeg', 'name': os.path.basename(f)}); texs.append({'source': len(imgs) - 1})
        return {'index': iof[f]}
    J = {'asset': {'version': '2.0', 'generator': 'tools/gen_park_models.py'}, 'extensionsUsed': ['KHR_materials_emissive_strength', 'KHR_materials_unlit', 'KHR_materials_ior', 'KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'materials': [], 'meshes': [], 'nodes': [], 'scenes': [{'nodes': []}], 'scene': 0}
    lin = lambda c: [round((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4), 5) for x in c]; order = list(mats)
    for k, m in mats.items():
        g = {'name': k, 'pbrMetallicRoughness': {'baseColorFactor': lin(m.get('base', (1, 1, 1))) + [1], 'roughnessFactor': m.get('rough', .9), 'metallicFactor': m.get('metal', 0)}}
        if 'tex' in m: g['pbrMetallicRoughness']['baseColorTexture'] = image(m['tex'])
        if 'normal' in m: g['normalTexture'] = {**image(m['normal']), 'scale': m.get('nscale', 1)}
        if 'emis' in m: g['emissiveFactor'] = lin(m['emis']); g['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': m.get('power', 1)}}
        if 'emisTex' in m: g['emissiveTexture'] = image(m['emisTex'])
        if m.get('unlit'): g['extensions'] = {'KHR_materials_unlit': {}}
        if 'alpha' in m: g['alphaMode'] = 'BLEND'; g['pbrMetallicRoughness']['baseColorFactor'][3] = m['alpha']
        if 'ior' in m: g.setdefault('extensions', {})['KHR_materials_ior'] = {'ior': m['ior']}
        if m.get('mask'): g['alphaMode'] = 'MASK'; g['alphaCutoff'] = .42
        J['materials'].append(g)
    ids = {}
    def accessor(a, typ, target, ct=5126, mm=False):
        d = {'bufferView': view(a.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': typ}
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    for name, me in meshes.items():
        pr = []
        for k in order:
            if k not in me.m: continue
            q = me.m[k]; f = lambda x: np.asarray(x, np.float32); nn = f(q['n']); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            if k == 'interior':   # many small faces: bytes for normals and tints, 16 bit for atlas coordinates (KHR_mesh_quantization)
                b8 = lambda a, w: np.concatenate([np.round(np.clip(f(a), -1, 1) * 127), np.zeros((len(a), w), np.float32)], 1).astype(np.int8) if w else np.round(np.clip(f(a), -1, 1) * 127).astype(np.int8); li = np.round(np.clip(f(q.get('l') or [(0., 0.)] * len(q['p'])) / 2., 0, 1) * 65535).astype(np.uint16); acc_n = len(acc)
                def qa(a, typ, ct): acc.append({'bufferView': view(a.tobytes(), 34962), 'componentType': ct, 'normalized': True, 'count': len(a), 'type': typ}); return len(acc) - 1
                def strided(a, typ, ct, st): i = qa(a, typ, ct); views[acc[i]['bufferView']]['byteStride'] = st; return i
                pr.append({'attributes': {'POSITION': accessor(f(q['p']), 'VEC3', 34962, mm=True), 'NORMAL': strided(b8(nn, 1), 'VEC3', 5120, 4), 'TANGENT': strided(b8(np.sqrt(np.clip(f(q['t']), 0, 1)), 0), 'VEC4', 5120, 4), 'TEXCOORD_0': strided(np.round(np.clip(f(q['u']), 0, 1) * 65535).astype(np.uint16), 'VEC2', 5123, 4), 'TEXCOORD_1': strided(li, 'VEC2', 5123, 4)}, 'indices': accessor(np.asarray(q['i'], np.uint32 if len(q['p']) > 65535 else np.uint16), 'SCALAR', 34963, 5125 if len(q['p']) > 65535 else 5123), 'material': order.index(k)}); continue
            pr.append({'attributes': {'POSITION': accessor(f(q['p']), 'VEC3', 34962, mm=True), 'NORMAL': accessor(nn, 'VEC3', 34962), 'TANGENT': accessor(f(q['t']), 'VEC4', 34962), 'TEXCOORD_0': accessor(f(q['u']), 'VEC2', 34962), **({'TEXCOORD_1': accessor(f(q['l'] + [(0., 0.)] * (len(q['p']) - len(q['l']))), 'VEC2', 34962)} if q.get('l') else {})},
                       'indices': accessor(np.asarray(q['i'], np.uint32), 'SCALAR', 34963, 5125), 'material': order.index(k)})
        ids[name] = len(J['meshes']); J['meshes'].append({'name': name, 'primitives': pr})
    for (name, me, pos, yaw, sc) in nodes:
        d = {'name': name, 'mesh': ids[me]}
        if any(pos): d['translation'] = [round(float(x), 4) for x in pos]
        if yaw: d['rotation'] = [0, round(math.sin(yaw / 2), 6), 0, round(math.cos(yaw / 2), 6)]
        if sc != 1: d['scale'] = [round(sc, 4)] * 3
        J['scenes'][0]['nodes'].append(len(J['nodes'])); J['nodes'].append(d)
    while len(buf) % 4: buf.append(0)
    J.update(buffers=[{'byteLength': len(buf)}], bufferViews=views, accessors=acc, images=imgs, textures=texs); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as fo: fo.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf)
    print(f"{os.path.basename(path)}: {os.path.getsize(path)/1e6:.1f} MB", {k: m.tris() for k, m in meshes.items()})

# ================================================================ STREETS: one surface cut into pieces (asphalt, paint, covers), so nothing is stacked and nothing flickers
def tiling(mesh, y, x0, x1, z0, z1, base, rects, swap=False):
    """rects: (x0,x1,z0,z1,material); later ones win. Pieces of one material are merged along x, then along z."""
    xs = sorted({x0, x1, *[min(max(v, x0), x1) for r in rects for v in r[:2]]}); zs = sorted({z0, z1, *[min(max(v, z0), z1) for r in rects for v in r[2:4]]}); rows = []
    for a, b in zip(zs, zs[1:]):
        c = (a + b) / 2; act = [r for r in rects if r[2] < c < r[3]]; run = []
        for u, v in zip(xs, xs[1:]):
            m = base; g = (u + v) / 2
            for r in act:
                if r[0] < g < r[1]: m = r[4]
            if run and run[-1][2] == m: run[-1][1] = v
            else: run.append([u, v, m])
        run = [tuple(r) for r in run]
        if rows and rows[-1][2] == run: rows[-1][1] = b
        else: rows.append([a, b, run])
    for a, b, run in rows:
        for u, v, m in run:
            if m == 'hole': continue
            if m == 'manhole': mesh.rect(m, V(u, y, b), V(v - u, 0, 0), V(0, 0, a - b), V(0, 1, 0), size=v - u, uv0=(1e-6, 1e-6)); continue
            mesh.rect(m, V(u, y, b), V(v - u, 0, 0), V(0, 0, a - b), V(0, 1, 0))
A, B, WA, WB, M = 190., 210., 185., 215., 400.
def along(rects, vertical): return [(r[2], r[3], r[0], r[1], r[4]) for r in rects] if vertical else rects
def arm(lo, hi, near_hi):
    """markings of one street arm running along x from lo to hi; the crossing is next to hi when near_hi"""
    R = []; e = hi if near_hi else lo; s = -1 if near_hi else 1
    seg = lambda a, b: (min(a, b), max(a, b))
    zs = np.arange(190.75, 209.4, 1.12)
    for z in zs: R.append((*seg(e + s * .9, e + s * 4.3), z, z + .56, 'paint'))                                     # zebra crossing
    side = (190.6, 199.7) if near_hi else (200.3, 209.4); R.append((*seg(e + s * 5.5, e + s * 6.0), *side, 'paint'))            # stop line, on the side that arrives
    a, b = seg(e + s * 7.0, lo if near_hi else hi)
    R += [(a, b, 199.72, 199.86, 'yellow'), (a, b, 200.14, 200.28, 'yellow')]                                              # double centre line
    for z in (195., 205.):
        x = a + 1
        while x + 3 < b: R.append((x, x + 3., z - .07, z + .07, 'paint')); x += 9.
    R += [(a, b, 190.42, 190.54, 'paint'), (a, b, 209.46, 209.58, 'paint')]
    for k, x in enumerate(np.arange(lo + 22, hi - 15, 47.)): R.append((x, x + .8, 193.1 if k % 2 else 206.2, 193.9 if k % 2 else 207.0, 'manhole'))
    return R
def chunks(lo, hi):   # 40 m pieces centred on the lamps: an object is lit by a handful of lights only
    e = [lo] + [v for v in np.arange(0., 401., 40.) if lo + 12 < v < hi - 12] + [hi]; return list(zip(e, e[1:]))
streets = {}
for nm, lo, hi, nh, vert in (('CalleO', 0, A, True, False), ('CalleE', B, M, False, False), ('CalleN', 0, A, True, True), ('CalleS', B, M, False, True)):
    R = along(arm(lo, hi, nh), vert)
    for k, (p, q) in enumerate(chunks(lo, hi)): me = Mesh(); tiling(me, 0, *((A, B, p, q) if vert else (p, q, A, B)), 'asphalt', R); streets[f'{nm}{k}_NOLOD'] = me
me = streets['Cruce_NOLOD'] = Mesh(); tiling(me, 0, A, B, A, B, 'asphalt', [(199.6, 200.4, 199.6, 200.4, 'manhole')])
# sidewalks: eight strips of 5 m with granite kerb, tactile band and tree pits; the four corners are part of the x strips
K = .12; pits = []
GAPS = {(False, True, A): 100., (False, True, B): 100., (True, True, A): 100., (True, False, A): 300.}; WALKS = []   # where the newer streets come out: (vertical, first half, kerb side) -> middle of a 10 m opening
def walk(nm, lo, hi, inner, outer, vert, corner):
    """strip along x between inner (kerb side) and outer; corner: end that touches the crossing"""
    s = 1 if outer > inner else -1; R = []; seg = lambda a, b: (min(a, b), max(a, b))
    R.append((lo, hi, *seg(inner, inner + s * .32), 'kerb')); R.append((lo, hi, *seg(inner + s * .32, inner + s * .72), 'band')); R.append((lo, hi, *seg(outer - s * .4, outer), 'band'))
    x = 30.
    while x < 400:
        if lo + 7 < x < hi - 7 and abs(x - 200) > 24:
            z0, z1 = seg(inner + s * 1.0, inner + s * 2.6); R += [(x - .92, x + .92, z0 - .12, z1 + .12, 'band'), (x - .8, x + .8, z0, z1, 'soil')]; pits.append((x, inner + s * 1.8, vert))
        x += 20.
    if vert is False: R.append((*((hi - .75, hi - .35) if corner == 'hi' else (lo + .35, lo + .75)), *seg(inner + s * .72, outer - s * .4), 'tactile'))
    g = GAPS.get((vert, corner == 'hi', inner)); full = (lo, hi)
    if g: R += [(g - 5, g + 5, *seg(inner, outer), 'hole')] + [(*e, *seg(inner + s * .32, outer), 'kerb') for e in ((g - 5.3, g - 5), (g + 5, g + 5.3))]
    for u, v in ((lo, g - 5), (g + 5, hi)) if g else ((lo, hi),): WALKS.append([*seg(inner, outer), u, v] if vert else [u, v, *seg(inner, outer)])
    R2 = along(R, vert)
    def side(p, q, n):
        i = 2 if vert else 0; p, q = V(*p), V(*q)
        if g and abs(n[2 - i]) > .5:                                                                                            # a long kerb: leave the opening free
            for u, v in ((p[i], min(q[i], g - 5)), (max(p[i], g + 5), q[i])):
                if v > u + .01: a, b = p.copy(), q.copy(); a[i], b[i] = u, v; me.rect('kerb', a, b - a, V(0, .20, 0), V(*n))
        else: me.rect('kerb', p, q - p, V(0, .20, 0), V(*n))
    y = -.08
    for k, (lo, hi) in enumerate(chunks(*full)):
     me = Mesh(); streets[f'{nm}_{k}_NOLOD'] = me; tiling(me, K, *((*seg(inner, outer), lo, hi) if vert else (lo, hi, *seg(inner, outer))), 'pavers', R2)
     if g and lo <= g - 5 < hi: [side(*((((inner, y, e), (outer, y, e), (0, 0, k_))) if vert else ((e, y, inner), (e, y, outer), (k_, 0, 0)))) for e, k_ in ((g - 5, 1), (g + 5, -1))]; tiling(me, 0, *((*seg(inner, outer), g - 5, g + 5) if vert else (g - 5, g + 5, *seg(inner, outer))), 'asphalt', [])
     if vert: side((inner, y, lo), (inner, y, hi), (-s, 0, 0)); side((outer, y, lo), (outer, y, hi), (s, 0, 0))
     else:
        side((lo, y, inner), (hi, y, inner), (0, 0, -s)); side((lo, y, outer), (hi, y, outer), (0, 0, s)); xe = hi if corner == 'hi' else lo
        if xe in full: side((xe, y, inner), (xe, y, outer), (1 if corner == 'hi' else -1, 0, 0))
i = 0
for inner, outer in ((A, WA), (B, WB)):
    for lo, hi, c in ((0, A, 'hi'), (B, M, 'lo')): i += 1; walk(f'Vereda{i}', lo, hi, inner, outer, False, c)
    for lo, hi, c in ((0, WA, 'hi'), (WB, M, 'lo')): i += 1; walk(f'Vereda{i}', lo, hi, inner, outer, True, c)

RAST = r'''
#include <math.h>
#include <string.h>
#include <stdlib.h>
static float frac(float x){ return x-floorf(x); }
void raster(int W,int H,const float* P,const float* N,const float* U,const int* I,int nt,const unsigned char* tex,int tw,int th,float* out,float* zb){
  for(int t=0;t<nt;t++){ const float *a=P+3*I[3*t],*b=P+3*I[3*t+1],*c=P+3*I[3*t+2]; float A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-6f) continue;
    int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(W-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(H-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f,w1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))/A,w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))/A,w0=1-w1-w2; if(w0<0||w1<0||w2<0) continue;
      float z=w0*a[2]+w1*b[2]+w2*c[2]; int o=y*W+x; if(z>=zb[o]) continue; const float *ua=U+2*I[3*t],*ub=U+2*I[3*t+1],*uc=U+2*I[3*t+2]; int tx=(int)(frac(w0*ua[0]+w1*ub[0]+w2*uc[0])*tw)%tw,ty=(int)(frac(w0*ua[1]+w1*ub[1]+w2*uc[1])*th)%th; const unsigned char* q=tex+4*(ty*tw+tx); if(q[3]<110) continue;
      zb[o]=z; const float* na=N+3*I[3*t]; const float* nb=N+3*I[3*t+1]; const float* nc=N+3*I[3*t+2]; float ny=w0*na[1]+w1*nb[1]+w2*nc[1]; float s=.80f+.26f*ny; for(int k=0;k<3;k++) out[4*o+k]=q[k]*s; out[4*o+3]=255; } } }
'''
d = tempfile.mkdtemp(); open(d + '/r.c', 'w').write(RAST); subprocess.check_call(['gcc', '-O3', '-shared', '-fPIC', d + '/r.c', '-o', d + '/r.so', '-lm']); CL = ctypes.CDLL(d + '/r.so')
def raster(Q, S, q, tx):
    """orthographic draw of one part (screen x, y, depth) -> BGRA float picture"""
    fp = ctypes.POINTER(ctypes.c_float); out = np.zeros((Q, Q, 4), np.float32); z = np.full((Q, Q), 1e9, np.float32); p = np.ascontiguousarray(S, np.float32); n = np.zeros_like(p); n[:, 1] = .77; u = np.asarray(q['u'], np.float32); i = np.asarray(q['i'], np.int32); tx = np.ascontiguousarray(tx)
    CL.raster(Q, Q, p.ctypes.data_as(fp), n.ctypes.data_as(fp), u.ctypes.data_as(fp), i.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), len(i) // 3, tx.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)), tx.shape[1], tx.shape[0], out.ctypes.data_as(fp), z.ctypes.data_as(fp)); return out
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import park_interiors as PI
PI.palette(f'{T}/interior.png'); PI.render_rooms(f'{T}/rooms.jpg', f'{T}/interior.png', raster, Mesh)

# ================================================================ BUILDINGS
FH = 3.4; ROOMS = []
class Bld:
    def __init__(s, seed, lod): s.me = Mesh(); s.r = np.random.default_rng(seed); s.lod = lod; s.sol = []
    def box(s, mat, x0, x1, y0, y1, z0, z1, faces='xXzZY', top=None): s.me.box(mat, V(x0, y0, z0), V(x1, y1, z1), faces, top)
    def solid(s, x0, x1, y0, y1, z0, z1): s.sol.append((x0, x1, y0, y1, z0, z1))
    def sides(s, x0, x1, z0, z1):   # start, direction, outward normal, length
        return [(V(x1, 0, z0), V(-1, 0, 0), V(0, 0, -1), x1 - x0), (V(x0, 0, z1), V(1, 0, 0), V(0, 0, 1), x1 - x0), (V(x0, 0, z0), V(0, 0, 1), V(-1, 0, 0), z1 - z0), (V(x1, 0, z1), V(0, 0, -1), V(1, 0, 0), z1 - z0)]
    def glass(s, x0, x1, y0, y1, z0, z1, mat='windows', fh=FH, pane=1.5, which=(0, 1, 2, 3)):
        for k, (o, d, n, L) in enumerate(s.sides(x0, x1, z0, z1)):
            if k not in which: continue
            c = max(1, round(L / pane)); u0 = int(s.r.integers(0, 8)) / 8; v0 = int(s.r.integers(0, 4)) / 4; h = y1 - y0
            if mat == 'lobby': s.me.quad(mat, [o + V(0, y0, 0), o + d * L + V(0, y0, 0), o + d * L + V(0, y1, 0), o + V(0, y1, 0)], n, d, [(u0, 1), (u0 + c / 4, 1), (u0 + c / 4, 0), (u0, 0)]); continue
            s.me.quad(mat, [o + V(0, y0, 0), o + d * L + V(0, y0, 0), o + d * L + V(0, y1, 0), o + V(0, y1, 0)], n, d, [(u0, v0 + 1), (u0 + c / 8, v0 + 1), (u0 + c / 8, v0 + 1 - h / fh / 4), (u0, v0 + 1 - h / fh / 4)])
    def obox(s, mat, o, d, n, a0, a1, y0, y1, e0, e1, faces='flrtb'):
        """box on a facade: a along the wall, e outwards"""
        P = lambda a, y, e: o + d * a + n * e + V(0, y, 0); Y = V(0, y1 - y0, 0); D = d * (a1 - a0); E = n * (e1 - e0); R = s.me.rect
        if 'f' in faces: R(mat, P(a0, y0, e1), D, Y, n)
        if 'l' in faces: R(mat, P(a0, y0, e0), E, Y, -d)
        if 'r' in faces: R(mat, P(a1, y0, e1), -E, Y, d)
        if 't' in faces: R(mat, P(a0, y1, e1), D, -E, V(0, 1, 0))
        if 'b' in faces: R(mat, P(a0, y0, e0), D, E, V(0, -1, 0))
    def slab(s, mat, x0, x1, z0, z1, y0, y1, out, faces='xXzZYy'): s.box(mat, x0 - out, x1 + out, y0, y1, z0 - out, z1 + out, faces)
    def roof(s, x0, x1, z0, z1, y, mat='concrete', n=5):
        t = .25; h = 1.1
        s.box('gravel', x0, x1, y - .05, y + .02, z0, z1, 'Y')
        for a in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)): s.box(mat, a[0], a[1], y - .4, y + h, a[2], a[3])
        if s.lod: return
        w, d = x1 - x0, z1 - z0
        cx, cz = x0 + w * .3, z0 + d * .5; s.box('metal', cx - w * .14, cx + w * .14, y, y + 3.0, cz - d * .16, cz + d * .16)
        for k in range(n):                                                                                                   # solar panels and air handlers
            x = x0 + w * (.55 + .35 * (k % 3) / 2.); z = z0 + d * (.18 + .62 * (k // 3) / max(1, (n - 1) // 3)); p = V(x - 1.6, y + .5, z - .9)
            if k % 4 == 3: s.box('concrete', x - 1.2, x + 1.2, y, y + 1.5, z - .8, z + .8)
            else: s.me.rect('solar', V(x - 1.7, y + .45, z + .9), V(3.4, 0, 0), V(0, .8, -1.8), unit(V(0, 1.8, .8))); s.box('metal', x - 1.6, x + 1.6, y, y + .4, z - .1, z)
    def green(s, o, d, n, a0, a1, y, e, h=.9, step=1.0):
        """planter with foliage cards"""
        s.obox('concrete', o, d, n, a0, a1, y, y + .5, e - .45, e)
        if s.lod: step *= 2.5; h *= 1.3
        c = max(1, int((a1 - a0) / step))
        for k in range(c):
            a = a0 + (k + .5) * (a1 - a0) / c + s.r.uniform(-.15, .15); w = step * s.r.uniform(.75, 1.05); hh = h * s.r.uniform(.8, 1.35); q = int(s.r.integers(0, 2)); p = o + d * a + n * (e - .1) + V(0, y + .42, 0); lean = n * .35
            uv = [(q * .5, .25 + .25), (q * .5 + .5, .5), (q * .5 + .5, 0), (q * .5, 0)]; P = [p - d * w + n * .12, p + d * w + n * .12, p + d * w + lean + V(0, hh, 0), p - d * w + lean + V(0, hh, 0)]; N = unit(n + V(0, .9, 0))
            s.me.quad('leaf', P, N, d, uv)
    def lobby(s, x0, x1, z0, z1, h, side, w=9., mat='metal', theme='torre'):
        """tall lit ground floor, columns and an entrance canopy on one side"""
        s.inside(x0, x1, z0, z1, h, side, theme)
        for k, (o, d, n, L) in enumerate(s.sides(x0, x1, z0, z1)):
            c = max(2, round(L / 7.2))
            if not s.lod:
                at = [min(max(j * L / c, .35), L - .35) for j in range(c + 1)]
                if k == side: at = [a for a in at if abs(a - L / 2) > w / 2 + 1.2] + [L / 2 - w / 2 - .1, L / 2 + w / 2 + .1]      # nothing stands in front of the door
                for a in at: s.obox('concrete', o, d, n, a - .35, a + .35, 0, h, 0, .7, 'flr'); p, q = o + d * (a - .35), o + d * (a + .35) + n * .7; s.solid(min(p[0], q[0]), max(p[0], q[0]), 0, h, min(p[2], q[2]), max(p[2], q[2]))
            if k == side:
                m = L / 2; s.obox(mat, o, d, n, m - w / 2, m + w / 2, h - .9, h - .55, 0, 3.6); s.obox('wood', o, d, n, m - w / 2 + .1, m + w / 2 - .1, h - .95, h - .9, 0, 3.5, 'b')
                s.entrance(o, d, n, m, h - .9, w)
    def entrance(s, o, d, n, m, top, w):
        """timber portal with a light line, two glass leaves slid open, a mat and planters"""
        t = min(top, 3.3); s.obox('wood', o, d, n, m - 1.75, m - 1.36, 0, t, -.2, .75, 'flr'); s.obox('wood', o, d, n, m + 1.36, m + 1.75, 0, t, -.2, .75, 'flr'); s.obox('wood', o, d, n, m - 1.75, m + 1.75, 2.72, t, -.2, .75, 'ftb')
        s.obox('led', o, d, n, m - 1.36, m - 1.33, .1, 2.70, .60, .66, 'flr'); s.obox('led', o, d, n, m + 1.33, m + 1.36, .1, 2.70, .60, .66, 'flr'); s.obox('led', o, d, n, m - 1.33, m + 1.33, 2.69, 2.72, .60, .66, 'fb')
        s.obox('metal', o, d, n, m - 1.2, m + 1.2, .046, .062, .85, 2.3, 'flrt')
        if s.lod: return
        for a in (m - w / 2 + 1.2, m + w / 2 - 1.2): s.obox('led', o, d, n, a - .05, a + .05, top - .07, top - .055, .6, 3.2, 'b')
        for e in (-1, 1):
            a = m + e * 2.55; s.obox('metal', o, d, n, a - .55, a + .55, 0, .55, .25, .85, 'flrt'); P = o + d * a + n * .55
            for q in range(5): x = (q - 2) * .2; s.green(o, d, n, a + x - .3, a + x + .3, .12, .62 + .08 * (q % 2), .95, .6) if q % 2 == 0 else None
            p, q = o + d * (a - .55), o + d * (a + .55) + n * .85; s.solid(min(p[0], q[0]), max(p[0], q[0]), 0, .9, min(p[2], q[2]), max(p[2], q[2]))
            g0, g1 = (m - 2.62, m - 1.38) if e < 0 else (m + 1.38, m + 2.62)                                                       # the open leaf, behind the fixed glass
            for u in (g0, g1 - .05): s.obox('metal', o, d, n, u, u + .05, .06, 2.6, -.16, -.10, 'flr'); s.me.rect('metal', o + d * (u + .05) - n * .16 + V(0, .06, 0), d * -.05, V(0, 2.54, 0), -n)
    def inside(s, x0, x1, z0, z1, h, side, theme):
        """ground floor: near level = furnished storey behind clear glass with an open doorway; far level = painted shop windows"""
        t = .15; F = .055; sd = s.sides(x0, x1, z0, z1); m = sd[side][3] / 2
        for k, (o, d, n, L) in enumerate(sd):
            for a, b, y in (((0, m - 1.35, h), (m + 1.35, L, h)) if k == side else ((0, L, h),)): p, q = o + d * a, o + d * b - n * t; s.solid(min(p[0], q[0]), max(p[0], q[0]), 0, y, min(p[2], q[2]), max(p[2], q[2]))
        if s.lod: s.glass(x0, x1, 0, h, z0, z1, 'lobby', fh=h, pane=2.4); return
        k = PI.Kit(int(abs(x0 + z0))); g = .3
        with k.at(0, F, 0): (theme if callable(theme) else PI.ground_floor)(k, x0 + g, x1 - g, z0 + g, z1 - g, h - F - .05, side, theme, [(o - n * g, d, n, L) for o, d, n, L in sd])
        fl = [[V(x0, F, z1), V(x1, F, z1), V(x1, F, z0), V(x0, F, z0)]]; k.bake(s.me, 'interior', fl); PI.floor(k, s.me, 'int_wood' if theme in ('torre', 'loft', 'gym') else 'int_stone', x0, x1, z0, z1, h - F - .05, F, core=not callable(theme)); s.sol += k.solids; ROOMS.append([x0, x1, z0, z1, h])
        def pane(o, d, n, a, b, y0, y1):
            for q in (1, -1): s.me.quad('vidrio', [o + d * a + V(0, y0, 0), o + d * b + V(0, y0, 0), o + d * b + V(0, y1, 0), o + d * a + V(0, y1, 0)], n * q, d * q, [(0, 1), (1, 1), (1, 0), (0, 0)])
        for k, (o, d, n, L) in enumerate(sd):
            if k == side: pane(o, d, n, 0, m - 1.35, 0, h); pane(o, d, n, m + 1.35, L, 0, h); pane(o, d, n, m - 1.35, m + 1.35, 2.72, h)
            else: pane(o, d, n, 0, L, 0, h)
            c = max(1, round(L / 2.4))
            for j in range(c + 1):
                a = j * L / c
                if k == side and abs(a - m) < 1.6: continue
                s.obox('metal', o, d, n, a - .03, a + .03, 0, h, -.06, .06, 'flr')
                s.me.rect('metal', o + d * (a + .03) - n * .06, d * -.06, V(0, h, 0), -n)
            for y in (0, h - .1): s.obox('metal', o, d, n, 0 if y or k != side else m + 1.4, L, y, y + .1, -.05, .05, 'ftb'); s.obox('metal', o, d, n, 0, m - 1.4, y, y + .1, -.05, .05, 'ftb') if k == side and not y else None
    def apron(s, x0, x1, z0, z1, m=4., hole=None):
        s.box('pavers', x0 - m, x1 + m, -.1, .045, z0 - m, z1 + m, 'xXzZ'); s.solid(x0 - m, x1 + m, -.1, .045, z0 - m, z1 + m); tiling(s.me, .045, x0 - m, x1 + m, z0 - m, z1 + m, 'pavers', [(*q, 'hole') for q in (hole or [(x0, x1, z0, z1)])])

def tower_balconies(l):                                        # white curved-looking slabs, timber walls, plants
    s = Bld(1, l); x0, x1, z0, z1 = 240, 300, 20, 70; s.apron(x0, x1, z0, z1); s.lobby(x0, x1, z0, z1, 5, 1); s.solid(x0, x1, 5, 9, z0, z1)
    s.glass(x0, x1, 5.4, 8.8, z0, z1, fh=3.4); s.slab('white', x0, x1, z0, z1, 5, 5.4, .5); s.slab('white', x0, x1, z0, z1, 8.8, 9.3, .5); s.box('gravel', x0, x1, 9.2, 9.33, z0, z1, 'Y')
    for (o, d, n, L) in s.sides(x0, x1, z0, z1): s.green(o, d, n, 1, L - 1, 9.3, .3, 1.0, 1.3)
    a0, a1, b0, b1 = 249, 291, 31, 59; N = 14; s.solid(a0 - 1.5, a1 + 1.5, 9, 9.3 + N * FH + 1, b0 - 1.5, b1 + 1.5); s.glass(a0, a1, 9.3, 9.3 + N * FH, b0, b1)
    for f in range(N + 1):
        y = 9.3 + f * FH; out = 1.7 + (.55 if f % 3 == 1 else 0) - (.45 if f % 3 == 2 else 0)
        if f: s.slab('white', a0, a1, b0, b1, y - .34, y, out)
        if f < N and f and not l:
            for q, (o, d, n, L) in enumerate(s.sides(a0, a1, b0, b1)):
                c = 6 if q < 2 else 4; w = L / c
                for j in range(c):
                    s.obox('wood', o, d, n, j * w - .12, j * w + .12, y, y + FH - .34, 0, out - .15, 'flr')
                    if (j + f + q) % 3 != 0: s.obox('rail', o, d, n, j * w + .15, (j + 1) * w - .15, y, y + 1.05, out - .12, out - .06, 'ft')
                    else: s.green(o, d, n, j * w + .3, (j + 1) * w - .3, y, out - .05, .75, 1.3)
    y = 9.3 + N * FH; s.roof(a0 - 1.2, a1 + 1.2, b0 - 1.2, b1 + 1.2, y, 'white', 6); return s
def office_glass(l):                                           # two glass volumes with vertical fins and a sky bridge
    s = Bld(2, l); s.apron(322.5, 377.5, 10, 80, hole=[(323, 355, 11, 79), (357.5, 377, 24, 68)])
    for (x0, x1, z0, z1, N, sd) in ((323, 355, 11, 79, 13, 2), (357.5, 377, 24, 68, 8, 3)):
        s.lobby(x0, x1, z0, z1, 6, sd, theme='oficina'); H = 6.4 + N * 3.6; s.solid(x0, x1, 6, H + 1, z0, z1); s.glass(x0, x1, 6.4, H, z0, z1, 'office', fh=3.6); s.slab('metal', x0, x1, z0, z1, 6, 6.4, .35)
        for f in range(1, N): s.slab('metal', x0, x1, z0, z1, 6.4 + f * 3.6 - .16, 6.4 + f * 3.6 + .16, .10, 'xXzZ')
        step = 3.0 if not l else 9.0
        for (o, d, n, L) in s.sides(x0, x1, z0, z1):
            c = max(1, round(L / step))
            for j in range(c + 1): a = min(max(j * L / c, .06), L - .06); s.obox('fin', o, d, n, a - .06, a + .06, 6.4, H + 1.4, .0, .55, 'flrt')
        s.roof(x0, x1, z0, z1, H, 'metal', 8)
    s.box('metal', 355, 357.5, 20.4, 20.8, 40, 46, 'zZyY'); s.box('office', 355, 357.5, 20.8, 23.6, 40, 46, 'zZ'); s.box('metal', 355, 357.5, 23.6, 24, 40, 46, 'zZyY'); return s
def brick_loft(l):                                             # brick grid with deep black windows, set-back glass attic
    s = Bld(3, l); x0, x1, z0, z1 = 240, 310, 107.5, 162.5; s.apron(x0, x1, z0, z1); s.lobby(x0, x1, z0, z1, 4.6, 1, 11., theme='loft'); N = 5; H = 5 + N * 3.6; s.solid(x0, x1, 4.6, H, z0, z1)
    s.glass(x0 + .02, x1 - .02, 5, H, z0 + .02, z1 - .02, fh=3.6, pane=1.42); s.slab('brick', x0, x1, z0, z1, 4.6, 5.4, .62)
    for (o, d, n, L) in s.sides(x0, x1, z0, z1):
        c = round(L / 4.3); w = L / c
        for f in range(1, N + 1): y = 5 + f * 3.6; s.obox('brick', o, d, n, -.6, L + .6, y - .5, y + .38, 0, .6, 'ftb')
        for j in range(c + 1):
            a = j * w; s.obox('brick', o, d, n, a - .62 if j else -.6, a + .62 if j < c else L + .6, 5, H + 1.2, 0, .6, 'flrt')
        if not l:
            for j in range(c):
                for f in range(N):
                    if (j * 7 + f * 3) % 5 == 0: s.obox('metal', o, d, n, j * w + .62, (j + 1) * w - .62, 5.4 + f * 3.6, 5.5 + f * 3.6, 0, 1.5, 'flrtb'); s.obox('rail', o, d, n, j * w + .62, (j + 1) * w - .62, 5.5 + f * 3.6, 6.45 + f * 3.6, 1.44, 1.5, 'ft')
    s.box('gravel', x0, x1, H, H + .02, z0, z1, 'Y'); s.solid(x0 + 6, x1 - 6, H, H + 4, z0 + 6, z1 - 6); s.glass(x0 + 6, x1 - 6, H, H + 3.5, z0 + 6, z1 - 6, fh=3.5); s.slab('metal', x0 + 6, x1 - 6, z0 + 6, z1 - 6, H + 3.5, H + 3.8, 1.6)
    for (o, d, n, L) in s.sides(x0 + 2, x1 - 2, z0 + 2, z1 - 2): s.green(o, d, n, 1, L - 1, H, 0, .9, 1.6)
    s.roof(x0 + 6, x1 - 6, z0 + 6, z1 - 6, H + 3.8, 'metal', 6); return s
def terraces(l):                                               # stepped garden building
    s = Bld(4, l); x0, x1, z0, z1 = 239.5, 304.5, 230, 290; s.apron(x0, x1, z0, z1); s.lobby(x0, x1, z0, z1, 4.8, 0, 10., 'white', theme='gym'); y = 5.2; s.solid(x0, x1, 4.8, y, z0, z1); s.slab('white', x0, x1, z0, z1, 4.8, 5.2, .6)
    for f in range(9):
        k = f // 2; a0, a1, b0, b1 = x0 + 2 + k * 4.6 * (1.0 if f % 2 == 0 else 1), x1 - 2 - k * 3.4, z0 + 2 + k * 5.2, z1 - 2 - k * 2.4; h = 3.4
        s.solid(a0, a1, y, y + h, b0, b1); s.glass(a0, a1, y, y + h - .4, b0, b1); s.slab('white', a0, a1, b0, b1, y + h - .4, y + h, 1.5)
        for q, (o, d, n, L) in enumerate(s.sides(a0, a1, b0, b1)):
            if f % 2 == 1 or f == 0: s.green(o, d, n, -1.2, L + 1.2, y + (h if f else 0), 1.4 if f else 1.9, .95, 1.25)
            elif not l: s.obox('rail', o, d, n, -1.3, L + 1.3, y + h, y + h + 1.0, 1.36, 1.42, 'ft')
            if not l:
                c = max(2, round(L / 9))
                for j in range(1, c): s.obox('wood', o, d, n, j * L / c - .9, j * L / c + .9, y, y + h - .4, 0, .25, 'flr')
        y += h
    s.roof(a0 - 1.2, a1 + 1.2, b0 - 1.2, b1 + 1.2, y, 'white', 5); return s
def shifted_boxes(l):                                          # stacked white frames pushed left and right
    s = Bld(5, l); x0, x1, z0, z1 = 329.5, 384.5, 300, 380; s.apron(x0, x1, z0, z1, hole=[(x0 + 4, x1 - 4, z0 + 4, z1 - 4)]); s.lobby(x0 + 4, x1 - 4, z0 + 4, z1 - 4, 6, 2, 10., theme='tienda'); y = 6.
    for f, (dx, dz) in enumerate(((0, 0), (3.5, -4), (-3, 3.5), (2.5, 5), (-2, -3))):
        q = 5 + f * 1.5; a0, a1, b0, b1 = x0 + q + dx, x1 - q + dx, z0 + q + 4 * (f > 1) + dz, z1 - q - 4 * (f > 1) + dz; h = 3 * 3.4 + .9; s.solid(a0, a1, y, y + h, b0, b1)
        s.glass(a0 + .5, a1 - .5, y + .5, y + h - .4, b0 + .5, b1 - .5, 'windows' if f % 2 else 'office'); s.box('white', a0, a1, y, y + .5, b0, b1, 'xXzZy'); s.box('white', a0, a1, y + h - .5, y + h, b0, b1)
        for (o, d, n, L) in s.sides(a0, a1, b0, b1):
            for a in (0, L - .5): s.obox('white', o, d, n, a, a + .5, y + .5, y + h - .5, -.5, 0, 'flr')
            for m in (1, 2): s.obox('metal', o, d, n, .5, L - .5, y + .5 + m * 3.4 - .15, y + .5 + m * 3.4 + .15, -.5, -.3, 'ft')
            if not l:
                c = round(L / 6)
                for j in range(1, c): s.obox('wood' if (j + f) % 3 == 0 else 'white', o, d, n, j * L / c - .18, j * L / c + .18, y + .5, y + h - .5, -.5, -.05, 'flr')
        if f < 4: s.box('gravel', a0, a1, y + h, y + h + .015, b0, b1, 'Y')
        y += h
    s.roof(a0, a1, b0, b1, y, 'white', 6); return s
def cultural(l):                                               # low pavilion: timber screens under a floating roof
    s = Bld(6, l); x0, x1, z0, z1 = 254.5, 309.5, 339.5, 384.5; s.apron(x0, x1, z0, z1, 6., hole=[(x0 + 3, x1 - 3, z0 + 3, z1 - 3)]); s.solid(x0, x1, 9.4, 10.3, z0, z1); a0, a1, b0, b1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3
    s.inside(a0, a1, b0, b1, 9.4, 2, 'museo'); s.entrance(V(a0, 0, b0), V(0, 0, 1), V(-1, 0, 0), (b1 - b0) / 2, 4.4, 9.); s.slab('white', x0, x1, z0, z1, 9.4, 10.3, 2.2); s.slab('wood', x0, x1, z0, z1, 9.36, 9.4, 2.0, 'y')
    for q, (o, d, n, L) in enumerate(s.sides(a0, a1, b0, b1)):
        s.obox('metal', o, d, n, 0, L, 4.5, 4.8, 0, .15, 'ftb')
        for a, b in ((0, L * .24), (L * .70, L)): s.obox('wood', o, d, n, a, b, 1.0 if a else 0, 8.6, .5, .85)
        c = round(L / 8)
        for j in [j for j in range(c + 1) if q != 2 or abs(j * L / c - L / 2) > 2]: a = j * L / c; s.obox('white', o, d, n, a - .16, a + .16, 0, 9.4, 3.2, 3.52, 'flr' if not l else 'f')
    s.box('white', x0 + 14, x1 - 14, 10.3, 14.6, z0 + 12, z1 - 12); s.solid(x0 + 14, x1 - 14, 10, 14.6, z0 + 12, z1 - 12); s.glass(x0 + 13.98, x1 - 13.98, 11.2, 13.8, z0 + 11.98, z1 - 11.98, 'office', fh=2.6); s.roof(x0 + 14, x1 - 14, z0 + 12, z1 - 12, 14.6, 'white', 4); return s
def paths():   # paved ways from the sidewalks to every door
    me = Mesh()
    for a, b, c, e in ((215., 236., 43., 47.), (268., 272., 74., 103.5), (273., 277., 166.5, 185.), (304., 318.5, 43., 47.), (381.5, 400., 44., 48.), (270., 274., 215., 226.), (315.5, 325.5, 338., 342.), (315.5, 319.5, 215., 338.), (215., 248.5, 360., 364.)):
        me.box('pavers', V(a, -.1, c), V(b, .045, e), 'xXzZY'); solids.append((a, b, -.1, .045, c, e))
    return me
def pad(hi, lo):   # every level needs the same materials: two coin-sized quads at opposite corners stand in for what a level drops (and keep the size that the level switch is computed from)
    A = np.concatenate([np.array(q['p']) for q in hi.m.values()]); lo3, hi3 = A.min(0) + .5, A.max(0) - .5; lo3[1] = .5
    for a, b in ((lo, hi), (hi, hi), (hi, lo)):
        for k in sorted(set(a.m) if b is hi else set(a.m) - set(b.m)):
            for c in (lo3, hi3): b.quad(k, [c, c + V(.01, 0, 0), c + V(.01, .01, 0), c + V(0, .01, 0)], V(0, 0, 1), V(1, 0, 0), [(0, 0)] * 4)
city = dict(streets); solids = []; city['Senderos_NOLOD'] = paths(); nodes = [(k, k, (0, 0, 0), 0, 1) for k in city]
for nm, f in (('TorreBalcones', tower_balconies), ('OficinasVidrio', office_glass), ('LoftLadrillo', brick_loft), ('Terrazas', terraces), ('Cajas', shifted_boxes), ('CentroCultural', cultural)):
    hi, lo = f(0), f(1); q = hi.me.m.pop('interior'); P3 = np.array(q['p']).reshape(-1, 4, 3); C = P3.mean(1); mid = (P3.min((0, 1)) + P3.max((0, 1))) / 2; four = (C[:, 0] > mid[0]) * 2 + (C[:, 2] > mid[2])
    for w in range(4):                                                                                                       # furniture in four pieces: only what the camera can see is drawn
        me = Mesh(); d = me.part('interior'); keep = [v for t in np.nonzero(four == w)[0] for v in range(t * 4, t * 4 + 4)]
        for key in 'pntul': d[key] = [q[key][v] for v in keep]
        d['i'] = [v for t in range(len(keep) // 4) for v in (t * 4, t * 4 + 1, t * 4 + 2, t * 4, t * 4 + 2, t * 4 + 3)]
        box = np.concatenate([np.array(v['p']) for v in hi.me.m.values()])                                                    # same size as its building, so both switch level at the same distance (else you look into an empty storey)
        for c in (box.min(0), box.max(0)):
            b = len(d['p'])
            for key in 'ntul': d[key] += d[key][:4]
            d['p'] += [c, c + V(.01, 0, 0), c + V(.01, .01, 0), c + V(0, .01, 0)]; d['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]
        far = Mesh(); c = np.array(d['p']).mean(0); far.quad('interior', [c, c + V(.01, 0, 0), c + V(.01, .01, 0), c + V(0, .01, 0)], V(0, 0, 1), V(1, 0, 0), [(.1, .1)] * 4); key = f'{nm}Interior{w}'; city[key] = me; city[key + '_LOD1'] = far; nodes.append((key, key, (0, 0, 0), 0, 1))
    pad(hi.me, lo.me); city[nm] = hi.me; city[nm + '_LOD1'] = lo.me; solids += hi.sol; nodes.append((nm, nm, (0, 0, 0), 0, 1))
R_ = dict(tex='rooms.jpg', emis=(1, 1, 1), power=0, rough=.09, ior=1.9); G = dict(emis=(1, 1, 1), power=0, rough=.12)
CITY = dict(asphalt=dict(tex='asphalt.jpg', normal='asphalt_n.jpg', rough=.88), paint=dict(tex='paint.jpg', rough=.75), yellow=dict(tex='paint.jpg', base=(.98, .76, .20), rough=.75), manhole=dict(tex='manhole.jpg', rough=.6, metal=.3),
    pavers=dict(tex='pavers.jpg', normal='pavers_n.jpg', rough=.78), band=dict(tex='concrete.jpg', base=(.48, .49, .51), rough=.8), kerb=dict(tex='concrete.jpg', base=(.80, .80, .79), rough=.85), tactile=dict(tex='tactile.jpg', rough=.85), soil=dict(tex='soil.jpg', rough=1),
    concrete=dict(tex='concrete.jpg', base=(.82, .81, .79), rough=.85), white=dict(tex='plaster.jpg', base=(1, 1, 1), rough=.7), brick=dict(tex='brick.jpg', normal='brick_n.jpg', rough=.88), wood=dict(tex='wood.jpg', rough=.7), metal=dict(base=(.17, .175, .19), rough=.45, metal=.35),
    fin=dict(base=(.80, .82, .84), rough=.4, metal=.5), rail=dict(base=(.52, .66, .68), rough=.12, metal=.1), led=dict(base=(.95, .95, .92), emis=(1, .90, .74), power=1, rough=.4), solar=dict(base=(.05, .08, .17), rough=.2, metal=.2), gravel=dict(tex='concrete.jpg', base=(.60, .59, .57), rough=1),
    windows=dict(R_), office=dict(R_, base=(.80, .95, 1.0)), lobby=dict(G, tex='lobby.jpg', emisTex='lobby_e.jpg'), interior=dict(tex='interior.png', unlit=True), int_wood=dict(tex='floor_wood.jpg', unlit=True, rough=.3), int_stone=dict(tex='floor_stone.jpg', unlit=True, rough=.12), leaf=dict(base=(.86, .84, .86), tex='leaf_platano_small.png', mask=True, rough=.85),
    vidrio=dict(base=(.55, .70, .72), alpha=.10, rough=.09, ior=1.9))
cv2.imwrite(f'{T}/leaf_platano_small.png', cv2.resize(cv2.imread(f'{T}/leaf_platano.png', -1), (512, 512), interpolation=cv2.INTER_AREA))

# ================================================================ CITY CENTRE AND NEIGHBOURHOOD
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_centro.py')).read())

# ================================================================ TREES
class Tree:
    """trunk and limbs grown as tapered tubes, sprays of leaves on the limb ends; normals of the leaves point away from the crown (soft, volumetric light)"""
    def __init__(s, seed, H, trunk, R, crown, limbs, sub, spray, lift):
        r = s.r = np.random.default_rng(seed); s.H, s.R = H, R; s.c = V(0, crown[0], 0); s.e = V(crown[1], crown[2], crown[1]); s.tubes = []; s.tips = []; s.spray = spray
        def limb(p, d, L, r0, r1, n, up, lvl):
            pts = [p]; rad = [r0]
            for k in range(n): d = unit(d + V(*r.normal(0, .13, 3)) + V(0, up, 0)); p = p + d * L / n; pts.append(p); rad.append(r0 + (r1 - r0) * (k + 1) / n)
            s.tubes.append((pts, rad, lvl)); return pts, d
        tp, td = limb(V(0, -.1, 0), unit(V(r.normal(0, .05), 1, r.normal(0, .05))), trunk, R, R * .62, 5, .1, 0)
        s.tubes[0][1][0] = R * 1.55
        for i in range(limbs):
            a = i * 2.39996 + r.uniform(-.3, .3); f = i / max(1, limbs - 1); st = tp[-1] if f > .35 else tp[-2] + (tp[-1] - tp[-2]) * r.uniform(.3, 1); el = lift[0] + (lift[1] - lift[0]) * f
            d = unit(V(math.cos(a), math.tan(el), math.sin(a))); L = s.reach(st, d) * r.uniform(.68, .82); pts, dd = limb(st, d, L, R * .42, R * .13, 5, .09, 1); s.tips.append((pts[-1], 1))
            for j in range(sub):
                k = 1 + j % 4; q = pts[k] + (pts[k + 1] - pts[k]) * r.random(); aa = r.uniform(0, 2 * math.pi); d2 = unit(unit(pts[k + 1] - pts[k]) * .7 + unit(V(math.cos(aa), r.uniform(-.1, .9), math.sin(aa))) * .9)
                L2 = min(s.reach(q, d2) * r.uniform(.6, .9), H * .3); p2, _ = limb(q, d2, L2, R * .15, R * .045, 3, .05, 2); s.tips += [(p2[-1], 1), (p2[-2], .5)]
        for _ in range(len(s.tips) // 3):                                                                                    # fill the crown surface where no limb reached
            v = unit(V(*r.normal(0, 1, 3))); v[1] = abs(v[1]) * .9 - .25; s.tips.append((s.c + v * s.e * r.uniform(.70, .90), 1))
        for k, (p, z) in enumerate(s.tips):                                                                                # no spray hangs in the air outside the crown
            q = float(np.linalg.norm((p - s.c) / s.e)); s.tips[k] = (s.c + (p - s.c) * min(1., .93 / q), z)
    def reach(s, p, d):
        q = (p - s.c) / s.e; w = d / s.e; a, b, c = w @ w, 2 * q @ w, q @ q - 1; D = b * b - 4 * a * c; return max(1.0, (-b + math.sqrt(D)) / (2 * a)) if D > 0 else 1.5
    def tube(s, me, pts, rad, n):
        v = 0
        rings = []
        for k, p in enumerate(pts):
            d = unit(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]); x = unit(np.cross(d, V(.31, .1, .95))); y = np.cross(d, x); rings.append([(p + (x * math.cos(t) + y * math.sin(t)) * rad[k], x * math.cos(t) + y * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)])
        c = max(1, round(2 * math.pi * rad[0] / 1.0 * 1.2))
        for k in range(len(pts) - 1):
            L = float(np.linalg.norm(pts[k + 1] - pts[k]))
            for j in range(n):
                (a, na), (b, nb), (cc, nc), (e, ne) = rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j]; me.quad('bark', [a, b, cc, e], [na, nb, nc, ne], unit(b - a), [(j / n * c, -v), ((j + 1) / n * c, -v), ((j + 1) / n * c, -v - L), (j / n * c, -v - L)])
            v += L
    def card(s, me, p, size, tile, r, mat):
        out = unit((p - s.c) / s.e); f = unit(out * .55 + V(*r.normal(0, .75, 3))); u = unit(np.cross(f, unit(V(*r.normal(0, 1, 3))))); w = np.cross(f, u); h = size / 2; P = [p - u * h - w * h, p + u * h - w * h, p + u * h + w * h, p - u * h + w * h]
        N = [unit((q - s.c) / s.e * .85 + out * .5 + V(0, .28, 0)) for q in P]; a, b = tile; uv = [(a, b + .5), (a + .5, b + .5), (a + .5, b), (a, b)]
        for fl in (False, True): s.both(me, mat, P, N, u, uv, fl)                                                         # both sides, same soft normals
    @staticmethod
    def both(me, mat, P, N, u, uv, fl):
        q = me.part(mat); b = len(q['p'])
        for k in range(4): q['p'].append(P[k]); q['n'].append(N[k]); q['t'].append((*u, 1.)); q['u'].append(uv[k])
        q['i'] += [b, b + 2, b + 1, b, b + 3, b + 2] if fl else [b, b + 1, b + 2, b, b + 2, b + 3]
    def build(s, lod, mat):
        me = Mesh(); r = np.random.default_rng(7 + lod)
        for pts, rad, lvl in s.tubes:
            if lod == 0: s.tube(me, pts, rad, (9, 6, 4)[lvl])
            elif lod == 1 and lvl < 2: s.tube(me, pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []), rad[::2] + ([rad[-1]] if len(pts) % 2 == 0 else []), (6, 4)[lvl])
        if lod == 2:
            q = s.R * .6; s.tube(me, [V(0, 0, 0), V(0, s.H * .2, 0)], [q, q * .8], 3); W = s.W; H = s.HH
            for a in (0, math.pi / 2):
                d = V(math.cos(a), 0, math.sin(a)); n = V(-d[2], 0, d[0]); P = [-d * W, d * W, d * W + V(0, H, 0), -d * W + V(0, H, 0)]; N = [unit(p / V(W, H, W) * V(1, .6, 1) + V(0, .45, 0)) for p in P]
                for fl in (False, True): s.both(me, mat, P, N, d, [(.504, .996), (.996, .996), (.996, .504), (.504, .504)], fl)
            return me
        for k, (p, z) in enumerate(s.tips):
            inner = float(np.linalg.norm((p - s.c) / s.e)) < .62; n = 2 if lod == 0 else 1
            if lod == 1 and (k % 2 and not inner): continue
            for j in range(n):
                dark = inner or (j == 1 and p[1] < s.c[1] and r.random() < .5); t = (0, .5) if dark else ((0, 0) if r.random() < .5 else (.5, 0)); s.card(me, p + V(*r.normal(0, s.spray * .16, 3)), s.spray * r.uniform(.85, 1.2) * (1.42 if lod else 1), t, r, mat)
        return me
def picture(tree, me, mat, atlas):
    """draws the full tree into the free quarter of its atlas (distant level)"""
    A = cv2.imread(f'{T}/{atlas}.png', -1); S = 512; Q = S * 3; allp = np.concatenate([np.asarray(q['p']) for q in me.m.values()]); tree.W = W = float(np.abs(allp[:, [0, 2]]).max()) * 1.02; tree.HH = HH = float(allp[:, 1].max()) * 1.01
    out = np.zeros((Q, Q, 4), np.float32); z = np.full((Q, Q), 1e9, np.float32); fp = ctypes.POINTER(ctypes.c_float); ip = ctypes.POINTER(ctypes.c_int); up = ctypes.POINTER(ctypes.c_ubyte)
    for k, q in me.m.items():
        p = np.asarray(q['p'], np.float32); s = np.stack([(p[:, 0] + W) / (2 * W) * Q, (1 - p[:, 1] / HH) * Q, -p[:, 2]], -1).astype(np.float32); n = np.asarray(q['n'], np.float32); u = np.asarray(q['u'], np.float32); i = np.asarray(q['i'], np.int32)
        tx = A if k == mat else cv2.cvtColor(cv2.imread(f'{T}/bark.jpg'), cv2.COLOR_BGR2BGRA); tx = np.ascontiguousarray(tx)
        CL.raster(Q, Q, s.ctypes.data_as(fp), n.ctypes.data_as(fp), u.ctypes.data_as(fp), i.ctypes.data_as(ip), len(i) // 3, tx.ctypes.data_as(up), tx.shape[1], tx.shape[0], out.ctypes.data_as(fp), z.ctypes.data_as(fp))
    a = cv2.resize(out, (S, S), interpolation=cv2.INTER_AREA); al = a[..., 3:4] / 255; rgb = a[..., :3] / np.maximum(al, 1e-3); w = al.repeat(3, 2); b1 = cv2.GaussianBlur(rgb * w, (0, 0), 6); b2 = cv2.GaussianBlur(w, (0, 0), 6); m = rgb[al[..., 0] > .5].mean(0)
    fill = np.where(b2 > .02, b1 / np.maximum(b2, 1e-3), m); A[S:, S:, :3] = np.clip(rgb * w + fill * (1 - w), 0, 255); A[S:, S:, 3] = np.clip(al[..., 0] * 255 * 1.25, 0, 255); cv2.imwrite(f'{T}/{atlas}.png', A)
SP = {'Platano': (Tree(11, 11.5, 3.6, .30, (7.0, 4.6, 4.3), 8, 6, 1.75, (.25, 1.15)), 'leaf_platano'), 'Fresno': (Tree(12, 7.6, 2.7, .13, (5.2, 2.15, 2.75), 7, 5, 1.12, (.55, 1.25)), 'leaf_fresno'), 'Jacaranda': (Tree(13, 8.6, 2.6, .19, (5.6, 3.9, 2.9), 7, 6, 1.38, (.30, 1.05)), 'leaf_jacaranda')}
TM = dict(bark=dict(tex='bark.jpg', normal='bark_n.jpg', rough=.95)); trees = {}
for nm, (t, at) in SP.items():
    mat = 'hojas_' + nm.lower(); TM[mat] = dict(tex=at + '.png', mask=True, rough=.8); m0 = t.build(0, mat); picture(t, m0, mat, at); trees[nm] = m0; trees[nm + '_LOD1'] = t.build(1, mat); trees[nm + '_LOD2'] = t.build(2, mat)
# street lamp: tapered mast, a long blade of light over the road and a small one over the pavement, a lit collar at the foot
for lv in (0, 1):
    me = Mesh(); n = 8 if lv == 0 else 4
    if lv == 0: tube(me, 'mastil', (0, 0, 0), .20, .06, 10); tube(me, 'mastil', (0, .06, 0), .115, 1.05, n, .10); tube(me, 'led', (0, 1.11, 0), .104, .045, n, cap=False); tube(me, 'mastil', (0, 1.155, 0), .10, .05, n)
    tube(me, 'mastil', (0, 1.2 if lv == 0 else 0, 0), .072, 6.0 if lv == 0 else 7.2, n, .045, cap=False)
    for (x0, x1, y0, y1, w) in ((0., 2.7, 7.05, 7.35, .17), (0., -1.05, 4.55, 4.68, .12)):
        d_ = 1 if x1 > 0 else -1; beam(me, 'mastil', (-.06 * d_, y0, 0), (x0 + .85 * d_ * (1 if d_ > 0 else .45), y1, 0), .07, .06); xa, xb = sorted((x0 + .55 * d_ * (1 if d_ > 0 else .5), x1)); me.box('mastil', V(xa, y1 - .02, -w), V(xb, y1 + .035, w), 'xXzZYy'); me.box('led', V(xa + .12, y1 - .034, -w + .05), V(xb - .06, y1 - .02, w - .05), 'xXzZy')
    trees['Farol' if lv == 0 else 'Farol_LOD1'] = me
TM['mastil'] = dict(base=(.13, .135, .15), rough=.45, metal=.4); TM['led'] = dict(base=(.95, .95, .92), emis=(1, .90, .74), power=1, rough=.4)
r = np.random.default_rng(99); tn = []; tr = []
def plant(sp, x, z, y=0., sc=1.): tn.append((f'{sp}{len(tn)}', sp, (x, y, z), float(r.uniform(0, 6.283)), float(sc * r.uniform(.9, 1.12)))); tr.append((x, z, {'Platano': .34, 'Fresno': .16, 'Jacaranda': .22}[sp]))
for k, (p, q, vert) in enumerate(pits): x, z = (q, p) if vert else (p, q); plant('Jacaranda' if k % 3 == 1 else 'Fresno', x, z, .10, .92 if k % 3 == 1 else 1)
park = [(30,30),(60,50),(100,25),(140,60),(40,100),(90,110),(150,140),(60,150),(20,160),(130,30),(172,92),(100,160),(14,12),(75,20),(165,20),(118,78),(20,66),(78,78),(128,112),(166,166),(36,132),(112,138),(52,14),(16,108),(142,96),(84,172),(134,172),(44,176),(48,146),(82,152),(48,78)]
blocked = lambda x, z, m: any(a - m < x < b + m and c - m < z < e + m for a, b, y0, y1, c, e in CSOL if y1 > -.05)
for k, (x, z) in enumerate(park):
  x, z = x + r.uniform(-2, 2), z + r.uniform(-2, 2)
  if not blocked(x, z, 2.6) and not any(a - 2 < x < b + 2 and c - 2 < z < e + 2 for a, b, c, e in ((95, 105, 0, 190), (0, 190, 95, 105), (95, 105, 210, 392), (0, 190, 295, 305))): plant('Jacaranda' if k % 4 == 2 else 'Platano', x, z, -.02)
for k, (x, z) in enumerate([(5,235),(5,262),(5,290),(5,318),(5,346),(5,374),(30,396),(62,396),(94,396),(126,396),(158,396)]): plant(('Jacaranda', 'Fresno', 'Platano')[k % 3] if x not in (183,) else 'Fresno', x, z, -.02, .85 if k % 3 == 2 else 1)
for (x, z) in [(228,14),(228,40),(228,66),(228,96),(228,124),(228,152),(312,12),(312,84),(316,118),(330,104),(350,112),(372,128),(340,146),(362,168),(384,150),(322,170),(388,96),(388,20),(228,228),(228,256),(228,284),(228,312),(236,330),(316,236),(330,250),(352,240),(374,252),(340,276),(366,282),(388,262),(316,300),(318,330),(320,362),(242,392),(280,394)]: plant('Platano' if (x + z) % 3 else 'Jacaranda', x, z, -.02, .9)
for x, z, sp in TREES2: plant(sp, x, z, .10, .92)
lamps = []
for d in np.arange(20, 400, 40):
    for (x, z, yaw) in ((d, 184.0, -math.pi / 2), (d, 216.0, math.pi / 2), (184.0, d, 0), (216.0, d, math.pi)):
        if 184 < d < 216 or (d == 100 and (z in (184., 216.) or x == 184.)) or (d == 300 and x == 184.): continue
        lamps.append((x, z, yaw))
lamps += [(float(x), float(z), yaw) for x, z, yaw in LAMPS2]
L = [(f'Farol{k}', 'Farol', (x, 0, z), yaw, 1) for k, (x, z, yaw) in enumerate(lamps)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_zonas.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_ciudad2.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'park_suelo.py')).read())
# what the game needs besides the pictures: solid boxes, trunks and lamp heads
with open(f'{O}/park_layout.json', 'w') as f: json.dump(dict(solids=[[round(float(v), 2) for v in s] for s in solids + CSOL], rooms=ROOMS + CROOMS, zones=ZONES, walks=[[round(float(v), 2) for v in w] for w in WALKS], grass=GRASS, places=PLACES, storeys=MODS, lift=dict(half=PP.LIFT[0], depth=PP.LIFT[1], z=-PP.CW, door=PP.DW), trunks=[[round(float(x), 2), round(float(z), 2), q] for x, z, q in tr], lamps=[[float(x), float(z), round(float(x + 1.7 * math.cos(a)), 2), round(float(z - 1.7 * math.sin(a)), 2)] for x, z, a in lamps]), f)
print(len(tn), 'trees', len(L), 'lamps', len(solids), 'solids')
