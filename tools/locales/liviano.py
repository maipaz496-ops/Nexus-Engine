"""Adds to local_<kind>.glb the same room for the distance: IL0/IL1 (big pieces only, seen from 26 to 80 m) and IK0/IK1 (walls and the largest furniture, up to 230 m). usage: liviano.py <models/park dir>"""
import json, struct, sys, numpy as np
CT = {5120: 'i1', 5122: '<i2', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def parts(p, t):
    """pieces of a triangle soup: triangles that touch"""
    k = np.round(p * 2000).astype(np.int64); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel()[t]; par = np.arange(i.max() + 1)
    while True:
        m = par[i].min(1); q = par.copy()
        for c in range(3): np.minimum.at(q, par[i[:, c]], m)
        q = q[q]
        if (q == par).all(): break
        par = q
    return par[i[:, 0]]
for kind in sys.argv[2:] or ('ramen', 'arcade', 'ropa', 'farma', 'lobby', 'autos'):
    f = f'{sys.argv[1]}/local_{kind}.glb'; b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); A, V = j['accessors'], j['bufferViews']; j['nodes'] = [x for x in j['nodes'] if x['name'][:2] not in ('IL', 'IK')]
    def get(i):
        a = A[i]; v = V[a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = NC[a['type']]; t = np.dtype(CT[a['componentType']]); st = v.get('byteStride', c * t.itemsize); r = np.frombuffer(bytes(B[o:o + st * (a['count'] - 1) + c * t.itemsize]), 'u1'); k = np.arange(a['count'])[:, None] * st + np.arange(c * t.itemsize); return r[k].copy().view(t).reshape(-1, c)
    def put(x, ty, ct, tg, mm=False, nz=False):
        while len(B) % 4: B.append(0)
        raw = x.view('u1').reshape(len(x), -1); w = raw.shape[1]; pad = -w % 4 if tg == 34962 else 0; raw = np.pad(raw, ((0, 0), (0, pad))); v = dict(buffer=0, byteOffset=len(B), byteLength=raw.size, target=tg)
        if pad: v['byteStride'] = w + pad
        V.append(v); B.extend(raw.tobytes()); a = dict(bufferView=len(V) - 1, componentType=ct, count=len(x), type=ty)
        if nz: a['normalized'] = True
        if mm: a['min'] = [float(v) for v in x.min(0)]; a['max'] = [float(v) for v in x.max(0)]
        A.append(a); return len(A) - 1
    out = []
    for src in ('IN0', 'IN1') if kind != 'autos' else ('IN0',):
        me = j['meshes'][next(x for x in j['nodes'] if x['name'] == src)['mesh']]
        for tag, want in (('IL', 3000 if kind != 'autos' else 6500), ('IK', 1000 if kind != 'autos' else 2600)):
            P = []
            for p in me['primitives']:
                t = get(p['indices']).reshape(-1, 3).astype(int); pos = get(p['attributes']['POSITION']); m = j['materials'][p['material']]['name']; g = parts(pos, t); u, gi = np.unique(g, return_inverse=True); lo = np.full((len(u), 3), 9e9); hi = -lo
                for c in range(3): np.minimum.at(lo, gi, pos[t[:, c]]); np.maximum.at(hi, gi, pos[t[:, c]])
                d = np.sort(hi - lo, axis=1); size = d[:, 2] * d[:, 1] + .02 * d[:, 2]; cnt = np.bincount(gi); room = want if m == 'interior' else want * (.12 if m == 'afiche' else .2); o = np.argsort(-size / np.sqrt(np.maximum(cnt, 12) / 12.)); keep = np.zeros(len(u), bool); s = 0
                for q in o:
                    if s + cnt[q] > room: continue
                    keep[q] = True; s += cnt[q]
                t = t[keep[gi]]
                if not len(t): continue
                w, inv = np.unique(t, return_inverse=True); at = {k: put(get(v)[w].copy(), A[v]['type'], A[v]['componentType'], 34962, k == 'POSITION', A[v].get('normalized', False)) for k, v in p['attributes'].items()}; P.append(dict(attributes=at, indices=put(inv.astype('<u2').reshape(-1, 1), 'SCALAR', 5123, 34963), material=p['material']))
            j['meshes'].append(dict(name=tag + src[2], primitives=P)); j['nodes'].append(dict(name=tag + src[2], mesh=len(j['meshes']) - 1)); out.append((tag + src[2], sum(A[p['indices']]['count'] // 3 for p in P)))
    j['scenes'][0]['nodes'] = [i for i in range(len(j['nodes']))]
    while len(B) % 4: B.append(0)
    j['buffers'][0]['byteLength'] = len(B); s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(B)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(B), b'BIN\0') + B); print(kind, out, len(b), '->', 28 + len(s) + len(B))
