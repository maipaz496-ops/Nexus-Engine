"""Geometry helpers of the Mendoza example: quads by material, a facade frame, GLB writer. Metres, y up, x east, z south."""
import json, math, struct
import numpy as np
LISO, ALIAS = {}, {}                                    # plain colours that share one material ('liso': name -> uv of its square) and names that are another material
METROS = {}                                             # material name -> metres of one tile (filled by materiales.py)

class Malla:                                            # one node of a GLB: material -> quads / triangles
    def __init__(s): s.m = {}
    def _add(s, mat, p, n, uv, idx):
        mat = ALIAS.get(mat, mat)
        if mat in LISO: uv = [LISO[mat]]*len(p); mat = 'liso'
        elif mat.startswith('toldo_'): k = ('toldo_rojo', 'toldo_verde', 'toldo_azul', 'toldo_crema').index(mat); uv = [(u, (k+.5)/4) for u, v in uv]; mat = 'toldo'
        a = s.m.setdefault(mat, [[], [], [], [], 0]); b = a[4]
        a[0] += p; a[1] += [n]*len(p) if len(n) == 3 and not hasattr(n[0], '__len__') else list(n); a[2] += uv; a[3] += [b+i for i in idx]; a[4] = b+len(p)
    def poly(s, mat, p, uv=None, n=None):               # convex polygon, counter-clockwise seen from outside
        a, b, c = p[0], p[1], p[2]
        if n is None:
            u = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); v = (c[0]-a[0], c[1]-a[1], c[2]-a[2])
            n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); k = math.sqrt(n[0]**2+n[1]**2+n[2]**2)
            if k < 1e-9: return
            n = (n[0]/k, n[1]/k, n[2]/k)
        if uv is None:
            t = METROS.get(mat, 1.)
            if abs(n[1]) > .7: uv = [(q[0]/t, q[2]/t) for q in p]
            else:
                k = math.hypot(n[0], n[2]); ux, uz = n[2]/k, -n[0]/k
                uv = [((q[0]*ux+q[2]*uz)/t, -q[1]/t) for q in p]
        i = []
        for j in range(1, len(p)-1): i += [0, j, j+1]
        s._add(mat, list(p), n, uv, i)
    def suelo(s, mat, x0, x1, z0, z1, y, abajo=False):  # flat rectangle looking up
        if x1-x0 < 1e-4 or z1-z0 < 1e-4: return
        s.poly(mat, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])
    def caja(s, mat, x0, x1, y0, y1, z0, z1, base=False):
        s.poly(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]); s.poly(mat, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)])
        s.poly(mat, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]); s.poly(mat, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)])
        s.suelo(mat, x0, x1, z0, z1, y1)
        if base: s.poly(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
    def tubo(s, mat, a, b, ra, rb, n=8, tapa=False, t=None):       # cone frustum between two points
        a = np.array(a, float); b = np.array(b, float); d = b-a; L = np.linalg.norm(d); d /= L
        e = np.array([1., 0, 0]) if abs(d[1]) > .9 else np.array([0., 1, 0]); u = np.cross(e, d); u /= np.linalg.norm(u); v = np.cross(d, u); t = t or METROS.get(mat, 1.)
        P, Nn, T, I = [], [], [], []
        for i in range(n+1):
            w = 2*math.pi*i/n; r = u*math.cos(w)+v*math.sin(w); k = max(1, round(2*math.pi*max(ra, rb)/t))
            for q, rr, h in ((a, ra, 0), (b, rb, L)): P.append(tuple(q+r*rr)); Nn.append(tuple(r)); T.append((k*i/n, -h/t))
        for i in range(n): j = 2*i; I += [j, j+2, j+3, j, j+3, j+1]
        s._add(mat, P, Nn, T, I)
        if tapa: s.poly(mat, [tuple(b+(u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*rb) for i in range(n)])
    def tris(s): return sum(len(a[3])//3 for a in s.m.values())

def glb(ruta, nodos, colores=None):                     # nodos: {name: Malla}
    mats = sorted({m for n in nodos.values() for m in n.m}); J = dict(asset=dict(version='2.0', generator='RAGON mendoza'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[])
    for m in mats: J['materials'].append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=list((colores or {}).get(m, (.6, .6, .6)))+[1], metallicFactor=0, roughnessFactor=.8)))
    B = bytearray()
    def acc(a, tipo, comp, tgt, mm=False):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=tgt)); B.extend(a.tobytes()); d = dict(bufferView=len(J['bufferViews'])-1, componentType=comp, count=len(a), type=tipo)
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        J['accessors'].append(d); return len(J['accessors'])-1
    for nom, ma in nodos.items():
        if not ma.m: continue
        pr = []
        for m, a in sorted(ma.m.items()):
            p = np.array(a[0], np.float32); n = np.array(a[1], np.float32); t = np.array(a[2], np.float32); i = np.array(a[3], np.uint32)
            pr.append(dict(attributes=dict(POSITION=acc(p, 'VEC3', 5126, 34962, True), NORMAL=acc(n, 'VEC3', 5126, 34962), TEXCOORD_0=acc(t, 'VEC2', 5126, 34962)), indices=acc(i, 'SCALAR', 5125, 34963), material=mats.index(m)))
        J['meshes'].append(dict(name=nom, primitives=pr)); J['nodes'].append(dict(name=nom, mesh=len(J['meshes'])-1)); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    open(ruta, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12+8+len(j)+8+len(B))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(B), 0x004E4942)+bytes(B))
    return mats, sum(n.tris() for n in nodos.values())

class Frente:                                           # facade frame: s along the front (left to right seen from the street), y up, d towards the street
    def __init__(f, g, o, n, L, mi0=0., mi1=0.):
        f.g, f.o, f.L, f.mi0, f.mi1 = g, o, L, mi0, mi1; k = math.hypot(*n); f.n = (n[0]/k, n[1]/k); f.u = (f.n[1], -f.n[0])
    def P(f, s, y, d):
        if s <= 1e-4: s = -d*f.mi0+s
        elif s >= f.L-1e-4: s = s+d*f.mi1
        return (f.o[0]+f.u[0]*s+f.n[0]*d, y, f.o[1]+f.u[1]*s+f.n[1]*d)
    def q(f, mat, pts, uv=None): f.g.poly(mat, [f.P(*p) for p in pts], uv)
    def cara(f, mat, s0, s1, y0, y1, d, uv=None):       # looks at the street. uv: (u0,v0,u1,v1), v0 at the top
        if s1-s0 < 1e-4 or y1-y0 < 1e-4: return
        f.q(mat, [(s0, y0, d), (s1, y0, d), (s1, y1, d), (s0, y1, d)], uv and [(uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1])])
    def caja(f, mat, s0, s1, y0, y1, d0, d1, caras='fetbi'):           # d0 behind, d1 in front. f front, e ends, t top, b bottom
        if 'f' in caras: f.cara(mat, s0, s1, y0, y1, d1)
        if 'e' in caras:
            f.q(mat, [(s0, y0, d0), (s0, y0, d1), (s0, y1, d1), (s0, y1, d0)]); f.q(mat, [(s1, y0, d1), (s1, y0, d0), (s1, y1, d0), (s1, y1, d1)])
        if 't' in caras: f.q(mat, [(s0, y1, d1), (s1, y1, d1), (s1, y1, d0), (s0, y1, d0)])
        if 'b' in caras: f.q(mat, [(s0, y0, d0), (s1, y0, d0), (s1, y0, d1), (s0, y0, d1)])
    def perfil(f, mat, s0, s1, pts):                    # moulding: pts = [(y, d)...] from the bottom to the top
        for (y0, d0), (y1, d1) in zip(pts, pts[1:]): f.q(mat, [(s0, y0, d0), (s1, y0, d0), (s1, y1, d1), (s0, y1, d1)])
        for s, inv in ((s0, 0), (s1, 1)):
            if (s <= 1e-4 and f.mi0) or (s >= f.L-1e-4 and f.mi1): continue
            for (y0, d0), (y1, d1) in zip(pts, pts[1:]):
                if y1-y0 < 1e-4 or max(d0, d1) < 1e-3: continue
                p = [(s, y0, 0), (s, y0, d0), (s, y1, d1), (s, y1, 0)]; f.q(mat, p[::-1] if inv else p)
    def pared(f, mat, s0, s1, y0, y1, vanos=(), hondo=.2, d=0., canto=None):      # wall with openings (s0,s1,y0,y1) in order, with their depth
        x = s0; canto = canto or mat
        for a, b, c, e in sorted(vanos):
            f.cara(mat, x, a, y0, y1, d); f.cara(mat, a, b, y0, c, d); f.cara(mat, a, b, e, y1, d); x = b
            if hondo > 0:
                h = d-hondo
                f.q(canto, [(a, c, d), (a, c, h), (a, e, h), (a, e, d)]); f.q(canto, [(b, c, h), (b, c, d), (b, e, d), (b, e, h)])
                f.q(canto, [(a, c, d), (b, c, d), (b, c, h), (a, c, h)]); f.q(canto, [(a, e, h), (b, e, h), (b, e, d), (a, e, d)])
        f.cara(mat, x, s1, y0, y1, d)
