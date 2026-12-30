#!/usr/bin/env python3
"""Builds the example 'Centro de Mendoza' as a RAGON project: streets, buildings, square, trees, mountains, colliders and the player.
   python3 ciudad.py FOLDER [--astc] [--modelos landmarks folder] [--lado 2048]"""
import argparse, glob, json, math, os, random, shutil, struct, subprocess, sys
import numpy as np
import malla, materiales as M, edificios as E
from calles import Calles, YV, NS, EW
from malla import Malla
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--astc', action='store_true'); ap.add_argument('--modelos', default=''); ap.add_argument('--lado', type=int, default=2048); ap.add_argument('--sinfotos', action='store_true'); o = ap.parse_args()
D = o.dir; A = D+'/Assets'; [os.makedirs(A+'/'+k, exist_ok=True) for k in ('Ciudad', 'Materials', 'Textures', 'Vika')]; os.makedirs(D+'/Scenes', exist_ok=True)
K = Calles(); K.todo(); C = K.c; objs = []; usados = set(); tri = {}
hay = lambda n: o.modelos and os.path.exists(o.modelos+'/'+n+'.glb')
# ------------------------------------------------------------------ buildings
cols = [(-300, -244), (-224, -10), (10, 121), (141, 252), (272, 378), (408, 470)]; fil = [(-300, -264), (-244, -137), (-117, -10), (10, 117), (137, 244), (264, 300)]
HITOS = []                                             # (block i, j, side, from, to, name, place) : ground kept for the landmark buildings
if hay('pasaje_san_martin'): HITOS += [(4, 2, 'SE', 55, 42, 'pasaje_san_martin', (378, -10))]
if hay('edificio_gomez'): HITOS += [(5, 3, 'NW', 26, 34, 'edificio_gomez', (408, 10))]
import hitos
for n, i, x in (('iglesia_san_nicolas', 3, 196), ('legislatura', 2, 66)):
    if hay(n): lo, hi = hitos.caja(o.modelos+'/'+n+'.glb'); sur = hi[2] > -lo[2]; HITOS += [(i, 3 if sur else 2, 'N' if sur else 'S', x+max(lo[0], -24.), x+min(hi[0], 24.), n, (x, 10 if sur else -10))]
if hay('teatro_independencia'): HITOS += [(0, 2, 'E', -92.4, -51.6, 'teatro_independencia', (-244, -72))]
bloques = {}
def nodo(i, j, s): return bloques.setdefault('manzana_%d_%d' % (i, j), {}).setdefault('m%d%d_%s' % (i, j, s), Malla())
def choque(p, h=30):
    n = len(p)
    for i in range(n): a, b = p[i], p[(i+1) % n]; C.poly('choque', [(a[0], -.1, a[1]), (b[0], -.1, b[1]), (b[0], h, b[1]), (a[0], h, a[1])])
R = random.Random(1885); TAPAS = []
def gustos(i, j):                                      # each block draws from its own handful of materials
    r = random.Random(i*31+j*7+4); E.GUSTO = set(r.sample(['rev_crema', 'rev_blanco', 'rev_ocre', 'rev_rosa', 'rev_viejo', 'rev_celeste', 'rev_verde'], 3))|set(r.sample(['ladrillo', 'ladrillo_gris', 'piedra', 'estuco', 'ladrillo_blanco'], 2))|{'hormigon', 'rev_gris'}|set(r.sample(['granito', 'travertino', 'marmol_negro', 'marmol_verde', 'sillares'], 2))
def tapa(p, y):                                        # a box inside the building: what is behind it is not drawn
    xs = [q[0] for q in p]; zs = [q[1] for q in p]; a, b, c, d = min(xs)+2.8, max(xs)-2.8, min(zs)+2.8, max(zs)-2.8
    if b-a > 2 and d-c > 2: TAPAS.append((a, b, c, d, y))
def detalle(i, j, s):
    if i in (0, 5): return 1 if (i == 0 and s == 'E' and j in (2, 3)) or (i == 5 and s == 'W' and 1 <= j <= 4) else 0
    if j in (0, 5): return 0
    if j == 1: return 1 if s == 'S' else (1 if i == 4 and s == 'E' else 0)
    if j == 4: return 1 if s == 'N' else (1 if i == 4 and s == 'E' else 0)
    return 1
def frente_lote(x0, x1, z0, z1, s, a, b, P): return {'S': [(a, z1), (b, z1), (b, z1-P), (a, z1-P)], 'N': [(b, z0), (a, z0), (a, z0+P), (b, z0+P)], 'E': [(x1, b), (x1, a), (x1-P, a), (x1-P, b)], 'W': [(x0, a), (x0, b), (x0+P, b), (x0+P, a)]}[s]
for i, (x0, x1) in enumerate(cols):
    for j, (z0, z1) in enumerate(fil):
        if i == 1 and j in (2, 3): continue
        gustos(i, j); lados = ['N', 'S', 'E', 'W']
        if i == 0: lados.remove('W')
        if i == 5: lados.remove('E')
        if j == 0: lados = ['S']
        if j == 5: lados = ['N']
        if i in (0, 5) and j in (0, 5): lados = ['S' if j == 0 else 'N']
        ini = {'N': x0, 'S': x0, 'E': z0, 'W': z0}; fin = {'N': x1, 'S': x1, 'E': z1, 'W': z1}; H = [h for h in HITOS if h[0] == i and h[1] == j]
        for cx, sx, lx in ((x0, -1, 'W'), (x1, 1, 'E')):               # corner buildings
            for cz, sz, lz in ((z0, -1, 'N'), (z1, 1, 'S')):
                if lx not in lados or lz not in lados: continue
                h = [q for q in H if q[2] == lz+lx]
                if h: w, d = h[0][3], h[0][4]
                else: w, d = R.uniform(14, 19), R.uniform(14, 19)
                if sx < 0: ini[lz] = x0+w
                else: fin[lz] = x1-w
                if sz < 0: ini[lx] = z0+d
                else: fin[lx] = z1-d
                if h: continue
                c = 3.1; p = {('E', 'S'): [(x1-w, z1), (x1-c, z1), (x1, z1-c), (x1, z1-d), (x1-w, z1-d)], ('E', 'N'): [(x1, z0+d), (x1, z0+c), (x1-c, z0), (x1-w, z0), (x1-w, z0+d)], ('W', 'N'): [(x0+w, z0), (x0+c, z0), (x0, z0+c), (x0, z0+d), (x0+w, z0+d)], ('W', 'S'): [(x0, z1-d), (x0, z1-c), (x0+c, z1), (x0+w, z1), (x0+w, z1-d)]}[(lx, lz)]
                S = E.ficha(R, R.choices(['italiana', 'racional', 'depto', 'oficina'], [28, 38, 26, 8])[0]); tapa(p, E.edificio(nodo(i, j, lz), R, p, [1, 1, 1, 0, 0], S, detalle(i, j, lz) or detalle(i, j, lx))); choque(p); q = sorted([(cx, cz), (cx-sx*c, cz), (cx, cz-sz*c)]); t = [(a, YV, b) for a, b in q]; k = (t[1][0]-t[0][0])*(t[2][2]-t[0][2])-(t[1][2]-t[0][2])*(t[2][0]-t[0][0]); t = t if k < 0 else [t[0], t[2], t[1]]; pe = (j == 2 and sz > 0 or j == 3 and sz < 0) and 2 <= i <= 4; K.g(cx, cz).poly('peatonal' if pe else 'vereda', t); C.poly('choque', t)
        if j not in (0, 5): nodo(i, j, lados[0]).suelo('membrana', x0+(0 if i == 0 else 12.5), x1-(0 if i == 5 else 12.5), z0+12.5, z1-12.5, 3.6)
        ult = None
        for s in lados:
            a = ini[s]; b = fin[s]; res = sorted((q[3], q[4]) for q in H if q[2] == s); tramos = []; x = a
            for r0, r1 in res: tramos.append((x, r0)); x = r1
            tramos.append((x, b))
            for t0, t1 in tramos:
                if t1-t0 < 4: 
                    if t1-t0 > .1: p = frente_lote(x0, x1, z0, z1, s, t0, t1, 14); E.edificio(nodo(i, j, s), R, p, [1, 0, 0, 0], E.ficha(R, 'comercio', 1), 0); choque(p)
                    continue
                n = max(1, round((t1-t0)/R.uniform(10.5, 15))); w = [R.uniform(.7, 1.35) for _ in range(n)]; t = sum(w); x = t0
                for q in w:
                    y = x+q/t*(t1-t0); S = E.ficha(R)
                    while S['estilo'] == ult: S = E.ficha(R)
                    ult = S['estilo']; p = frente_lote(x0, x1, z0, z1, s, x, y, R.uniform(13, 17)); tapa(p, E.edificio(nodo(i, j, s), R, p, [1, 0, 0, 0], S, detalle(i, j, s))); choque(p); x = y
# ------------------------------------------------------------------ the square
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
import mapbox_earcut as ec
def plano(g, m, poli, y, c=True):
    for p in getattr(poli, 'geoms', [poli]):
        if p.is_empty or p.area < .01: continue
        an = [np.array(p.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in p.interiors]; v = np.concatenate(an); idx = ec.triangulate_float64(v, np.cumsum([len(a) for a in an]).astype(np.uint32)).reshape(-1, 3)
        for t in idx:
            a, b, d = v[t]; k = (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]); q = (a, b, d) if k < 0 else (a, d, b); P = [(float(r[0]), y, float(r[1])) for r in q]; g.poly(m, P); c and C.poly('choque', P)
def bordillo(g, m, poli, y0, y1, an=.22):
    for p in getattr(poli, 'geoms', [poli]):
        for r in [p.exterior]+list(p.interiors):
            q = list(r.coords); q = q if r.is_ccw else q[::-1]
            if r is not p.exterior: q = q[::-1]
            for a, b in zip(q, q[1:]): P = [(b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1])]; g.poly(m, P); C.poly('choque', P)
        plano(g, m, p.difference(p.buffer(-an)), y1, False)
PX, PZ = -117, 0; plaza = box(-224, -117, -10, 117); caminos = unary_union([box(-224, -8, -10, 8), box(PX-6, -117, PX+6, 117), Point(PX, PZ).buffer(33, 32)]+[LineString([(PX, PZ), (PX+sx*107, sz*117)]).buffer(3.2, cap_style=2) for sx in (-1, 1) for sz in (-1, 1)]+[box(-224, z-2.5, -10, z+2.5) for z in (-62, 62)]+[box(-224, -117, -10, -113.5), box(-224, 113.5, -10, 117), box(-224, -117, -220.5, 117), box(-13.5, -117, -10, 117)])
cesped = plaza.difference(caminos).buffer(-1.6).buffer(1.6); pz = {}
for a in (-224, PX):
    for b in (-117, 0):
        q = box(a, b, a+107, b+117); g = pz.setdefault('plaza_%d_%d' % (a, b), Malla()); L = cesped.intersection(q); plano(g, 'vereda', q.difference(L).difference(Point(PX, PZ).buffer(33)), YV); plano(g, 'vereda_gris', q.intersection(Point(PX, PZ).buffer(33)).difference(Point(PX, PZ).buffer(25)), YV); plano(g, 'peatonal_banda', q.intersection(Point(PX, PZ).buffer(25)).difference(Point(PX, PZ).buffer(23.6)), YV); plano(g, 'sendero', q.intersection(Point(PX, PZ).buffer(23.6)), YV); plano(g, 'pasto', L.buffer(-.2), YV+.13); bordillo(g, 'cordon', L, YV, YV+.17)
arb = {k: [] for k in ('platano0', 'platano1', 'platano2', 'fresno', 'jacaranda')}
for x, z in K.arboles:
    if abs(z) < 232 and -262 < x < 432: arb[R.choice(['platano0', 'platano1', 'platano2', 'platano1', 'fresno'])].append((x, z, R.random()*6.28, R.uniform(.9, 1.15)))
adentro = cesped.buffer(-1.8); lib = unary_union([Point(PX, PZ).buffer(38), box(PX-70, -15, PX-54, 15), box(PX+52, -15, PX+68, 15)])
for x in np.arange(-219, -12, 10.5):
    for z in np.arange(-112, 113, 10.5):
        q = Point(x+R.uniform(-2.4, 2.4), z+R.uniform(-2.4, 2.4))
        if adentro.contains(q) and not lib.contains(q) and R.random() < .8: arb[R.choices(['platano0', 'platano2', 'fresno', 'jacaranda'], [3, 3, 2, 3])[0]].append((q.x, q.y, R.random()*6.28, R.uniform(.95, 1.3)))
for ps in arb.values():
    for x, z, a, e in ps: choque([(x-.24, z+.24), (x+.24, z+.24), (x+.24, z-.24), (x-.24, z-.24)], 3)
# ------------------------------------------------------------------ small things
def un(nom, fn): g = Malla(); fn(g); return nom, g
def f_farol(g): g.tubo('metal_negro', (0, 0, 0), (0, .5, 0), .12, .1, 8); g.tubo('metal_negro', (0, .5, 0), (0, 7.6, 0), .075, .05, 8); g.tubo('metal_negro', (0, 7.5, 0), (0, 7.75, 1.7), .035, .03, 6); g.caja('metal_negro', -.13, .13, 7.7, 7.8, 1.5, 2.2, True); g.suelo('globo', -.1, .1, 1.55, 2.15, 7.699); g.poly('globo', [(-.1, 7.695, 1.55), (.1, 7.695, 1.55), (.1, 7.695, 2.15), (-.1, 7.695, 2.15)])
def esfera(g, m, c, r, n=10):
    for i in range(n):
        for j in range(n//2):
            P = [];
            for a, b in ((i, j+1), (i+1, j+1), (i+1, j), (i, j)): t, f = 2*math.pi*a/n, math.pi*b/(n//2); P.append((c[0]+r*math.sin(f)*math.sin(t), c[1]+r*math.cos(f), c[2]+r*math.sin(f)*math.cos(t)))
            if j == 0: P = P[:3]
            elif j == n//2-1: P = [P[0], P[2], P[3]]
            g._add(m, P, [tuple((a-b)/r for a, b in zip(q, c)) for q in P], [(0, 0)]*len(P), [0, 1, 2]+([0, 2, 3] if len(P) == 4 else []))
def f_farola(g):
    g.tubo('metal_negro', (0, 0, 0), (0, .35, 0), .2, .15, 8, True); g.tubo('metal_negro', (0, .35, 0), (0, 3.5, 0), .06, .045, 8)
    for s in (-1, 1): g.tubo('metal_negro', (0, 3.1, 0), (s*.5, 3.45, 0), .025, .025, 6); g.tubo('metal_negro', (s*.5, 3.4, 0), (s*.5, 3.52, 0), .09, .12, 8, True); esfera(g, 'globo', (s*.5, 3.72, 0), .21)
    g.tubo('metal_negro', (0, 3.5, 0), (0, 3.85, 0), .09, .12, 8, True); esfera(g, 'globo', (0, 4.06, 0), .22)
def f_banco(g):
    for x in (-.8, .8): g.caja('hierro', x-.04, x+.04, 0, .42, -.25, .25); g.caja('hierro', x-.04, x+.04, .42, .9, -.3, -.24)
    for k in range(5): g.caja('roble', -.95, .95, .42, .46, -.22+k*.1, -.14+k*.1, True)
    for k in range(4): g.caja('roble', -.95, .95, .52+k*.1, .6+k*.1, -.245, -.215, True)
def f_maceta(g):
    g.caja('piedra', -1.1, 1.1, 0, .62, -1.1, 1.1); g.caja('granito', -1.18, 1.18, .62, .7, -1.18, 1.18, True); g.suelo('cantero', -.95, .95, -.95, .95, .705); r = random.Random(3)
    for k in range(14):
        x, z, a, h, w = r.uniform(-.7, .7), r.uniform(-.7, .7), r.random()*3.14, r.uniform(.4, .75), r.uniform(.35, .55); c, s = math.cos(a)*w, math.sin(a)*w; u = r.choice([0, .5]); g.poly('hojas_fresno', [(x-c, .62, z-s), (x+c, .62, z+s), (x+c, .62+h, z+s), (x-c, .62+h, z-s)], [(u, .5), (u+.5, .5), (u+.5, 0), (u, 0)])
def f_cartel(i, k):
    def f(g):
        g.tubo('metal_blanco', (0, 0, 0), (0, 2.95, 0), .035, .03, 8, True)
        for y, t, eje in ((2.62, i, 'x'), (2.36, k, 'z')):
            u, v = t % 2/2, t//2/8; a = [(u+.003, v+.122), (u+.497, v+.122), (u+.497, v+.003), (u+.003, v+.003)]
            for s in (1, -1):
                P = [(-.44*s, y, .02*s), (.44*s, y, .02*s), (.44*s, y+.22, .02*s), (-.44*s, y+.22, .02*s)]; P = P if eje == 'x' else [(p[2], p[1], -p[0]) for p in P]; g.poly('nombres', P, a)
    return f
def f_kiosco(g):
    g.caja('verde', -1.5, 1.5, 0, .16, -1.1, 1.1); g.caja('verde', -1.5, 1.5, .16, 2.5, -1.1, -.2); g.caja('verde', -1.7, 1.7, 2.5, 2.72, -1.25, 1.35, True); g.caja('verde', -1.5, 1.5, .16, .95, .2, 1.)
    for x in (-1.5, 1.42): g.caja('verde', x, x+.08, .95, 2.5, -.2, 1.)
    g.poly('vidriera', [(-1.4, .95, -.19), (1.4, .95, -.19), (1.4, 2.4, -.19), (-1.4, 2.4, -.19)], [(.255, .42), (.495, .42), (.495, .02), (.255, .02)]); g.poly('cartel', [(-1.3, 2.52, 1.36), (1.3, 2.52, 1.36), (1.3, 2.7, 1.36), (-1.3, 2.7, 1.36)], [(.001, .247), (.249, .247), (.249, .168), (.001, .168)])
    for k in range(5): g.poly('vidriera', [(-1.35+k*.55, .97, .95), (-.9+k*.55, .97, .95), (-.9+k*.55, 1.4, .75), (-1.35+k*.55, 1.4, .75)], [(.27+k*.04, .24), (.32+k*.04, .24), (.32+k*.04, .16), (.27+k*.04, .16)])
def f_semaforo(g):
    g.tubo('metal_negro', (0, 0, 0), (0, 5.6, 0), .09, .07, 8); g.tubo('metal_negro', (0, 5.4, 0), (0, 5.7, 4.2), .05, .04, 6)
    for x, y, z in ((0, 5.05, 4.1), (.2, 2.5, 0)):
        g.caja('metal_negro', x-.17, x+.17, y, y+.95, z-.12, z+.12, True)
        for q, m in ((.76, 'rojo'), (.47, 'metal_negro'), (.18, 'verde')): g.poly(m, [(x+.171, y+q+.12*math.sin(t), z-.1*math.cos(t)) for t in np.arange(0, 6.28, .785)][::1])
def f_fuente(g):
    n = 40
    def anillo(m, r0, r1, y0, y1):
        for k in range(n):
            a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n; p = lambda r, t, y: (r*math.sin(t), y, r*math.cos(t)); g.poly(m, [p(r1, a, y0), p(r1, b, y0), p(r1, b, y1), p(r1, a, y1)]); g.poly(m, [p(r0, b, y0), p(r0, a, y0), p(r0, a, y1), p(r0, b, y1)]); g.poly(m, [p(r0, a, y1), p(r1, a, y1), p(r1, b, y1), p(r0, b, y1)])
    def disco(m, r, y): g.poly(m, [(r*math.sin(2*math.pi*k/n), y, r*math.cos(2*math.pi*k/n)) for k in range(n)], None, (0, 1, 0))
    anillo('piedra', 11.4, 12, 0, .5); anillo('granito', 11.3, 12.15, .5, .6); disco('acequia', 11.4, .05); disco('agua', 11.4, .4); anillo('piedra', 4.6, 5., .1, 1.); disco('agua', 4.6, .88); anillo('granito', 4.5, 5.1, 1., 1.08); g.tubo('piedra', (0, .5, 0), (0, 2., 0), .6, .4, 14); anillo('piedra', 1.5, 1.75, 1.95, 2.2); g.tubo('piedra', (0, 1.8, 0), (0, 2., 0), .45, 1.7, 20); disco('agua', 1.5, 2.12)
hoja = {'platano0': 'hojas', 'platano1': 'hojas', 'platano2': 'hojas', 'fresno': 'hojas_fresno', 'jacaranda': 'hojas_jaca'}
def f_arbol(nom, alto, copa, sem):                     # trunk, branches and crossed twigs with leaves; the lower branches high, so that one walks underneath
    def f(g, nivel=0):                                  # nivel 1, 2: fewer and larger twigs; 3: two crossed pictures of the whole tree
        m = hoja[nom]
        if nivel == 3:
            for a in (0, math.pi/2):
                c, e = math.cos(a)*copa*1.28, math.sin(a)*copa*1.28; h = alto*1.02; g._add(m, [(-c, 0, -e), (c, 0, e), (c, h, e), (-c, h, -e)], [(0, 1, 0)]*4, [(.52, .995), (.99, .995), (.99, .51), (.52, .51)], [0, 1, 2, 0, 2, 3])
            return
        r = random.Random(sem); T = np.array; b = T([0, 0, 0.]); tope = T([r.uniform(-.2, .2), alto*.42, r.uniform(-.2, .2)]); L8 = [9, 6, 4][nivel]; g.tubo('corteza', b, b+T([0, .5, 0]), .27, .2, L8); g.tubo('corteza', b+T([0, .5, 0]), tope, .2, .15, L8)
        for k in range(6):
            a = k*1.047+r.uniform(-.25, .25); L = copa*r.uniform(.5, .7); e = tope+T([math.cos(a)*L, alto*r.uniform(.16, .4), math.sin(a)*L]); md = tope+(e-tope)*.5+T([0, .25, 0]); g.tubo('corteza', tope-T([0, .15, 0]), md, .1, .065, [6, 4, 3][nivel])
            if nivel < 2: g.tubo('corteza', md, e, .065, .03, [5, 3][nivel])
        g.tubo('corteza', tope-T([0, .1, 0]), tope+T([0, alto*.4, 0]), .12, .03, [6, 4, 3][nivel]); c0 = tope+T([0, alto*.27, 0]); N, UV, V, I = [], [], [], []
        for k in range(104):
            t = r.random()*6.283; u = r.uniform(-.55, 1); rr = copa*math.sqrt(max(0, 1-u*u*.8))*r.uniform(.55, 1.); c = c0+T([math.cos(t)*rr, u*alto*.27, math.sin(t)*rr]); s = r.uniform(.8, 1.35)*copa*.235
            d = c-c0; d = d/(np.linalg.norm(d)+1e-6); d = d+T([r.uniform(-.7, .7), r.uniform(-.1, .9), r.uniform(-.7, .7)]); d /= np.linalg.norm(d); q = np.cross(d, T([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)])); q /= np.linalg.norm(q); w = np.cross(d, q); low = rr < copa*.62 or u < -.3; cu, cv = (0, .5) if low else r.choice([(0, 0), (.5, 0)])
            if nivel and k % (2 if nivel == 1 else 5): continue
            s *= (1, 1.34, 2.)[nivel]; i0 = len(V)
            for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = c+q*a*s+w*e*s-d*(.3*s if nivel < 2 else 0); V.append(tuple(v)); n = (v-c0)/(np.linalg.norm(v-c0)+1e-6)+T([0, .35, 0]); N.append(tuple(n/np.linalg.norm(n))); UV.append((cu+.25+a*.248, cv+.25+e*.248))
            if nivel == 2: I += [x+i0 for x in (0, 1, 2, 0, 2, 3)]; continue
            v = c+d*.2*s; V.append(tuple(v)); n = (v-c0)/(np.linalg.norm(v-c0)+1e-6)+T([0, .35, 0]); N.append(tuple(n/np.linalg.norm(n))); UV.append((cu+.25, cv+.25)); I += [x+i0 for x in (0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4)]
        g._add(m, V, N, UV, I)
    return f
arbolitos = {n: f_arbol(n, a, c, s) for n, a, c, s in (('platano0', 10.5, 3.7, 1), ('platano1', 9.6, 3.4, 2), ('platano2', 11.4, 4., 3), ('fresno', 8.6, 3., 4), ('jacaranda', 9., 3.6, 5))}
piezas = dict([un('farol', f_farol), un('farola', f_farola), un('banco', f_banco), un('maceta', f_maceta), un('kiosco', f_kiosco), un('semaforo', f_semaforo), un('fuente', f_fuente)]+[un(n, f_arbol(n, a, c, s)) for n, a, c, s in (('platano0', 10.5, 3.7, 1), ('platano1', 9.6, 3.4, 2), ('platano2', 11.4, 4., 3), ('fresno', 8.6, 3., 4), ('jacaranda', 9., 3.6, 5))])
# ------------------------------------------------------------------ mountains and the city that goes on
NX, NZ = 40, 150; h = M.relieve(512, 2048)[np.linspace(0, 2047, NZ+1).astype(int)][:, np.linspace(0, 511, NX+1).astype(int)]; g = Malla(); V, N, T, I = [], [], [], []
for k in range(NZ+1):
    an = math.radians(-62+124*k/NZ)
    for i in range(NX+1): r = 900+760*i/NX; V.append((60-r*math.cos(an), -6+float(h[k, i])*330, r*math.sin(an))); T.append((k/NZ, 1-i/NX)); N.append((.55*math.cos(an), .8, -.2))
for k in range(NZ):
    for i in range(NX): a = k*(NX+1)+i; I += [a, a+1, a+NX+2, a, a+NX+2, a+NX+1]
v = np.array(V); t0 = I[:3]; nn = np.cross(v[t0[1]]-v[t0[0]], v[t0[2]]-v[t0[0]])
if nn[1] < 0: I = [q for t in zip(I[::3], I[2::3], I[1::3]) for q in t]
g._add('andes', V, N, T, I); fondo = {'andes': g}; g = Malla(); r2 = random.Random(77)
for k in range(620):
    x, z = r2.uniform(-760, 900), r2.uniform(-720, 720)
    if -318 < x < 488 and -318 < z < 318: continue
    w, d, hh = r2.uniform(12, 34), r2.uniform(12, 30), r2.choice([4, 7, 7, 10, 13, 22, 31, 38]); a = 'lejos'
    for P, L in (([(x-w/2, z+d/2), (x+w/2, z+d/2)], w), ([(x+w/2, z+d/2), (x+w/2, z-d/2)], d), ([(x+w/2, z-d/2), (x-w/2, z-d/2)], w), ([(x-w/2, z-d/2), (x-w/2, z+d/2)], d)): p, q = P; g.poly(a, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], hh, q[1]), (p[0], hh, p[1])], [(0, 0), (round(L/3)/8, 0), (round(L/3)/8, -hh/24), (0, -hh/24)])
    g.suelo('membrana', x-w/2, x+w/2, z-d/2, z+d/2, hh)
for a, b, c, d in ((-900, -300, -900, 900), (470, 1000, -900, 900), (-300, 470, -900, -300), (-300, 470, 300, 900)): g.suelo('pasto', a, b, c, d, -.05)
fondo['ciudad_lejos'] = g
for a, b in ((-262, -262), (436, 436)): choque([(a-.5, 300), (a+.5, 300), (a+.5, -300), (a-.5, -300)], 12)      # edge of the walk
for a in (-222, 222): choque([(-300, a+.5), (480, a+.5), (480, a-.5), (-300, a-.5)], 12)
# ------------------------------------------------------------------ files
def guardar(nom, nodos, dir='Ciudad'):
    nodos = {k if '_LOD' in k or k.endswith('_NOLOD') or nom in hoja else k+'_NOLOD': v for k, v in nodos.items()}      # large pieces: simplified copies of them would only take memory
    mats, t = malla.glb('%s/%s/%s.glb' % (A, dir, nom), nodos); tri[nom] = t; usados.update(mats); return {str(i): 'Assets/Materials/%s.nxmat' % m for i, m in enumerate(mats)}
def objeto(nom, comp, p=(0, 0, 0), giro=0., e=1.):
    objs.append(dict(id=len(objs)+1, name=nom, parent=0, visible=True, locked=False, transform=dict(position=[round(float(v), 3) for v in p], rotation=[0, round(math.sin(giro/2), 6), 0, round(math.cos(giro/2), 6)], scale=[e, e, e]), components=comp))
def modelo(nom, ov): return dict(Model=dict(path='Assets/Ciudad/%s.glb' % nom, materialOverrides=ov))
OTRO = dict(banco='banco_mza', farola='farol_mza', kiosco='kiosco_mza')
def pon(nom, lugares, ov=None):
    if nom in OTRO and hay(OTRO[nom]): ov = hitos.cambios(o.modelos, OTRO[nom], A, usados); nom = OTRO[nom]
    if ov is not None: pass
    elif nom in hoja: N = {nom: piezas[nom]}; [N.update({'%s_LOD%d' % (nom, k): Malla()}) for k in (1, 2, 3)]; [arbolitos[nom](N['%s_LOD%d' % (nom, k)], k) for k in (1, 2, 3)]
    else: N = {nom+'_NOLOD': piezas[nom]}
    ov = ov if ov is not None else guardar(nom, N)
    for q in lugares: objeto(nom.capitalize(), modelo(nom, ov), q[0], q[1], q[2] if len(q) > 2 else 1)
objeto('Sol', dict(Light=dict(type='directional', color=[1, .97, .92], intensity=3, range=10, innerCone=20, outerCone=30, castShadows=True, shadowStrength=1, enabled=True)), (0, 30, 0)); objs[0]['transform']['rotation'] = [-.38791165, .27470842, .12230807, .8712638]
objeto('Plaza Independencia', modelo('plaza', guardar('plaza', pz)))
for n, d in bloques.items(): objeto(n.replace('_', ' ').capitalize(), modelo(n, guardar(n, d)))
objeto('Cordillera y ciudad de fondo', modelo('fondo', guardar('fondo', fondo)))
malla.glb(A+'/Ciudad/choques.glb', {'choques': C}); objeto('Choques', dict(Collider=dict(shape='mesh', center=[0, 0, 0], rotation=[0, 0, 0], size=[1, 1, 1], radius=.5, height=2, mesh='Assets/Ciudad/choques.glb', isTrigger=False, layer=0, friction=.6, bounce=0)))
for n, ps in arb.items(): pon(n, [((x, YV, z), a, round(e, 3)) for x, z, a, e in ps])
gi = lambda n: math.atan2(n[0], n[1]); dentro = lambda x, z: abs(z) < 225 and -262 < x < 432
pon('farol', [((x, YV, z), gi(n)) for x, z, n in K.faroles if isinstance(n, tuple) and dentro(x, z)])
fz = [((x, YV, z), 0) for x, z, n in K.faroles if n == 'plaza']+[((PX+math.cos(a)*27.5, YV, math.sin(a)*27.5), -a) for a in np.arange(.4, 6.6, .785)]+[((x, YV, s*8.6), 0) for x in list(range(-215, -150, 13))+list(range(-82, -14, 13)) for s in (-1, 1)]+[((PX+s*6.8, YV, z), 1.57) for z in list(range(-105, -40, 14))+list(range(46, 110, 14)) for s in (-1, 1)]; pon('farola', fz)
bz = [((x, YV, z), math.radians(a)) for x, z, a in K.bancos]+[((x+6, YV, s*7.2), 0 if s < 0 else math.pi) for x in list(range(-215, -150, 13))+list(range(-82, -20, 13)) for s in (-1, 1)]+[((PX+math.cos(a)*22, YV, math.sin(a)*22), math.atan2(math.cos(a), math.sin(a))+math.pi) for a in np.arange(.2, 6.4, .524)]; pon('banco', bz)
pon('maceta', [((x, YV, z), 0) for x, z in K.maceteros]); pon('kiosco', [((x, YV, z), 0) for x, z in K.kioscos])
for (x, y, z), *_ in [((x, 0, z), 0) for x, z in K.maceteros]: choque([(x-1.18, z+1.18), (x+1.18, z+1.18), (x+1.18, z-1.18), (x-1.18, z-1.18)], .85)
for x, z in K.kioscos: choque([(x-1.6, z+1.1), (x+1.6, z+1.1), (x+1.6, z-1.1), (x-1.6, z-1.1)], 2.7)
if hay('fuente_plaza'): pass
else: pon('fuente', [((PX, YV, PZ), 0)])
choque([(PX+12.1*math.cos(a), PZ-12.1*math.sin(a)) for a in np.arange(0, 6.28, .2618)], .75)
nm = M.NOMBRES.index; cuantos = {}
for x, z, sx, sz in K.carteles:
    if not dentro(x, z): continue
    a = min(EW, key=lambda q: abs(q[1]-z))[0]; b = min(NS, key=lambda q: abs(q[1]-x))[0]
    if a.startswith('PEAT') and x > 393: a = 'GARIBALDI'
    n = 'cartel_%d_%d' % (nm(a), nm(b)); piezas[n] = un(n, f_cartel(nm(a), nm(b)))[1]; cuantos.setdefault(n, []).append(((x, YV, z), 0))
for x, l in ((-13, 'PATRICIAS MENDOCINAS'), (13, 'PATRICIAS MENDOCINAS'), (118, 'ESPAÑA'), (144, 'ESPAÑA'), (249, '9 DE JULIO'), (275, '9 DE JULIO'), (375, 'AV. SAN MARTÍN')): n = 'cartel_%d_%d' % (nm('PEATONAL SARMIENTO'), nm(l)); piezas[n] = un(n, f_cartel(nm('PEATONAL SARMIENTO'), nm(l)))[1]; cuantos.setdefault(n, []).append(((x, YV, 8.6), 0))
for n, l in cuantos.items(): pon(n, l)
autos = {k: [] for k in 'abc'}
for nom, x, h in NS:
    A2 = h-(5.6 if h == 10 else 6.)-1.05
    for sx in (-1, 1):
        z = -218
        while z < 218:
            if not any(abs(z-c) < (22 if c else 18) for _, c, _ in EW) and R.random() < .5: autos[R.choice('abc')].append(((x+sx*A2, 0, z), 0 if sx > 0 else math.pi))      # on the right hand side of the street
            z += 5.9
for nom, z, h in EW[1:4:2]:
    for sz in (-1, 1):
        x = -205
        while x < 425:
            if not any(abs(x-c) < 24 for _, c, _ in NS) and R.random() < .5: autos[R.choice('abc')].append(((x, 0, z+sz*3.35), math.pi/2 if sz > 0 else -math.pi/2))
            x += 5.9
TINTES = {'blanco': (.86, .86, .84), 'gris': (.42, .44, .46), 'negro': (.05, .05, .06), 'rojo': (.5, .05, .05), 'azul': (.06, .14, .36), 'plata': (.66, .67, .68), 'arena': (.6, .52, .4), 'verde': (.1, .22, .16)}
MA = dict(a='auto_hatch', b='auto_sedan', c='auto_camioneta')
for k, ps in autos.items():
    if not hay(MA[k]): continue
    ov, m = hitos.auto(o.modelos, MA[k], A, usados)
    for p, a in ps:
        t = R.choice(['blanco', 'blanco', 'gris', 'gris', 'negro', 'rojo', 'azul', 'plata', 'plata', 'arena', 'verde']); M.D['auto_'+t] = (None, TINTES[t], 1, dict(roughness=.22, metallic=.35, specular=.6)); usados.add('auto_'+t); v = dict(ov); v[str(m)] = 'Assets/Materials/auto_%s.nxmat' % t
        objeto('Auto', modelo(MA[k], v), p, a); w, l = (.95, 2.2) if abs(math.cos(a)) > .5 else (2.2, .95); choque([(p[0]-w, p[2]+l), (p[0]+w, p[2]+l), (p[0]+w, p[2]-l), (p[0]-w, p[2]-l)], 1.4)
if hay('trole_mza'):                                    # two trolleybuses on San Martín and one on Patricias Mendocinas
    ov = hitos.cambios(o.modelos, 'trole_mza', A, usados)
    for x, z, a in ((393+4.9, 62, 0), (393-4.9, -72, math.pi), (393+4.9, -170, 0)): objeto('Trole', modelo('trole_mza', ov), (x, 0, z), a); choque([(x-1.35, z+5.6), (x+1.35, z+5.6), (x+1.35, z-5.6), (x-1.35, z-5.6)], 3.2)
sf = []
for z in (-127, 127, 0): sf += [((393-9.6, YV, z-(13.5 if z else 11.5)), math.pi/2), ((393+9.6, YV, z+(13.5 if z else 11.5)), -math.pi/2)]
pon('semaforo', sf)
for i, j, s, a, b, n, (x, z) in HITOS:
    lo, hi = hitos.caja(o.modelos+'/'+n+'.glb'); pe = abs(z) == 10 and 0 < x < 390; K.g(x, z).suelo('peatonal' if pe else 'vereda', max(cols[i][0], x+lo[0]-1), min(cols[i][1], x+hi[0]+1), max(fil[j][0], z+lo[2]-1), min(fil[j][1], z+hi[2]+1), YV-.004)
hitos.poner(o.modelos, HITOS, A, objeto, usados, TAPAS, YV, (PX, PZ), hay)
calles = guardar('calles', K.n); objeto('Calles', modelo('calles', calles))
for t in TAPAS:
    a, b, c, d, y = t[:5]; y0 = t[5] if len(t) > 5 else 0; objeto('Tapa', dict(Collider=dict(shape='box', center=[0, 0, 0], rotation=[0, 0, 0], size=[round(b-a, 2), round(y-y0, 2), round(d-c, 2)], radius=.5, height=2, mesh='', isTrigger=False, layer=30, friction=.5, bounce=0)), ((a+b)/2, (y+y0)/2, (c+d)/2))
malla.glb(A+'/Ciudad/choques.glb', {'choques': C})
# ------------------------------------------------------------------ the player
W = os.path.join(M.AQUI, '../../..'); shutil.copy(W+'/royale/assets/models/callejera.glb', A+'/Vika/callejera.glb'); ctl = os.path.join(M.AQUI, 'vika.nxcontroller'); comp = dict(Model=dict(path='Assets/Vika/callejera.glb', materialOverrides={}), Player=dict(walkSpeed=1.6, runSpeed=4.4, jumpSpeed=4.6, turnSpeedDeg=540, autoFit=True, radius=.3, height=1.7, stepOffset=.4, slopeLimitDeg=48, camera='third', cameraDistance=3.4, fovYDeg=62, autoColliders='off', canSwim=False, swimSpeed=2, acceleration=9, deceleration=12, sprintSpeed=6.4, sprintDelay=1., hideBodyInFirstPerson=True))
os.makedirs(A+'/Animations', exist_ok=True); [shutil.copy(W+'/assets/animations/NX_Callejera'+e, A+'/Animations/') for e in ('.glb', '.json')]
if os.path.exists(ctl): shutil.copy(ctl, A+'/Vika/callejera.nxcontroller'); comp['Animator'] = dict(controller='Assets/Vika/callejera.nxcontroller', clip='', speed=1, startTime=0, playOnStart=True, loop=True, rootMotion='none', cullInvisible=True, gpuSkinning=True)
objeto('Vika', comp, (66, YV+.02, 4.6), -math.pi/2)
# ------------------------------------------------------------------ materials, pictures and scene
usados.discard('choque')
M.ampliar(usados)
for m in sorted(usados): open('%s/Materials/%s.nxmat' % (A, m), 'w').write(M.nxmat(m, o.astc))
if not o.sinfotos: M.fotos(A+'/Textures', usados, o.lado, o.astc)
base = json.load(open(M.AQUI+'/../../tests/juego/Scenes/Principal.nxscene')); s = base['settings']; s['sky'].update(timeOfDay=10.6, dayOfYear=15, sunIntensity=4.6, ambientIntensity=.75); s['physics']['layerNames'][30] = 'Oculta'; s['fog'].update(enabled=True, color=[.66, .75, .88], density=.0008, heightFalloff=.012, startDistance=40, maxOpacity=.55, tintFromSky=True); s['exposureCompensation'] = -.35
base.update(name='Centro de Mendoza', objects=objs, nextObjectId=len(objs)+1); base['editor'] = base.get('editor', {}); json.dump(base, open(D+'/Scenes/Principal.nxscene', 'w'), ensure_ascii=False, indent=1)
json.dump(dict(name='Centro de Mendoza', scene='Scenes/Principal.nxscene', version='1.0'), open(D+'/juego.json', 'w'), ensure_ascii=False)
inst = sum(tri.get(q['components'].get('Model', {}).get('path', '').split('/')[-1][:-4], 0) for q in objs); print('objetos', len(objs), 'triangulos en archivos', sum(tri.values()), 'en la escena', inst, 'choques', C.tris(), 'arboles', {k: len(v) for k, v in arb.items()}); print({k: v for k, v in tri.items() if v > 3000}); print('materiales', len(usados), sorted(usados)); print(subprocess.run(['du', '-sh', A+'/Ciudad', A+'/Textures'], capture_output=True, text=True).stdout)
