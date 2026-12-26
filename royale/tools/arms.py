"""The arms and things of the battle royale: shapes, one small atlas, sounds. All drawn here from scratch, none after a real or known model.  python3 royale/tools/arms.py
Every arm lies along +z (muzzle), +y up, with the origin in the middle of the grip; `points` tells the engine where muzzle, left hand and magazine are."""
import json, math, os, struct, sys, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../assets'; os.makedirs(O + '/models', exist_ok=True); os.makedirs(O + '/sounds', exist_ok=True); P = lambda *q: np.array(q, float); pi = math.pi
# ---------------------------------------------------------------- atlas: 4 x 4 surfaces of 128 px: colour, and occlusion-roughness-metal
SURF = dict(polymer=((.075, .08, .09), .62, .0), steel=((.30, .31, .33), .34, .95), dark=((.13, .135, .15), .40, .85), wood=((.30, .15, .065), .50, .0), sand=((.50, .41, .27), .68, .0), olive=((.20, .24, .13), .70, .0), orange=((.85, .27, .03), .45, .0), cyan=((.03, .50, .62), .40, .0),
            white=((.80, .80, .78), .55, .0), red=((.62, .05, .04), .50, .0), brass=((.65, .45, .16), .30, .95), rubber=((.035, .035, .04), .88, .0), violet=((.20, .08, .36), .5, .0), canvas=((.28, .27, .20), .92, .0), glass=((.02, .10, .14), .08, .3), skin=((.62, .50, .36), .85, .0)); NAMES = list(SURF); C = 128
def atlas():
    A = np.zeros((4 * C, 4 * C, 3), 'f4'); B = np.zeros((4 * C, 4 * C, 3), 'f4'); r = np.random.default_rng(5)
    for i, n in enumerate(NAMES):
        col, ro, me = SURF[n]; g = cv2.GaussianBlur(r.standard_normal((C, C)).astype('f4'), (0, 0), 1.2, borderType=cv2.BORDER_REFLECT); g /= g.std(); b = cv2.GaussianBlur(r.standard_normal((C, C)).astype('f4'), (0, 0), 14, borderType=cv2.BORDER_REFLECT); b /= b.std(); k = 1 + .05 * g + .07 * b
        if n == 'wood': x = np.linspace(0, 1, C)[:, None]; k = 1 + .22 * np.sin((x * 9 + .35 * b) * 2 * pi) * .6 + .06 * g
        if n == 'canvas': yy, xx = np.mgrid[0:C, 0:C]; k = k + .10 * np.sin(xx * pi / 2) * np.sin(yy * pi / 2)
        y, x = i // 4 * C, i % 4 * C; A[y:y + C, x:x + C] = np.clip(np.array(col) * k[..., None], 0, 1); B[y:y + C, x:x + C] = np.dstack([np.ones((C, C)), np.clip(ro + .05 * b + .03 * g, .05, 1), np.full((C, C), me)])
    s = np.where(A < .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055); cv2.imwrite(O + '/textures/armas.png', (s * 255).round().astype('u1')[..., ::-1]); cv2.imwrite(O + '/textures/armas_orm.png', (B * 255).round().astype('u1')[..., ::-1])
# ---------------------------------------------------------------- shapes
def ears(p):
    ix = list(range(len(p))); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(ix) > 3:
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]
            if cr(p[a], p[b], p[c]) <= 1e-12: continue
            if any(cr(p[a], p[b], p[q]) >= -1e-12 and cr(p[b], p[c], p[q]) >= -1e-12 and cr(p[c], p[a], p[q]) >= -1e-12 for q in ix if q not in (a, b, c)): continue
            out.append((a, b, c)); ix.pop(k); break
        else: break
    out.append(tuple(ix[:3])); return out
class Mesh:
    def __init__(s): s.v, s.n, s.u, s.i, s.k, s.loose = [], [], [], [], 0, []
    def mag(s, f): a = len(s.v); f(); s.loose += range(a, len(s.v))      # pieces that leave the arm when it is loaded
    def part(s, mag): q = type(s)(); k = [j for j in range(len(s.v)) if (j in s.loose) == mag]; q.v = [s.v[j] for j in k]; q.n = [s.n[j] for j in k]; q.u = [s.u[j] for j in k]; o = 0; st = np.cumsum([0] + [len(v) for v in s.v]); [(q.i.append(s.i[j] - st[j] + sum(len(s.v[t]) for t in k[:n]))) for n, j in enumerate(k)]; return q
    def poly(s, mat, pts, n):
        pts = np.asarray(pts, float); n = np.asarray(n, float) / np.linalg.norm(n); a = np.cross([0, 1, 0], n) if abs(n[1]) < .9 else P(1, 0, 0); a /= np.linalg.norm(a); b = np.cross(n, a); c = NAMES.index(mat); uv = np.stack([pts @ a, pts @ b], 1) / .22; uv = 1 - np.abs((uv % 2) - 1)
        s.v.append(pts); s.n.append(np.repeat(n[None], len(pts), 0)); s.u.append((uv * .94 + .03 + np.array([c % 4, c // 4])) / 4); s.i.append(np.array([(0, j, j + 1) for j in range(1, len(pts) - 1)]) + s.k); s.k += len(pts)
    def cut(s, mat, prof, x0, x1, bev=.0025, taper=0.):
        """side view (z, y) given counter-clockwise when seen from her left (+x), extruded from x0 to x1 with chamfers"""
        p = np.asarray(prof, float); a2 = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
        if a2 > 0: p = p[::-1]
        d = np.roll(p, -1, 0) - p; L = np.linalg.norm(d, axis=1, keepdims=True); no = np.stack([-d[:, 1], d[:, 0]], 1) / L; m = no + np.roll(no, 1, 0); m /= np.maximum((m * no).sum(1, keepdims=True), .35); q = p - m * bev; tri = ears([tuple(k) for k in q[::-1]]); q3 = q[::-1]
        for x, sg in ((x1, 1), (x0, -1)):
            for t in tri: tt = t if sg < 0 else t[::-1]; s.poly(mat, [P(x, q3[j][1], q3[j][0]) for j in tt], (sg, 0, 0))
        N = len(p)
        for i in range(N):
            j = (i + 1) % N; n = P(0, no[i][1], no[i][0]); a, b, qa, qb = p[i], p[j], q[i], q[j]
            s.poly(mat, [P(x0 + bev, a[1], a[0]), P(x0 + bev, b[1], b[0]), P(x1 - bev, b[1], b[0]), P(x1 - bev, a[1], a[0])], n)
            s.poly(mat, [P(x1 - bev, a[1], a[0]), P(x1 - bev, b[1], b[0]), P(x1, qb[1], qb[0]), P(x1, qa[1], qa[0])], n + P(1, 0, 0)); s.poly(mat, [P(x0, qa[1], qa[0]), P(x0, qb[1], qb[0]), P(x0 + bev, b[1], b[0]), P(x0 + bev, a[1], a[0])], n - P(1, 0, 0))
    def box(s, mat, x0, x1, y0, y1, z0, z1, bev=.002): s.cut(mat, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x0, x1, bev)
    def rod(s, mat, x, y, prof, n=14, cap=True):
        """turned part along z: [(z, radius), ...]"""
        a = np.linspace(0, 2 * pi, n + 1)
        for (z0, r0), (z1, r1) in zip(prof[:-1], prof[1:]):
            for k in range(n):
                c = [(math.cos(a[q]), math.sin(a[q])) for q in (k, k + 1)]; q = [P(x + c[0][0] * r0, y + c[0][1] * r0, z0), P(x + c[1][0] * r0, y + c[1][1] * r0, z0), P(x + c[1][0] * r1, y + c[1][1] * r1, z1), P(x + c[0][0] * r1, y + c[0][1] * r1, z1)]; sl = (r0 - r1); dz = z1 - z0; m = (a[k] + a[k + 1]) / 2
                if abs(dz) < 1e-6: s.poly(mat, q if r0 > r1 else q, (0, 0, 1 if r0 > r1 else -1)); continue
                k0 = s.k; s.poly(mat, q, (math.cos(m) * abs(dz), math.sin(m) * abs(dz), sl)); nn = [P(cc[0] * abs(dz), cc[1] * abs(dz), sl) for cc in (c[0], c[1], c[1], c[0])]; s.n[-1] = np.array([v / np.linalg.norm(v) for v in nn])
        if cap:
            for (z, r), sg in ((prof[0], -1), (prof[-1], 1)): ring = [P(x + math.cos(t) * r, y + math.sin(t) * r, z) for t in a[:-1]]; s.poly(mat, ring if sg > 0 else ring[::-1], (0, 0, sg))
    def pack(s):
        v, n, u, i = np.concatenate(s.v), np.concatenate(s.n), np.concatenate(s.u), np.concatenate(s.i); t = v[i]; g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ok = np.linalg.norm(g, axis=1) > 1e-12; i, g = i[ok], g[ok]; f = (g * n[i[:, 0]]).sum(1) < 0; i[f] = i[f][:, ::-1]; return v, n, u, i
def grip(m, mat, y=0, back=.0): m.cut(mat, [(-.026 + back, -.082), (.012 + back, -.086), (.030, .030), (-.022, .030)], -.0145, .0145, .004)
def guard(m, y=.03, z=.078): m.cut('polymer', [(.028, y - .040), (z, y - .034), (z + .004, y), (z - .004, y), (z - .007, y - .028), (.030, y - .034)], -.005, .005, .0012); m.cut('steel', [(.040, y - .024), (.045, y - .025), (.050, y), (.040, y)], -.003, .003, .0008)
def rail(m, y, z0, z1): m.box('dark', -.0105, .0105, y, y + .006, z0, z1, .001); [m.box('dark', -.0105, .0105, y + .006, y + .010, z, z + .006, .0008) for z in np.arange(z0 + .002, z1 - .006, .0115)]
def sights(m, y, z0, z1): m.box('dark', -.012, -.006, y, y + .017, z0, z0 + .008, .001); m.box('dark', .006, .012, y, y + .017, z0, z0 + .008, .001); m.box('dark', -.0018, .0018, y, y + .017, z1, z1 + .007, .0006); m.box('orange', -.0014, .0014, y + .013, y + .0175, z1 - .0006, z1 + .001, .0003)
def dot(m, y, z): m.box('polymer', -.017, .017, y, y + .010, z - .028, z + .028, .002); [m.box('polymer', x, x + .004, y + .010, y + .042, z - .012, z + .020, .001) for x in (-.017, .013)]; m.box('polymer', -.017, .017, y + .040, y + .045, z - .012, z + .020, .001); m.box('glass', -.013, .013, y + .011, y + .040, z + .010, z + .0115, .0003)
def pistol():      # Chispa: square slide with a cyan charge window
    m = Mesh(); grip(m, 'polymer'); m.cut('polymer', [(-.030, .022), (.120, .022), (.124, .040), (-.034, .040)], -.0135, .0135); guard(m, .024, .070); m.cut('dark', [(-.040, .040), (.128, .040), (.132, .046), (.128, .068), (-.034, .068), (-.042, .060)], -.0125, .0125, .003); [m.box('steel', x, x + .0012, .044, .064, z, z + .003, .0004) for x in (-.0133, .0121) for z in np.arange(-.032, -.008, .006)]
    [m.box('cyan', x, x + .0012, .049, .058, .020, .070, .0004) for x in (-.0133, .0121)]; m.rod('steel', 0, .054, [(.125, .0065), (.146, .0065), (.146, .0045)]); sights(m, .068, -.034, .118); m.mag(lambda: (m.cut('rubber', [(-.024, -.090), (.014, -.094), (.013, -.084), (-.025, -.080)], -.0155, .0155), m.cut('dark', [(-.018, -.084), (.009, -.087), (.022, .020), (-.014, .020)], -.0085, .0085, .002))); return m, dict(muzzle=(0, .054, .15), left=(.018, -.012, .012), mag=(0, -.08, 0), hold='pistol')
def smg():         # Avispa: short bullpup-like body, curved magazine ahead of the guard, orange stripe
    m = Mesh(); grip(m, 'polymer'); m.cut('polymer', [(-.150, .028), (.200, .028), (.214, .050), (.200, .088), (-.060, .088), (-.150, .076)], -.021, .021, .005); guard(m, .030, .076); m.mag(lambda: m.cut('dark', [(.090, -.115), (.122, -.105), (.118, .030), (.082, .030), (.080, -.040)], -.011, .011, .003)); m.cut('orange', [(-.140, .058), (.195, .064), (.195, .070), (-.140, .064)], -.0222, .0222, .0006)
    m.rod('dark', 0, .062, [(.20, .015), (.285, .015), (.292, .011), (.318, .011), (.318, .006)]); [m.box('steel', -.0155, .0155, .058, .066, z, z + .006, .001) for z in (.222, .240, .258)]; rail(m, .088, -.05, .18); dot(m, .098, .03); m.cut('polymer', [(-.255, -.010), (-.240, -.012), (-.236, .040), (-.150, .036), (-.150, .050), (-.236, .066), (-.240, .082), (-.255, .082)], -.012, .012, .003); m.cut('rubber', [(-.262, -.012), (-.254, -.012), (-.254, .084), (-.262, .084)], -.014, .014, .003); m.cut('polymer', [(.150, -.035), (.172, -.040), (.180, .028), (.148, .028)], -.012, .012, .004)
    return m, dict(muzzle=(0, .062, .322), left=(.0, -.008, .162), mag=(0, -.05, .10), hold='long')
def rifle(): 	   # Quebracho: wooden handguard and stock over a square steel body
    m = Mesh(); grip(m, 'wood'); m.cut('dark', [(-.130, .030), (.195, .030), (.195, .062), (.185, .092), (-.115, .092), (-.130, .075)], -.0195, .0195, .004); guard(m, .032, .078); m.mag(lambda: m.cut('dark', [(.088, -.150), (.128, -.138), (.122, -.060), (.122, .032), (.076, .032), (.076, -.040)], -.0125, .0125, .003)); m.mag(lambda: [m.cut('steel', [(.086 + k * .0, -.13 + k * .035), (.124, -.122 + k * .035), (.124, -.118 + k * .035), (.086, -.126 + k * .035)], -.0132, .0132, .0004) for k in range(4)])
    m.cut('wood', [(.195, .030), (.390, .036), (.392, .070), (.380, .080), (.195, .088)], -.0215, .0215, .006); [m.box('dark', x, x + .0016, .050, .062, z, z + .026, .0005) for x in (-.0226, .0210) for z in (.225, .265, .305, .345)]; m.rod('steel', 0, .066, [(.39, .0088), (.525, .0088), (.525, .013), (.560, .013), (.566, .010), (.566, .005)]); m.rod('dark', 0, .084, [(.38, .0060), (.470, .0060)], 10); m.cut('dark', [(.458, .060), (.474, .060), (.470, .110), (.462, .110)], -.005, .005, .001); rail(m, .092, -.10, .18); dot(m, .102, .04)
    m.cut('wood', [(-.345, -.055), (-.130, .032), (-.130, .078), (-.200, .080), (-.345, .068)], -.0175, .0175, .006); m.cut('rubber', [(-.358, -.058), (-.344, -.056), (-.344, .070), (-.358, .070)], -.0185, .0185, .003); m.box('steel', .0195, .031, .070, .080, .02, .034, .002); return m, dict(muzzle=(0, .066, .57), left=(0, .020, .285), mag=(0, -.08, .10), hold='long')
def carbine():     # Tero: pale polymer, straight lines, long top rail; accurate, slower
    m = Mesh(); grip(m, 'polymer'); m.cut('sand', [(-.110, .028), (.170, .028), (.205, .050), (.205, .094), (-.095, .094), (-.110, .080)], -.0195, .0195, .005); guard(m, .030, .078); m.mag(lambda: m.cut('polymer', [(.094, -.118), (.132, -.112), (.122, .030), (.080, .030)], -.012, .012, .003)); m.cut('sand', [(.205, .042), (.440, .050), (.440, .086), (.205, .092)], -.019, .019, .007)
    [m.box('polymer', x, x + .0016, .058, .078, z, z + .034, .0005) for x in (-.0200, .0184) for z in (.225, .275, .325, .375)]; m.rod('dark', 0, .069, [(.44, .0085), (.56, .0085), (.56, .0125), (.625, .0125), (.625, .006)]); rail(m, .094, -.09, .43); m.rod('polymer', 0, .128, [(-.075, .021), (-.045, .021), (-.035, .0165), (.045, .0165), (.055, .024), (.090, .024)], 18); m.rod('glass', 0, .128, [(.0905, .021), (.091, .001)], 18, False); m.rod('glass', 0, .128, [(-.0758, .001), (-.0755, .018)], 18, False); [m.box('dark', -.010, .010, .103, .114, z, z + .014, .002) for z in (-.030, .030)]
    m.cut('sand', [(-.325, -.030), (-.300, -.034), (-.270, .034), (-.110, .036), (-.110, .078), (-.325, .080)], -.016, .016, .005); m.cut('rubber', [(-.337, -.032), (-.324, -.032), (-.324, .082), (-.337, .082)], -.0175, .0175, .003); return m, dict(muzzle=(0, .069, .63), left=(0, .026, .31), mag=(0, -.06, .105), hold='long')
def sniper():      # Lechuza: long barrel, bolt, big glass, olive skeleton stock
    m = Mesh(); grip(m, 'rubber'); m.cut('olive', [(-.120, .020), (.330, .034), (.345, .058), (.330, .070), (-.120, .070)], -.021, .021, .006); m.rod('dark', 0, .078, [(-.110, .0165), (.230, .0165), (.240, .012), (.430, .0105), (.760, .0092), (.760, .0155), (.840, .0155), (.846, .012), (.846, .006)], 16); [m.box('rubber', -.0165, .0165, .070, .086, z, z + .010, .001) for z in (.775, .800, .822)]; guard(m, .022, .074); m.mag(lambda: m.cut('polymer', [(.090, -.045), (.150, -.040), (.150, .026), (.086, .024)], -.0125, .0125, .003))
    m.rod('steel', 0, 0, [(0, .001), (.001, .001)], 3, False); m.box('steel', -.060, -.014, .072, .082, -.030, -.020, .002); m.rod('steel', -.066, .077, [(-.036, .004), (-.032, .0095), (-.018, .0095), (-.014, .004)], 12)
    m.rod('polymer', 0, .134, [(-.120, .023), (-.075, .023), (-.060, .0165), (.080, .0165), (.110, .030), (.175, .030)], 20); m.rod('glass', 0, .134, [(.1755, .027), (.176, .001)], 20, False); m.rod('glass', 0, .134, [(-.1208, .001), (-.1205, .020)], 20, False); m.rod('polymer', 0, .134, [(-.01, .0215), (.022, .0215)], 14); m.box('polymer', -.0105, .0105, .150, .163, -.004, .016, .002); [m.box('dark', -.011, .011, .092, .120, z, z + .016, .002) for z in (-.050, .060)]
    m.cut('olive', [(-.400, -.060), (-.370, -.062), (-.330, .006), (-.120, .022), (-.120, .068), (-.180, .070), (-.215, .046), (-.330, .042), (-.365, .010), (-.372, .086), (-.400, .086)], -.016, .016, .005); m.cut('olive', [(-.330, .038), (-.205, .044), (-.200, .092), (-.325, .096)], -.015, .015, .005); m.cut('rubber', [(-.413, -.062), (-.399, -.062), (-.399, .088), (-.413, .088)], -.018, .018, .003); return m, dict(muzzle=(0, .078, .85), left=(0, .020, .27), mag=(0, -.03, .12), hold='long')
def shotgun():     # Tranquera: thick tube, ribbed pump, red shells on the side
    m = Mesh(); grip(m, 'wood'); m.cut('steel', [(-.120, .028), (.160, .028), (.165, .080), (-.090, .086), (-.120, .070)], -.0205, .0205, .005); guard(m, .030, .080); m.rod('dark', 0, .070, [(.160, .0140), (.520, .0140), (.520, .0165), (.535, .0165), (.535, .010)], 16); m.rod('dark', 0, .040, [(.160, .0125), (.470, .0125), (.478, .0145), (.492, .0145)], 16); m.box('dark', -.004, .004, .040, .072, .455, .468, .001)
    m.rod('wood', 0, .042, [(.225, .0205), (.232, .0235), (.375, .0235), (.382, .0205)], 14); [m.rod('rubber', 0, .042, [(z, .0243), (z + .008, .0243)], 14) for z in np.arange(.246, .365, .020)]; [m.rod('red', .0265, y, [(-.02, .0095), (.036, .0095)], 10) for y in (.036, .057)]; [m.rod('brass', .0265, y, [(.036, .0102), (.046, .0102)], 10) for y in (.036, .057)]; [m.rod('red', .0265, y, [(.052, .0095), (.108, .0095)], 10) for y in (.036, .057)]; [m.rod('brass', .0265, y, [(.108, .0102), (.118, .0102)], 10) for y in (.036, .057)]; m.box('orange', -.002, .002, .084, .092, .512, .518, .0006)
    m.cut('wood', [(-.340, -.060), (-.120, .028), (-.120, .072), (-.340, .052)], -.0185, .0185, .007); m.cut('rubber', [(-.353, -.062), (-.339, -.062), (-.339, .054), (-.353, .054)], -.0195, .0195, .003); return m, dict(muzzle=(0, .070, .54), left=(0, .018, .305), mag=(0, .02, .10), hold='long')
def lmg():         # Zonda: box of belt below, finned barrel, carrying handle
    m = Mesh(); grip(m, 'polymer'); m.cut('dark', [(-.150, .026), (.215, .026), (.225, .050), (.215, .100), (-.130, .104), (-.150, .085)], -.0245, .0245, .005); guard(m, .028, .078); m.mag(lambda: m.cut('olive', [(.070, -.130), (.205, -.130), (.205, .024), (.070, .024)], -.052, .030, .006)); m.cut('steel', [(.075, .024), (.200, .024), (.180, .070), (.095, .070)], .020, .031, .002); [m.rod('brass', .036, .050, [(z, .0042), (z + .0001, .0042)], 8) for z in (.10,)]
    m.rod('dark', 0, .070, [(.215, .0145), (.600, .0115), (.600, .0165), (.680, .0165), (.680, .008)], 16); [m.rod('steel', 0, .070, [(z, .0265), (z + .005, .0265)], 16) for z in np.arange(.235, .455, .0165)]; m.rod('dark', 0, .034, [(.215, .008), (.500, .008)], 10); m.box('dark', -.005, .005, .030, .070, .490, .503, .001); [m.box('steel', x, x + .009, .008, .019, .270, .485, .002) for x in (-.022, .013)]; m.box('dark', -.024, .024, .008, .032, .470, .492, .002); m.cut('polymer', [(.045, .104), (.055, .104), (.062, .142), (.170, .142), (.176, .104), (.186, .104), (.180, .154), (.052, .154)], -.009, .009, .003); sights(m, .154, .055, .165)
    m.cut('polymer', [(-.360, -.045), (-.330, -.048), (-.290, .026), (-.150, .030), (-.150, .092), (-.360, .092)], -.019, .019, .006); m.cut('rubber', [(-.374, -.047), (-.359, -.047), (-.359, .094), (-.374, .094)], -.021, .021, .003); return m, dict(muzzle=(0, .070, .685), left=(0, .016, .33), mag=(0, -.07, .14), hold='long')
def knife():       # Facon: wide curved blade, wrapped handle
    m = Mesh(); m.cut('wood', [(-.062, -.012), (.050, -.012), (.052, .012), (-.058, .014), (-.066, .004)], -.010, .010, .004); [m.box('brass', -.0108, .0108, -.013, .0145, z, z + .005, .001) for z in (-.045, -.015, .015)]; m.cut('brass', [(.050, -.028), (.058, -.030), (.060, .024), (.050, .022)], -.011, .011, .002); m.cut('steel', [(.060, -.014), (.180, -.017), (.262, .002), (.310, .030), (.236, .022), (.060, .016)], -.0028, .0028, .0022); return m, dict(muzzle=(0, .01, .30), left=(.03, -.02, .02), mag=(0, 0, 0), hold='knife')
def grenade():     # Granizo: faceted can with orange band
    m = Mesh(); m.rod('olive', 0, 0, [(-.052, .020), (-.040, .031), (.034, .031), (.046, .020)], 8); m.rod('orange', 0, 0, [(-.008, .0318), (.004, .0318)], 8); m.rod('steel', 0, 0, [(.046, .011), (.066, .011), (.070, .007)], 10); m.cut('steel', [(.060, .008), (.072, .010), (.040, .040), (-.030, .044), (-.030, .040), (.038, .035)], -.005, .005, .001); return m, dict(muzzle=(0, 0, 0), left=(.03, 0, 0), mag=(0, 0, 0), hold='throw')
def ammo(mat):
    def f(): m = Mesh(); m.cut('canvas' if mat != 'red' else 'polymer', [(-.075, 0), (.075, 0), (.075, .085), (-.075, .085)], -.050, .050, .005); m.cut(mat, [(-.076, .030), (.076, .030), (.076, .055), (-.076, .055)], -.0512, .0512, .001); m.box('polymer', -.052, .052, .085, .095, -.077, .077, .003); m.box('dark', -.012, .012, .090, .106, -.030, .030, .003); return m, dict(hold='item')
    return f
def bandage(): m = Mesh(); m.rod('white', 0, .032, [(-.045, .010), (-.045, .032), (.045, .032), (.045, .010)], 18); m.box('red', -.010, .010, .061, .0655, -.018, .018, .0008); return m, dict(hold='item')
def kit(): m = Mesh(); m.cut('red', [(-.13, 0), (.13, 0), (.13, .155), (-.13, .155)], -.055, .055, .010); m.box('white', -.0565, .0565, .060, .095, -.052, .052, .001); m.box('white', -.0565, .0565, .030, .125, -.0175, .0175, .001); m.cut('polymer', [(-.05, .155), (-.038, .155), (-.034, .178), (.034, .178), (.038, .155), (.05, .155), (.044, .190), (-.044, .190)], -.010, .010, .003); return m, dict(hold='item')
def vest(mat):
    def f():
        m = Mesh(); f1 = [(-.19, .0), (.19, .0), (.20, .20), (.15, .30), (.14, .40), (.085, .42), (.06, .33), (-.06, .33), (-.085, .42), (-.14, .40), (-.15, .30), (-.20, .20)]; m.cut(mat, f1, .055, .095, .010); m.cut(mat, f1, -.095, -.055, .010); [m.cut('polymer', [(s * .17, .05), (s * .19, .05), (s * .19, .19), (s * .17, .19)], -.06, .06, .004) for s in (-1, 1)]; [m.cut('polymer', [(z, .05), (z + .085, .05), (z + .085, .145), (z, .145)], .094, .122, .006) for z in (-.145, -.043, .060)]; m.cut('orange' if mat == 'violet' else 'dark', [(-.07, .215), (.07, .215), (.07, .255), (-.07, .255)], .094, .099, .001); return m, dict(hold='item')
    return f
def helmet(mat):
    def f():
        m = Mesh(); q = [P(0, 0, 0)]; n = 20; R = 6; ring = []
        for j in range(R + 1): t = j / R * pi / 2; ring.append([P(.118 * math.cos(t) * math.cos(a), .05 + .125 * math.sin(t), .142 * math.cos(t) * math.sin(a)) for a in np.linspace(0, 2 * pi, n + 1)])
        ring.insert(0, [v - P(0, .055 if v[2] < .06 else .018, 0) for v in ring[0]])
        for a, b in zip(ring[:-1], ring[1:]):
            for k in range(n):
                c = (a[k] + a[k + 1] + b[k] + b[k + 1]) / 4 - P(0, .04, 0); s_ = [a[k], a[k + 1], b[k + 1], b[k]]; m.poly(mat, s_, c); m.n[-1] = np.array([(lambda w: w / np.linalg.norm(w))((v - P(0, .05, 0)) * P(1 / .118, 1 / .125, 1 / .142) + P(0, 1e-4, 0)) for v in s_]); m.poly('rubber', [v * P(.95, 1, .95) - P(0, .004, 0) for v in s_][::-1], -c)
        m.box('dark', -.022, .022, .075, .110, .128, .146, .003); [m.box('dark', x, x + .010, .045, .085, -.040, .050, .003) for x in (-.124, .114)]; return m, dict(hold='item')
    return f
# ---- packs: soft bodies sewn from panels. x away from her back, y up, z from side to side; the straps go round her shoulders
class Soft(Mesh):
    def sheet(s, mat, G, out=None):
        """rows x columns x 3 with smooth normals"""
        G = np.asarray(G, float); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0)
        if np.allclose(G[:, 0], G[:, -1]): du[:, 0] = du[:, -1] = (G[:, 1] - G[:, -2]) / 2
        n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        if ((G - (G.mean((0, 1)) if out is None else out)) * n).sum(2).mean() < 0: n = -n
        for j in range(G.shape[0] - 1):
            for k in range(G.shape[1] - 1):
                q = [(j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)]; m = n[[a[0] for a in q], [a[1] for a in q]].mean(0)
                if np.linalg.norm(m) < 1e-6: continue
                s.poly(mat, [G[a] for a in q], m); s.n[-1] = np.array([n[a] if np.linalg.norm(n[a]) > .5 else m / np.linalg.norm(m) for a in q])
    def pillow(s, mat, c, h, e=.42, bulge=.0, lumps=.006, nu=22, nv=12, taper=0., seed=0):
        """a stuffed bag: centre, half sizes; e: 1 round, small square; taper: narrower at the top"""
        sg = lambda v, k: np.sign(v) * np.abs(v) ** k; G = []
        for v in np.linspace(-pi / 2, pi / 2, nv + 1):
            row = []
            for u in np.linspace(0, 2 * pi, nu + 1):
                x, z, y = sg(math.cos(v), e) * sg(math.cos(u), e), sg(math.cos(v), e) * sg(math.sin(u), e), sg(math.sin(v), e); w = 1 - taper * max(0, y); f = lumps * (math.sin(5.1 * z + 7 * y + seed) * math.cos(6.3 * y - 2 * x + seed * 2) + .6 * math.sin(11 * y + 4 * z * x + seed))
                row.append(P(c[0] + h[0] * x * w * (1 + bulge * (1 - y * y) * (1 - z * z)) + f * x, c[1] + h[1] * y, c[2] + h[2] * z * w + f * z * .7))
            G.append(row)
        s.sheet(mat, G, P(*c))
    def tube(s, mat, pts, r, n=6, flat=1., side=None):
        """a cord or a strap along points; flat < 1: a band, thin across `side` x direction"""
        side = side or ((0, 0, 1) if flat < 1 else (1, 0, 0)); q = np.asarray(pts, float); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); G = []
        for a, t in zip(q, d): b = np.asarray(side, float); b = b - t * (b @ t); b /= np.linalg.norm(b); c = np.cross(t, b); G.append([a + r * (b * math.cos(k) + c * flat * math.sin(k)) for k in np.linspace(0, 2 * pi, n + 1)])
        G = np.array(G); du = G - q[:, None]; nrm = du / np.linalg.norm(du, axis=2, keepdims=True)
        for j in range(len(G) - 1):
            for k in range(n): a = [(j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)]; m = sum(nrm[t] for t in a); s.poly(mat, [G[t] for t in a], m); s.n[-1] = np.array([nrm[t] for t in a])
def curve(pts, n=5):      # smooth through the points (Catmull-Rom)
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); return [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [p[-2]]
def straps(m, mat, trim, y, w=.026):
    for z in (-1, 1): m.tube(mat, curve([(-.055, y - .02, .060 * z), (-.095, y + .055, .075 * z), (-.170, y + .068, .092 * z), (-.252, y + .005, .098 * z), (-.274, y - .10, .112 * z), (-.232, y - .21, .142 * z), (-.120, y - .285, .138 * z), (-.050, y - .30, .100 * z)], 4), w, 8, .24); m.box(trim, -.290, -.270, y - .125, y - .095, .112 * z - .024, .112 * z + .024, .003)
def zipper(m, pts, trim): m.tube('dark', curve(pts, 4), .0042, 5); a = P(*pts[-1]); m.box(trim, a[0] - .002, a[0] + .008, a[1] - .040, a[1], a[2] - .005, a[2] + .005, .0015)
def loop(m, mat, y): m.tube(mat, curve([(-.045, y, -.035), (-.040, y + .035, -.022), (-.040, y + .035, .022), (-.045, y, .035)], 4), .008, 6, .5, (1, 0, 0))
def pack1():      # day pack: sand canvas, one round pocket, orange zips
    m = Soft(); m.pillow('sand', (0, .19, 0), (.085, .185, .135), .50, .10, .004, taper=.20); m.pillow('canvas', (.082, .115, 0), (.040, .085, .100), .50, .15, .003, 18, 9, seed=2); m.pillow('canvas', (.050, .035, 0), (.075, .040, .137), .45, 0, .002, 20, 6, seed=4)
    zipper(m, [(.035, .14, -.137), (.050, .27, -.125), (.050, .352, -.060), (.050, .362, .02), (.050, .335, .085), (.050, .25, .126)], 'orange'); zipper(m, [(.105, .165, -.088), (.115, .188, -.04), (.117, .192, .02), (.108, .175, .082)], 'orange'); m.box('orange', .084, .090, .235, .262, -.026, .026, .002); straps(m, 'canvas', 'orange', .335); loop(m, 'orange', .36); return m, dict(hold='item')
def pack2():      # field pack: olive, lid with buckles, side pockets, rolled mat underneath
    m = Soft(); m.pillow('olive', (0, .205, 0), (.100, .200, .150), .42, .10, .005, taper=.10); m.pillow('canvas', (.010, .385, 0), (.118, .048, .160), .45, 0, .003, 22, 7, seed=1); m.pillow('olive', (.105, .130, 0), (.045, .100, .112), .42, .12, .004, 18, 9, seed=3)
    for z in (-1, 1): m.pillow('canvas', (.040, .125, .146 * z), (.055, .088, .032), .45, .1, .003, 14, 8, seed=5); m.tube('dark', curve([(.118, .37, .070 * z), (.128, .30, .070 * z), (.142, .235, .070 * z), (.152, .16, .070 * z), (.148, .075, .070 * z), (.115, .03, .070 * z)], 3), .012, 6, .3); m.box('polymer', .140, .154, .222, .252, .070 * z - .018, .070 * z + .018, .003); m.box('steel', .152, .156, .230, .244, .070 * z - .010, .070 * z + .010, .001)
    a = np.linspace(0, 2 * pi, 15); m.sheet('polymer', [[(.045 + r * math.cos(t), -.030 + r * math.sin(t), z) for t in a] for z, r in ((-.190, .002), (-.190, .034), (-.182, .045), (-.02, .046), (.02, .046), (.182, .045), (.190, .034), (.190, .002))], P(.045, -.03, 0)); [m.tube('sand', [(.045 + .049 * math.cos(t), -.030 + .049 * math.sin(t), z) for t in a], .008, 5, .4) for z in (-.10, .10)]
    zipper(m, [(.135, .205, -.095), (.150, .222, -.03), (.150, .222, .03), (.138, .205, .092)], 'sand'); m.box('sand', .148, .152, .115, .150, -.030, .030, .002); straps(m, 'olive', 'polymer', .355, .030); loop(m, 'dark', .425); return m, dict(hold='item')
def pack3():      # Aether pack: violet body under hard dark plates, light line, two canisters
    m = Soft(); m.pillow('violet', (0, .215, 0), (.108, .215, .155), .36, .08, .003, taper=.12); m.cut('polymer', [(-.110, .055), (.110, .055), (.125, .10), (.125, .30), (.085, .385), (-.085, .385), (-.125, .30), (-.125, .10)], .085, .132, .016); m.cut('dark', [(-.078, .085), (.078, .085), (.090, .115), (.090, .235), (.060, .275), (-.060, .275), (-.090, .235), (-.090, .115)], .125, .150, .010)
    m.tube('cyan', curve([(.136, .345, -.066), (.136, .300, -.104), (.136, .200, -.108), (.136, .105, -.104)], 3), .0055, 6); m.tube('cyan', curve([(.136, .345, .066), (.136, .300, .104), (.136, .200, .108), (.136, .105, .104)], 3), .0055, 6); m.box('cyan', .149, .153, .165, .195, -.040, .040, .002); [m.box('steel', .149, .152, y, y + .006, -.045, .045, .001) for y in (.215, .230, .245)]
    for z in (-1, 1):
        t = np.linspace(0, 2 * pi, 13); m.sheet('dark', [[(.062 + r * math.cos(k), y, .158 * z + r * math.sin(k)) for k in t] for y, r in ((.045, .002), (.045, .027), (.055, .033), (.225, .033), (.240, .027), (.240, .016), (.262, .016), (.262, .002))], P(.062, .14, .158 * z)); m.sheet('cyan', [[(.062 + .0342 * math.cos(k), y, .158 * z + .0342 * math.sin(k)) for k in t] for y in (.170, .182)], P(.062, .176, .158 * z)); m.box('polymer', .020, .100, .095, .125, .135 * z - .020, .135 * z + .020, .004)
    m.pillow('polymer', (.005, .420, 0), (.085, .032, .130), .40, 0, .001, 18, 6, seed=7); straps(m, 'polymer', 'cyan', .370, .031); loop(m, 'polymer', .445); return m, dict(hold='item')
def dummy():       # practice target: a stuffed torso on a post, no face
    m = Mesh(); m.cut('polymer', [(-.26, 0), (.26, 0), (.26, .05), (-.26, .05)], -.26, .26, .01)
    def turned(mat, prof, sx=1., n=18):
        k0 = m.k; m2 = Mesh(); m2.rod(mat, 0, 0, prof, n)
        for v, no, u, i in zip(m2.v, m2.n, m2.u, m2.i): V = np.stack([v[:, 0] * sx, v[:, 2], -v[:, 1]], 1); N = np.stack([no[:, 0] / sx, no[:, 2], -no[:, 1]], 1); m.v.append(V); m.n.append(N / np.linalg.norm(N, axis=1, keepdims=True)); m.u.append(u); m.i.append(i + k0)
        m.k = k0 + m2.k
    turned('steel', [(.05, .035), (.82, .035)]); turned('skin', [(.80, .10), (.84, .145), (1.02, .135), (1.22, .158), (1.36, .150), (1.44, .085), (1.47, .055), (1.52, .052)], 1.28); turned('skin', [(1.50, .060), (1.545, .088), (1.62, .102), (1.70, .096), (1.76, .068), (1.785, .02)], .92); [turned('red', [(y, r), (y + .02, r)], 1.28) for y, r in ((1.19, .1605),)]
    return m, dict(hold='item')
def shell(): m = Mesh(); m.rod('red', 0, 0, [(-.022, .0098), (.034, .0098), (.036, .008)], 10); m.rod('brass', 0, 0, [(-.034, .0108), (-.031, .0108), (-.022, .0100)], 10); return m, dict(hold='item')
def shield_plate(): m = Mesh(); m.box('steel', -.3, .3, 0, .5, -.01, .01); return m, dict(hold='item')
ITEMS = [('chispa', pistol), ('avispa', smg), ('quebracho', rifle), ('tero', carbine), ('lechuza', sniper), ('tranquera', shotgun), ('zonda', lmg), ('facon', knife), ('granizo', grenade), ('ligera', ammo('cyan')), ('media', ammo('orange')), ('pesada', ammo('olive')), ('cartuchos', ammo('red')), ('venda', bandage), ('botiquin', kit), ('chaleco1', vest('canvas')), ('chaleco2', vest('olive')), ('chaleco3', vest('violet')), ('casco1', helmet('canvas')), ('casco2', helmet('olive')), ('casco3', helmet('violet')), ('mochila1', pack1), ('mochila2', pack2), ('mochila3', pack3), ('blanco', dummy)]
for n, f in [(n, f) for n, f in ITEMS[:7]]: ITEMS.append((n + '_sin', lambda f=f: (lambda r: (r[0].part(False) if r[0].loose else r[0], r[1]))(f())))      # 25..31: without the magazine, for the hands while loading
for n, f in [(n, f) for n, f in ITEMS[:7]]: ITEMS.append((n + '_cargador', lambda f=f: (lambda r: (r[0].part(True), dict(hold='item')))(f()) if f is not shotgun else shell()))      # 32..38: the magazine, or a shell
def models():
    inc = ['// made by royale/tools/arms.py: same order as rules/Items.cs\nstruct ArmInfo { const char* name; int hold; float muzzle[3], left[3], mag[3]; };        // hold: 0 thing, 1 long, 2 pistol, 3 knife, 4 to throw\ninline constexpr ArmInfo kArms[]={']; tot = 0
    with open(O + '/models/armas.bin', 'wb') as f:
        f.write(b'ARM1' + struct.pack('<I', len(ITEMS)))
        for n, fn in ITEMS:
            m, q = fn(); v, no, u, i = m.pack()
            if q['hold'] == 'long': k = v[:, 2] < -.12; v[k, 2] = -.12 + (v[k, 2] + .12) * .74; q['left'] = (*q['left'][:2], q['left'][2] * .93)      # stocks for her arms
            f.write(struct.pack('<II', len(v), i.size)); f.write(np.concatenate([v, no, u], 1).astype('<f4').tobytes()); f.write(i.astype('<u4').tobytes()); tot += len(i); g = lambda k: '{%.4ff,%.4ff,%.4ff}' % tuple(q.get(k, (0, 0, 0))); inc.append('{"%s",%d,%s,%s,%s},' % (n, dict(item=0, long=1, pistol=2, knife=3, throw=4)[q['hold']], g('muzzle'), g('left'), g('mag'))); print(n, len(i), end='  ')
    inc.append('};\n'); open(H + '/../src/arms.inc', 'w').write(''.join(inc)); print('\n', tot, 'triangles', os.path.getsize(O + '/models/armas.bin') // 1024, 'KB')
# ---------------------------------------------------------------- sounds
SR = 44100
def wav(n, x, g=.9):
    import wave; x = np.asarray(x, float); x = x / np.abs(x).max() * g; f = min(200, len(x) // 4); x[-f:] *= np.linspace(1, 0, f); w = wave.open(f'{O}/sounds/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
def sounds():
    r = np.random.default_rng(9); N = lambda t: r.standard_normal(int(t * SR)); T = lambda t: np.arange(int(t * SR)) / SR; E = lambda t, tau: np.exp(-T(t) / tau)
    def shot(L, crack, body, thump, tail, bright, mech=.12):
        t = T(L); x = band(N(L), 900, bright) * np.exp(-t / crack) * 1.6 + band(N(L), 180, 2600) * np.exp(-t / body) * 1.1; f = thump * (1 + 1.6 * np.exp(-t / .012)); x += np.sin(2 * pi * np.cumsum(f) / SR) * np.exp(-t / (body * 1.5)) * 1.5; x = np.tanh(x * 1.7)
        for d, g in ((.031, .30), (.057, .20), (.094, .14), (.143, .09)): k = int(d * SR); x[k:] += band(x, 120, 2200)[:-k] * g
        x += band(N(L), 120, 1500) * np.exp(-t / tail) * .10 * (t > .01); k = int(.045 * SR); c = band(N(.03), 2500, 9000) * E(.03, .004); x[k:k + len(c)] += c * mech; return x
    for n, a in dict(chispa=(.45, .006, .035, 105, .12, 9000), avispa=(.38, .005, .028, 120, .10, 9500), quebracho=(.60, .008, .050, 82, .18, 8500), tero=(.70, .007, .055, 78, .22, 9000), lechuza=(1.4, .010, .090, 58, .42, 8000), tranquera=(.95, .012, .095, 62, .28, 6000), zonda=(.55, .008, .048, 74, .17, 7500)).items(): wav('tiro_' + n, shot(*a))
    click = lambda f, tau, L=.09: (band(N(L), f * .6, f * 1.8) * E(L, tau) + np.sin(2 * pi * f * T(L)) * E(L, tau * .7) * .5)
    def seq(L, *ev):
        x = N(L) * 0
        for t, s, g in ev: k = int(t * SR); s = s[:len(x) - k]; x[k:k + len(s)] += s * g
        return x
    slide = lambda L: band(N(L), 1200, 5000) * np.sin(np.linspace(0, pi, int(L * SR))) ** 1.5
    wav('recarga_saca', seq(.35, (.0, click(1900, .006), .7), (.03, slide(.12), .35), (.18, click(700, .018), .5)), .55); wav('recarga_pone', seq(.4, (.0, slide(.08), .3), (.09, click(900, .014), 1), (.10, click(2400, .005), .6)), .7); wav('recarga_monta', seq(.4, (.0, slide(.09), .5), (.09, click(1500, .008), .8), (.19, slide(.05), .5), (.235, click(1100, .010), 1)), .7); wav('sin_balas', click(2600, .004, .08), .4); wav('cartucho', seq(.22, (0, click(1300, .007), .8), (.05, slide(.06), .3), (.1, click(800, .012), .7)), .6)
    wav('da', seq(.09, (0, click(1700, .010), 1)), .45); wav('da_cabeza', seq(.22, (0, np.sin(2 * pi * 2350 * T(.2)) * E(.2, .035), 1), (.0, np.sin(2 * pi * 3530 * T(.2)) * E(.2, .02), .5)), .5); wav('derriba', seq(.4, (0, click(420, .05, .2), 1), (.05, np.sin(2 * pi * 660 * T(.3)) * E(.3, .07), .6), (.13, np.sin(2 * pi * 990 * T(.25)) * E(.25, .07), .6)), .5)
    [wav(f'impacto_{k}', band(N(.16), 500 + 250 * k, 6000) * E(.16, .012 + .004 * k) + np.sin(2 * pi * (900 + 420 * k) * T(.16)) * E(.16, .010) * .3, .6) for k in range(3)]; wav('rebote', np.sin(2 * pi * np.cumsum(np.linspace(3400, 1700, int(.35 * SR))) / SR) * E(.35, .09) * .4 + band(N(.35), 1500, 7000) * E(.35, .01), .4)
    t = T(2.2); x = np.tanh((band(N(2.2), 30, 900) * np.exp(-t / .22) * 2.4 + np.sin(2 * pi * np.cumsum(34 + 60 * np.exp(-t / .05)) / SR) * np.exp(-t / .30) * 1.8 + band(N(2.2), 800, 7000) * np.exp(-t / .03)) * 1.4) + band(N(2.2), 60, 500) * np.exp(-t / .7) * .25; wav('explosion', x, .95); wav('lanza', slide(.28) * np.linspace(.3, 1, int(.28 * SR)), .35); wav('tajo', slide(.2), .45); wav('toma', seq(.2, (0, slide(.08), .5), (.07, click(1000, .014), .8)), .5); wav('cura', seq(.9, (0, slide(.3), .5), (.35, slide(.25), .4), (.68, click(700, .02), .5)), .4); wav('cambia', seq(.25, (0, slide(.12), .6), (.12, click(1200, .010), .7)), .45); wav('chaleco', band(N(.14), 200, 1800) * E(.14, .025), .5); wav('herida', band(N(.18), 120, 900) * E(.18, .04), .6)
    os.system(f'du -sh {O}/sounds')
if __name__ == '__main__': atlas(); models(); sounds()
