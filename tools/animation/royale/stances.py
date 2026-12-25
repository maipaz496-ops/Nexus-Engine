"""Low stances for the battle royale: crouched (still, walking) and prone (still, crawling), authored on the rig of the callejera pack.
Run inside the folder of the callejera tools (tools/animation/callejera/rt.py says where): python3 stances.py out_folder [picture.png]"""
import sys
from poses0 import *
from shoe import shoe, lowest
def cyc(T, f, n=24): t = np.linspace(0, 1, n + 1); return [(a * T, float(f(a % 1.))) for a in t]
# ---- crouched: weight between the feet, back leaning forward, arms ready
CR = dict(hx=0, hy=-.40, hz=-.10, hp=24, hyw=-10, sp=20, sy=6, dp=6, dy=4, Lfx=.045, Lfz=.17, Lfy=10, Rfx=-.045, Rfz=-.17, Rfl=.0, Rfp=-24, Rfy=-16, Lf=34, Lo=16, Le=62, At=14, Rf=22, Ro=18, Re=70, Aw=8, curl=.7)
def loopk(T, b, *h): k = [(t, b + sum(a * math.sin(2 * pi * (n * t / T) + p) for a, n, p in h)) for t in np.linspace(0, T, 25)]; k[-1] = (T, k[0][1]); return k
T = 4.; CROUCH = build(T, F30(T), dict(CR, hy=loopk(T, -.40, (.006, 1, 0)), sp=loopk(T, 20, (1.4, 1, .4)), hx=loopk(T, 0, (.006, 1, 1.5)), Le=loopk(T, 62, (2, 1, 1)), Re=loopk(T, 70, (2, 1, 2)), dy=loopk(T, 4, (4, 1, 2))), True)
T = .80; V = 1.9; D = .60; ST_ = V * T * D                              # one cycle; the planted foot runs back exactly at the speed of the body
def foot(o, side):
    def z(p):
        q = (p - o) % 1
        if q < D: return ST_ * (.5 - q / D) - .02
        u = (q - D) / (1 - D); h = u * u * (3 - 2 * u); return -ST_ * .5 + ST_ * h - .02
    def l(p): q = (p - o) % 1; return 0. if q < D else .13 * math.sin((q - D) / (1 - D) * pi) ** 1.2
    def pit(p):
        q = (p - o) % 1
        if q < .10: return 10 * (1 - q / .10)
        if q < D * .62: return 0.
        if q < D: return -34 * ((q - D * .62) / (D * .38)) ** 1.5
        u = (q - D) / (1 - D); return -34 + 44 * (u * u * (3 - 2 * u))
    return cyc(T, z, 60), cyc(T, l, 60), cyc(T, pit, 60)
w = lambda b, a, k=1, o=0.: cyc(T, lambda p: b + a * math.cos(2 * pi * k * (p - o)))
Lz, Ll, Lp = foot(0., 1); Rz, Rl, Rp = foot(.5, -1)
CWALK = build(T, 61, dict(CR, hy=w(-.33, .018, 2, .12), hz=-.07, hp=22, hyw=w(0, -7, 1, -.04), hx=w(0, .02, 1, .27), sp=w(20, 1.5, 2, .1), sy=w(0, 11, 1, -.04), dp=8, dy=0, Lfx=.0, Rfx=.0, Lfy=5, Rfy=-5, Lfz=Lz, Lfl=Ll, Lfp=Lp, Rfz=Rz, Rfl=Rl, Rfp=Rp,
    Lf=w(24, 15, 1, .5), Rf=w(24, 15, 1, 0.), Le=w(66, 6, 1, .5), Re=w(66, 6, 1, 0.)), True); CWALK.v = V; CWALK.contact = {'Left': (0., D), 'Right': (.5, D)}
# ---- prone: posed standing with the arms up, then the whole body is laid down on its chest
def lay(c, tilt=86., y=.155, chest=9.):
    q = aa(X, np.array(tilt * D2)); h = c.hip.copy(); c.rot('Hips', np.broadcast_to(q, (len(c.G), 4))); r = qr(q, h - M.gt[I['Hips']]); c.hip = np.stack([r[:, 0], np.full(len(h), y) + r[:, 1], r[:, 2]], 1)
    F = len(c.G); c.rot('Spine', np.broadcast_to(aa(X, np.array(-chest * D2)), (F, 4))); c.rot('Spine2', np.broadcast_to(aa(X, np.array(-chest * 1.2 * D2)), (F, 4))); c.rot('Neck', np.broadcast_to(aa(X, np.array(-24 * D2)), (F, 4))); c.rot('Head', np.broadcast_to(aa(X, np.array(-24 * D2)), (F, 4)))
    # the elbows and hands rest on the ground, the toes too
    for s, k in (('Left', 1), ('Right', -1)):
        p = c.pos(); el = p[:, I[s + 'ForeArm']].copy(); hd = p[:, I[s + 'Hand']].copy(); hd[:, 1] = .045; ik(c, s + 'Arm', s + 'ForeArm', s + 'Hand', hd, np.array([k * .8, -.55, -.25]))
        c.rot(s + 'Foot', np.broadcast_to(aa(X, np.array(38 * D2)), (F, 4)))
        p = c.pos(); an = p[:, I[s + 'Foot']].copy(); an[:, 1] = np.maximum(an[:, 1], .075); leg(c, s, an, np.array([k * .75, -.45, .2]))
    for s in ('Left', 'Right'): c.rot(s + 'Hand', np.broadcast_to(aa(X, np.array(42 * D2)), (F, 4)))
    fingers(c, .45); return c
UPR = dict(hy=0, hz=0, hp=0, sp=0, dp=0, hyw=0, Lfx=.05, Rfx=-.05, Lfz=0, Rfz=0, Lfy=24, Rfy=-24, Lf=128, Rf=128, Lo=26, Ro=26, Le=74, Re=74, At=-18, Aw=0, curl=.45)
T = 4.; PRONE = lay(build(T, F30(T), dict(UPR, sp=loopk(T, 0, (1., 1, 0)), dy=loopk(T, 0, (5, 1, 1))), True))
T = 1.30; w = lambda b, a, k=1, o=0.: cyc(T, lambda p: b + a * math.cos(2 * pi * k * (p - o))); lift = lambda o: cyc(T, lambda p: .02 + .26 * (.5 - .5 * math.cos(2 * pi * (p - o))) ** 1.6)
CRAWL = lay(build(T, F30(T), dict(UPR, hr=w(0, 7, 1, .25), sr=w(0, -9, 1, .25), sy=w(0, 6, 1, .1), Lfl=lift(0.), Rfl=lift(.5), Lfx=w(.10, -.07, 1, 0.), Rfx=w(-.10, -.07, 1, 0.), Lf=w(130, 22, 1, .0), Rf=w(130, 22, 1, .5), Le=w(70, -22, 1, 0.), Re=w(70, -22, 1, .5)), True)); CRAWL.v = .75
AL = [('RY_Crouch', CROUCH), ('RY_CrouchWalk', CWALK), ('RY_Prone', PRONE), ('RY_Crawl', CRAWL)]
def export(out):
    import json, struct
    S = M.j; keep = [i for i, n in enumerate(S['nodes']) if n['name'].startswith(B) or n['name'] == 'Rig']; mp = {o: k for k, o in enumerate(keep)}; nodes = []
    for o in keep:
        n = {k: v for k, v in S['nodes'][o].items() if k in ('name', 'translation', 'rotation', 'scale', 'matrix', 'children')}; ch = [mp[c] for c in n.pop('children', []) if c in mp]
        if ch: n['children'] = ch
        nodes.append(n)
    at = {n['name']: i for i, n in enumerate(nodes)}; buf = bytearray(); views, accs, anims, meta = [], [], [], []
    def put(a, ty, mm=False):
        a = np.asarray(a, '<f4'); views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes)); buf.extend(a.tobytes()); d = dict(bufferView=len(views) - 1, componentType=5126, count=len(a), type=ty)
        if mm: d['min'], d['max'] = [float(a.min())], [float(a.max())]
        accs.append(d); return len(accs) - 1
    for nm, c in AL:
        F = len(c.G); r, t = c.local(); tm = put(np.linspace(0, c.T, F), 'SCALAR', True); sm, chn = [], []
        for k, n in enumerate(M.names):
            if n not in at or n == 'Rig': continue
            q = qn(r[:, k]).copy()
            for i in range(1, F):
                if (q[i] * q[i - 1]).sum() < 0: q[i] = -q[i]
            q[-1] = q[0] if (q[-1] * q[0]).sum() > 0 else -q[0]; sm.append(dict(input=tm, output=put(q, 'VEC4'), interpolation='LINEAR')); chn.append(dict(sampler=len(sm) - 1, target=dict(node=at[n], path='rotation')))
        h = t[:, I['Hips']].copy(); h[-1] = h[0]; sm.append(dict(input=tm, output=put(h, 'VEC3'), interpolation='LINEAR')); chn.append(dict(sampler=len(sm) - 1, target=dict(node=at[B + 'Hips'], path='translation'))); anims.append(dict(name=nm, samplers=sm, channels=chn)); m = dict(name=nm, loop=True, duration=round(c.T, 4))
        if hasattr(c, 'v'): m['speed'] = c.v
        meta.append(m)
    par = {c for n in nodes for c in n.get('children', [])}; j = dict(asset=dict(version='2.0', generator='Nexus royale stances'), scene=0, scenes=[dict(nodes=[i for i in range(len(nodes)) if i not in par])], nodes=nodes, animations=anims, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); buf += b'\0' * (-len(buf) % 4)
    open(out + '/NX_Royale.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(buf)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(buf), b'BIN\0') + bytes(buf)); json.dump(dict(private=True, prefix='RY_', clips=meta), open(out + '/NX_Royale.json', 'w'), indent=1)
if __name__ == '__main__':
    export(sys.argv[1])
    for n, c in AL: p = c.pos(); print(n, len(c.G), 'reach', round(float(getattr(c, 'reach', 0)), 3), 'lowest', round(float(p[..., 1][:, 1:].min()), 3), 'head', round(float(p[:, I['Head'], 1].mean()), 2))
