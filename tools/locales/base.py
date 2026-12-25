#!/usr/bin/env python3
"""Walk-in premises of the second city. One file per kind (ramen.py, arcade.py, ropa.py, farma.py, lobby.py) with  FLOOR = 'int_stone' | 'int_wood'  and  def build(k): ...  that furnishes the room.
Room: origin in the middle of the shop front at floor level, +z = street. Inside: x -5.85..5.85, z -10.85..-0.25, y 0..4.25. The doorway is x -1.05..1.05: keep x -1.2..1.2, z -2.6..0 free, and lanes of 0.9 m or more.
k.poster(P, (x0,y0,x1,y1)) puts a piece of the picture that the file's  picture(path)  paints (JPEG, up to 1024 px, original art, no brands) on four corners, bottom left first, counter-clockwise; it shines by itself: menus, screens, neon.
`k` is a park_interiors.Kit (furniture facing +z, k.at(x,y,z,yaw), k.box/rbox/ring/cyl/tube/quad, k.lamp...). k.solid(x0,x1,h,z0,z1) makes things solid. Light is ray traced at build time.
usage: base.py <kind> <texture dir> <out dir>   -> local_<kind>.glb, local_<kind>.json"""
import sys, os, json, math, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT, HERE]
W, D, H, DOOR, DH = 5.85, 10.85, 4.25, 1.05, 2.75
def grid(k, m, P, U, V_, nu, nv, n, lift=.12):
    """a wall, floor or ceiling cut into pieces so that it can carry its light"""
    k.lift = lift
    for i in range(nu):
        for j in range(nv): k.quad(m, [P + U * a + V_ * b for a, b in ((i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv))], [n] * 4)
    k.lift = 0.
def shell(k, V, wall='plaster:greige', back=None, ceil='plaster:white', side=None):
    """walls, ceiling, frames of the shop front and what is solid about them. `side` colours the left wall (x-) apart"""
    grid(k, back or wall, V(-W, 0, -D), V(2 * W, 0, 0), V(0, H, 0), 9, 5, V(0, 0, 1)); grid(k, side or wall, V(-W, 0, -.2), V(0, 0, -D + .2), V(0, H, 0), 8, 5, V(1, 0, 0)); grid(k, wall, V(W, 0, -D), V(0, 0, D - .2), V(0, H, 0), 8, 5, V(-1, 0, 0))
    grid(k, ceil, V(-W, H, -D), V(2 * W, 0, 0), V(0, 0, D - .1), 9, 8, V(0, -1, 0))
    for x0, x1, z0, z1 in ((-W, W, -D, -D + .02), (-W, -W + .02, -D, -.2), (W - .02, W, -D, -.2)): k.box('black', x0, x1, 0, .10, z0, z1, 'xXzZY')                        # skirting
    f = lambda x0, x1, y0, y1: k.box('black', x0, x1, y0, y1, -.16, -.06, 'xXzZYy')
    for s in (-1, 1):
        a, b = sorted((s * DOOR, s * (W + .05))); f(a, b, 0, .22); f(a, b, 4.18, 4.35); f(a, b, DH, DH + .08); [f(x - .03, x + .03, .22, 4.18) for x in (s * (DOOR + .03), s * 3.45, s * (W - .02))]; k.solid(a, b, H, -.22, .02)
    f(-DOOR, DOOR, DH, DH + .14); f(-DOOR, DOOR, 4.18, 4.35)
    k.solid(-W - .2, -W + .02, H, -D, 0); k.solid(W - .02, W + .2, H, -D, 0); k.solid(-W, W, H, -D - .2, -D + .02)
def glass(me, V):
    for a, b, c, d in [(-W, -DOOR, .22, 4.18), (DOOR, W, .22, 4.18), (-DOOR, DOOR, DH + .14, 4.18)]: me.quad('vidriera', [V(a, c, -.10), V(b, c, -.10), V(b, d, -.10), V(a, d, -.10)], V(0, 0, 1), V(1, 0, 0), [(a, -c), (b, -c), (b, -d), (a, -d)])
def swapped(me, Mesh):
    """the tint travels in TANGENT, which turns with the model: for quarter turns red and blue change places beforehand"""
    out = Mesh()
    for n, q in me.m.items(): d = out.part(n); [d.__setitem__(c, list(q[c])) for c in q if c != 't']; d['t'] = [(t[2], t[1], t[0], t[3]) for t in q['t']]
    return out
def np_unit(P): import numpy as np; n = np.cross(P[1] - P[0], P[3] - P[0]); return n / max(1e-9, float(np.linalg.norm(n)))
def make(kind, tex, out):
    src = open(f'{ROOT}/gen_park_models.py').read().split('# ================================================================ STREETS')[0]; g = {'__file__': f'{ROOT}/gen_park_models.py', '__name__': 'base'}; keep = sys.argv; sys.argv = ['x', tex, out]; exec(compile(src, 'gen', 'exec'), g); sys.argv = keep
    Mesh, glb, V = g['Mesh'], g['glb'], g['V']; import park_interiors as PI; mod = importlib.import_module(kind); k = PI.Kit(7); k.amb = .55; k.pics = []; k.poster = lambda P, uv=(0, 0, 1, 1): k.pics.append(([k.w(V(*p)) for p in P], uv)); mod.build(k)
    me = Mesh(); k.bake(me, 'interior', [[V(-W, 0, 0), V(W, 0, 0), V(W, 0, -D), V(-W, 0, -D)]]); PI.floor(k, me, mod.FLOOR, -W - .1, W + .1, -D, -.0, H, .0, core=False)
    for P, (x0, y0, x1, y1) in k.pics: me.quad('afiche', P, np_unit(P), (P[1] - P[0]) / max(1e-6, float(sum((P[1] - P[0]) ** 2)) ** .5), [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])
    if k.pics: mod.picture(f'{tex}/local_{kind}.jpg')
    gl = Mesh(); glass(gl, V)
    leaf = PI.Kit(1); [leaf.box('steel', a, b, c, d, -.025, .025) for a, b, c, d in ((0, .05, 0, DH), (.98, 1.03, 0, DH), (.05, .98, 0, .10), (.05, .98, DH - .08, DH))]; leaf.box('steel', .12, .15, .75, 1.75, .025, .07); leaf.lamp(.5, 4, 2, 1, 1, 3.); leaf.lamp(.5, 4, -2, 1, 1, 3.); pu = Mesh(); leaf.bake(pu, 'interior'); pu.quad('vidriera', [V(.05, .1, 0), V(.98, .1, 0), V(.98, DH - .08, 0), V(.05, DH - .08, 0)], V(0, 0, 1), V(1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)])
    M = dict(interior=dict(unlit=1, rough=.9), int_wood=dict(unlit=1, rough=.30), int_stone=dict(unlit=1, rough=.12), afiche=dict(tex=f'local_{kind}.jpg', unlit=1, rough=.9), vidriera=dict(base=(.30, .40, .44), alpha=.10, rough=.12)); S = {'IN0': me, 'IN1': swapped(me, Mesh), 'VD': gl, 'PU': pu}; used = {m for x in S.values() for m in x.m}
    glb(f'{out}/local_{kind}.glb', {a: b for a, b in M.items() if a in used}, S, [(n, n, (0, 0, 0), 0, 1) for n in S]); json.dump(dict(solids=[[round(float(v), 3) for v in q] for q in k.solids], floor=5 if mod.FLOOR == 'int_wood' else 6), open(f'{out}/local_{kind}.json', 'w')); print(kind, me.tris(), 'tris', len(k.solids), 'solids', len(k.lamps), 'lamps')
if __name__ == '__main__': make(*sys.argv[1:4])
