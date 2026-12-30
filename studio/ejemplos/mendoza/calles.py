"""Streets of downtown Mendoza: carriageway, kerb, stone acequia with water and little bridges, pavement, corners, crossings, the pedestrian street and the square."""
import math, random
from malla import Malla
NS = [('CHILE', -234, 10), ('PATRICIAS MENDOCINAS', 0, 10), ('ESPAÑA', 131, 10), ('9 DE JULIO', 262, 10), ('AV. SAN MARTÍN', 393, 15)]       # name, centre x, half width between building lines
EW = [('GUTIÉRREZ', -254, 10), ('ESPEJO', -127, 10), ('PEATONAL SARMIENTO', 0, 10), ('RIVADAVIA', 127, 10), ('MONTEVIDEO', 254, 10)]
X0, X1, Z0, Z1 = -262, 436, -264, 264
YV = .15                                               # height of the pavement
def ancho(h): return 5.6 if h == 10 else 6.             # pavement + acequia + kerb
class Calles:
    def __init__(s): s.n = {}; s.c = Malla(); s.arboles = []; s.faroles = []; s.carteles = []; s.R = random.Random(12); s.puentes = {}
    def g(s, x, z): k = 'calle_%d_%d' % (int((x+300)//110), int((z+300)//110)); return s.n.setdefault(k, Malla())
    def suelo(s, m, x0, x1, z0, z1, y, chocar=True, paso=55.):              # cut in pieces, so that every piece belongs to a node near it
        if x1-x0 < 1e-3 or z1-z0 < 1e-3: return
        nx = max(1, math.ceil((x1-x0)/paso)); nz = max(1, math.ceil((z1-z0)/paso))
        for i in range(nx):
            for j in range(nz): a, b, c, d = x0+(x1-x0)*i/nx, x0+(x1-x0)*(i+1)/nx, z0+(z1-z0)*j/nz, z0+(z1-z0)*(j+1)/nz; s.g((a+b)/2, (c+d)/2).suelo(m, a, b, c, d, y)
        if chocar: s.c.suelo('choque', x0, x1, z0, z1, y)
    def lado(s, p, u, n, L, W, a0, a1, puertas=(), acequia=True):          # one side of a block: p start of the building line, u along, n to the street; acequia between a0 and a1
        def R(m, s0, s1, d0, d1, y, g=None):
            xs = sorted((p[0]+u[0]*s0+n[0]*d0, p[0]+u[0]*s1+n[0]*d1)); zs = sorted((p[1]+u[1]*s0+n[1]*d0, p[1]+u[1]*s1+n[1]*d1)); s.suelo(m, xs[0], xs[1], zs[0], zs[1], y)
        def V(m, s0, s1, d, y0, y1, haciacalle):                           # vertical face
            for i in range(max(1, math.ceil((s1-s0)/55))):
                k = max(1, math.ceil((s1-s0)/55)); a, b = s0+(s1-s0)*i/k, s0+(s1-s0)*(i+1)/k; A = (p[0]+u[0]*a+n[0]*d, p[1]+u[1]*a+n[1]*d); B = (p[0]+u[0]*b+n[0]*d, p[1]+u[1]*b+n[1]*d); right = (n[1], -n[0]); q = (A, B) if (B[0]-A[0])*right[0]+(B[1]-A[1])*right[1] > 0 else (B, A)
                if not haciacalle: q = q[::-1]
                P = [(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[1][0], y1, q[1][1]), (q[0][0], y1, q[0][1])]; s.g(A[0], A[1]).poly(m, P); s.c.poly('choque', P)
        def E(m, a, d0, d1, y0, y1, mas):                                   # end wall of the acequia
            A = (p[0]+u[0]*a+n[0]*d0, p[1]+u[1]*a+n[1]*d0); B = (p[0]+u[0]*a+n[0]*d1, p[1]+u[1]*a+n[1]*d1); N = u if mas else (-u[0], -u[1]); r = (N[1], -N[0]); q = (A, B) if (B[0]-A[0])*r[0]+(B[1]-A[1])*r[1] > 0 else (B, A); P = [(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[1][0], y1, q[1][1]), (q[0][0], y1, q[0][1])]; s.g(A[0], A[1]).poly(m, P); s.c.poly('choque', P)
        ac, k = .85, .3; d1 = W-k; d0 = d1-ac                              # acequia from d0 to d1
        R('vereda', 0, L, 0, d0-.16 if acequia else d1, YV); R('cordon', 0, L, d1, W, YV); V('cordon', 0, L, W, -.02, YV, True)
        if not acequia: return
        R('cordon', 0, L, d0-.16, d0, YV); R('vereda', 0, a0, d0, d1, YV); R('vereda', a1, L, d0, d1, YV); y = -.33
        R('acequia', a0, a1, d0, d1, y); V('acequia', a0, a1, d0, y, YV, True); V('acequia', a0, a1, d1, y, YV, False)
        E('acequia', a0, d0, d1, y, YV, True); E('acequia', a1, d0, d1, y, YV, False)
        xs = sorted((p[0]+u[0]*a0+n[0]*d0, p[0]+u[0]*a1+n[0]*d1)); zs = sorted((p[1]+u[1]*a0+n[1]*d0, p[1]+u[1]*a1+n[1]*d1)); s.suelo('agua', xs[0], xs[1], zs[0], zs[1], y+.13, False)
        x = a0+s.R.uniform(3, 6)
        while x < a1-3:                                                    # little bridges and trees that take turns
            w = s.R.choice([1.6, 1.6, 2.2, 3.2]); xs = sorted((p[0]+u[0]*x+n[0]*(d0-.05), p[0]+u[0]*(x+w)+n[0]*(d1+.05))); zs = sorted((p[1]+u[1]*x+n[1]*(d0-.05), p[1]+u[1]*(x+w)+n[1]*(d1+.05)))
            s.g(xs[0], zs[0]).caja('puentecito', xs[0], xs[1], YV-.14, YV+.03, zs[0], zs[1], True); s.c.caja('choque', xs[0], xs[1], YV-.14, YV+.03, zs[0], zs[1])
            for t in ((x+w+3.2, x+w+9.6)):
                if t < a1-1: s.arbol(p, u, n, t, d0-.75)
            if x+w+6.4 < a1 and s.R.random() < .55: s.faroles.append((p[0]+u[0]*(x+w+6.4)+n[0]*(W-.15), p[1]+u[1]*(x+w+6.4)+n[1]*(W-.15), n))
            x += w+12.8
    def arbol(s, p, u, n, t, d):
        x, z = p[0]+u[0]*t+n[0]*d, p[1]+u[1]*t+n[1]*d; g = s.g(x, z); g.suelo('cantero', x-.45, x+.45, z-.45, z+.45, YV+.012)
        for a, b, c, e in ((-.52, .52, -.52, -.45), (-.52, .52, .45, .52), (-.52, -.45, -.45, .45), (.45, .52, -.45, .45)): g.suelo('cordon', x+a, x+b, z+c, z+e, YV+.014)
        s.arboles.append((x, z))
    def esquina(s, cx, cz, sx, sz, Wx, Wz, r):                             # corner pavement: cx,cz corner of the block, sx,sz outwards; Wx along x, Wz along z
        g = s.g(cx, cz); x1, z1 = cx+sx*Wx, cz+sz*Wz; ox, oz = x1-sx*r, z1-sz*r; arc = [(ox+sx*r*math.sin(a*math.pi/2/8), oz+sz*r*math.cos(a*math.pi/2/8)) for a in range(9)]
        def pl(m, pts, y, c=True):
            A = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts))); q = pts if A < 0 else pts[::-1]; P = [(a, y, b) for a, b in q]; g.poly(m, P); c and s.c.poly('choque', P)
        ri = r-.3; arci = [(ox+sx*ri*math.sin(a*math.pi/2/8), oz+sz*ri*math.cos(a*math.pi/2/8)) for a in range(9)]
        pl('vereda', [(cx, cz), (cx, z1-sz*.3)]+arci+[(x1-sx*.3, cz)], YV)
        if Wx-r > .01: pl('cordon', [(cx, z1-sz*.3), (cx, z1), (ox, z1), (ox, z1-sz*.3)], YV)
        if Wz-r > .01: pl('cordon', [(x1-sx*.3, cz), (x1, cz), (x1, oz), (x1-sx*.3, oz)], YV)
        borde = [(cx, z1)]+arc+[(x1, cz)]
        for i in range(8): pl('cordon', [arci[i], arc[i], arc[i+1], arci[i+1]], YV)
        for a, b in zip(borde, borde[1:]):
            if math.hypot(b[0]-a[0], b[1]-a[1]) < 1e-3: continue
            nx, nz = (a[0]+b[0])/2-ox+(.01*sx if r > 0 else 0), (a[1]+b[1])/2-oz; q = (a, b) if (b[0]-a[0])*nz-(b[1]-a[1])*nx > 0 else (b, a); P = [(q[0][0], -.02, q[0][1]), (q[1][0], -.02, q[1][1]), (q[1][0], YV, q[1][1]), (q[0][0], YV, q[0][1])]; g.poly('cordon', P); s.c.poly('choque', P)
        g.suelo('asfalto', min(cx, x1), max(cx, x1), min(cz, z1), max(cz, z1), 0)
        # yellow ramp slab
        a = math.pi/4; px, pz = ox+sx*(r-1.1)*math.sin(a), oz+sz*(r-1.1)*math.cos(a)
        s.carteles.append((cx+sx*(Wx-1.6), cz+sz*(Wz-1.6), sx, sz))
    def manzana(s, x0, x1, z0, z1, w, peat=()):                            # w: pavement widths W,E,N,S ; peat: sides on the pedestrian street
        Ww, We, Wn, Ws = w; r = 4.2; ex = 5.5
        if 'N' not in peat: s.lado((x0, z0), (1, 0), (0, -1), x1-x0, Wn, ex-1, x1-x0-ex+1)
        if 'S' not in peat: s.lado((x0, z1), (1, 0), (0, 1), x1-x0, Ws, ex-1, x1-x0-ex+1)
        s.lado((x0, z0), (0, 1), (-1, 0), z1-z0, Ww, 3 if 'N' in peat else ex-1, z1-z0-(3 if 'S' in peat else ex-1)); s.lado((x1, z0), (0, 1), (1, 0), z1-z0, We, 3 if 'N' in peat else ex-1, z1-z0-(3 if 'S' in peat else ex-1))
        for cx, sx, Wx in ((x0, -1, Ww), (x1, 1, We)):
            for cz, sz, Wz, l in ((z0, -1, Wn, 'N'), (z1, 1, Ws, 'S')):
                if l not in peat: s.esquina(cx, cz, sx, sz, Wx, Wz, r)
    def senda(s, x0, x1, z0, z1, largo):                                  # zebra; largo 'x' or 'z' = direction the bars point
        g = s.g((x0+x1)/2, (z0+z1)/2); a, b = (z0, z1) if largo == 'x' else (x0, x1); n = int((b-a)/.95); p = (b-a)/n
        for i in range(n):
            q = a+p*i+.2; g.suelo('pintura', *((x0, x1, q, q+.5) if largo == 'x' else (q, q+.5, z0, z1)), .012)
    def raya(s, x0, x1, z0, z1, m='pintura'): s.g((x0+x1)/2, (z0+z1)/2).suelo(m, x0, x1, z0, z1, .011)
    def todo(s):
        A = lambda h: h-ancho(h)                                           # half of the carriageway
        for nom, x, h in NS: s.suelo('asfalto', x-A(h), x+A(h), Z0, Z1, 0)
        xs = [-300]+[v for n, x, h in NS for v in (x-A(h), x+A(h))]+[470]
        for nom, z, h in EW:
            if nom.startswith('PEAT'): continue
            for a, b in zip(xs[::2], xs[1::2]): s.suelo('asfalto', a, b, z-A(h), z+A(h), 0)
        a, b = xs[-2], xs[-1]; s.suelo('asfalto', a, b, -A(10), A(10), 0)   # Garibaldi, east of San Martín
        s.suelo('asfalto', xs[0], xs[1], -A(10), A(10), 0)                  # Sarmiento goes on west of Chile
        cols = [(-300, -244), (-224, -10), (10, 121), (141, 252), (272, 378), (408, 470)]; fil = [(-300, -264), (-244, -137), (-117, -10), (10, 117), (137, 244), (264, 300)]; wx = [(0, 5.6), (5.6, 5.6), (5.6, 5.6), (5.6, 5.6), (5.6, 6.), (6., 0)]
        for i, (x0, x1) in enumerate(cols):
            for j, (z0, z1) in enumerate(fil):
                if i == 1 and j in (2, 3): continue                        # the square goes apart
                pe = ('S',) if j == 2 and 2 <= i <= 4 else ('N',) if j == 3 and 2 <= i <= 4 else (); s.manzana(x0, x1, z0, z1, (wx[i][0] or 5.6, wx[i][1] or 5.6, 5.6, 5.6), pe)
        s.manzana(-224, -10, -117, 117, (5.6, 5.6, 5.6, 5.6)); s.peatonal(cols[2:5], wx[2:5]); s.marcas()
    def peatonal(s, cols, wx):
        s.maceteros = []; s.bancos = []; s.kioscos = []
        for (x0, x1), (a, b) in zip(cols, wx):
            X, Y = x0-a, x1+b; 
            s.suelo('peatonal', X+.3, Y-.3, -10, -3.2, YV); s.suelo('peatonal', X+.3, Y-.3, 3.2, 10, YV); s.suelo('vereda_gris', X+.3, Y-.3, -2.6, 2.6, YV); s.suelo('peatonal_banda', X+.3, Y-.3, -3.2, -2.6, YV); s.suelo('peatonal_banda', X+.3, Y-.3, 2.6, 3.2, YV)
            for x, o in ((X, -1), (Y, 1)):                                 # edge to the street
                s.suelo('cordon', min(x, x-o*.3), max(x, x-o*.3), -10, 10, YV); P = [(x, -.02, 10), (x, -.02, -10), (x, YV, -10), (x, YV, 10)]; P = P if o > 0 else [(x, -.02, -10), (x, -.02, 10), (x, YV, 10), (x, YV, -10)]; s.g(x, 0).poly('cordon', P); s.c.poly('choque', P)
                for z in (-7, -4.6, -2.3, 0, 2.3, 4.6, 7): s.faroles.append((x-o*.75, z, None))
            x = X+9; k = 0
            while x < Y-9:
                s.maceteros.append((x, -1.3 if k % 2 else 1.3)); s.bancos.append((x+3.1, -2.0 if k % 2 else 2.0, 0 if k % 2 else 180)); 
                if k % 2 == 0: s.faroles.append((x+5.2, -3.7, 'plaza')); s.faroles.append((x+5.2, 3.7, 'plaza'))
                if k % 4 == 2: s.kioscos.append((x+6.8, 0))
                x += 9.2; k += 1
    def marcas(s):
        A = lambda h: h-ancho(h)
        for _, x, h in NS:
            for zn, z, hz in EW:
                pe = zn.startswith('PEAT'); q = A(h)
                if pe and x > -200: s.senda(x-q+.2, x+q-.2, -4.5, 4.5, 'z') if False else s.senda(x-q+.25, x+q-.25, -3.4, 3.4, 'z'); s.raya(x-q+.2, x+q-.2, -6.2, -5.8); s.raya(x-q+.2, x+q-.2, 5.8, 6.2); 
                else:
                    e = hz+.6-1; s.senda(x-q+.25, x+q-.25, z-e-3, z-e, 'z') if z > Z0+15 else 0; s.senda(x-q+.25, x+q-.25, z+e, z+e+3, 'z') if z < Z1-15 else 0
                    if z > Z0+15: s.raya(x-q+.2, x+q-.2, z-e-4.4, z-e-4.)
                    if z < Z1-15: s.raya(x-q+.2, x+q-.2, z+e+4., z+e+4.4)
                    f = h+.6-1; Q = A(hz); s.senda(x-f-3, x-f, z-Q+.25, z+Q-.25, 'x'); s.senda(x+f, x+f+3, z-Q+.25, z+Q-.25, 'x')
            z = Z0
            while z < Z1:
                if not any(abs(z+1.5-c) < 19 for _, c, _ in EW):
                    if h > 10: s.raya(x-.24, x-.12, z, z+3., 'pintura_amarilla'); s.raya(x+.12, x+.24, z, z+3., 'pintura_amarilla'); s.raya(x-3.6, x-3.46, z, z+1.6); s.raya(x+3.46, x+3.6, z, z+1.6)
                    else: s.raya(x-.07, x+.07, z, z+1.6)
                z += 3. if h > 10 else 4.
        for nom, z, h in EW:
            if nom.startswith('PEAT'): continue
            x = X0
            while x < X1:
                if not any(abs(x+.8-c) < 19 for _, c, _ in NS): s.raya(x, x+1.6, z-.07, z+.07)
                x += 4.
