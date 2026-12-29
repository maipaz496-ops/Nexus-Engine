"""The materials of RAGON, each written as nodes. A recipe gives (colour, height in metres, roughness, metallic, mask); what comes after (normal, light in the hollows, dirt, worn edges) is worked out from the height in hacer.py.
R: id -> (Spanish, English, category, metres of a tile, recipe, what comes after)"""
from nodos import *

R = {}
def material(id, es, en, cat, metres, **after):
    def f(g): R[id] = (es, en, cat, metres, g, after); return g
    return f


# ---------------------------------------------------------------- wood
def grain(t, plus, along=2.0, across=11.0, rings=7.0, fine=520, at=None):
    """cut wood: the lines of a slow, long noise are the year rings; gives (rings 0..1, fibres, pores)"""
    at = at or t.warp(3, .012, 2); slow = t.noise(along, across, 2.5, .42, plus=plus, at=at); f = frac(slow * rings * 2.6 + t.noise(5, 60, 3, plus=plus, at=at) * .55); broad = t.noise(along * 2, across * 3, 3, .5, plus=plus, at=at)
    ring = step(0, .80, f) * (1.0 - step(.88, 1.0, f)) * (.45 + .75 * broad) + .25 * (broad - .5); fibre = t.noise(9, fine, 4, .62, plus=plus, at=at); pore = step(.60, .73, t.noise(34, fine * 1.25, 1.5, .5, plus=plus, at=at)); return ring, fibre, pore


@material('roble', 'Tablas de roble', 'Oak planks', 'Madera', 2.0, dirt=('#2a1a0e', .55, 5), worn=(.18, 5))
def oak(t):
    (a, b, c), d, x, y, dx, dy = t.bricks(2, 10, loose=True); ring, fib, pore = grain(t, a + b, 2.0, 16.0, 6.0); cloud = t.noise(4, 5, 4)
    col = mix(ramp(ring, [(0, '#c39a68'), (.35, '#b48757'), (.8, '#936842'), (1, '#80572f')]), ramp(fib, [(.25, '#6f4524'), (.5, '#b98a55'), (.8, '#dcb67e')]), .42); col = mix(col, '#5b3719', pore * (.35 + .4 * ring)); col = hue(col, .496 + .008 * b, .78 + .18 * c, .74 + .44 * a); col = shade(col, .86 + .28 * cloud)
    kx, ky = frac(t.u * 7 + 0.0) - .5, frac(t.v * 5) - .5; q = t.dice(mod(floor(t.u * 7), 7), mod(floor(t.v * 5), 5), 3.0); kd = sqrt((kx - (q[0] - .5) * .5) * (kx - (q[0] - .5) * .5) * .16 + (ky - (q[1] - .5) * .5) * (ky - (q[1] - .5) * .5) * .45) + (t.noise(40, 60, 3) - .5) * .016; knot = less(.80, q[2]) * (1.0 - step(.012, .050, kd)); col = mix(col, ramp(frac(kd * 90.0), [(0, '#3a2010'), (1, '#6b4223')]), knot * .9)
    gap = step(.0007, .0026, d + (fib - .5) * .0012); h = (.0012 * a + .00035 * fib - .00045 * pore - .00025 * ring + .0006 * t.noise(6, 14, 3, plus=a)) * gap - .0045 * (1.0 - gap) - .0012 * (1.0 - step(0, .006, d)); col = mix('#1a100a', col, gap)
    return col, h, .50 + .16 * (1.0 - fib) + .12 * pore - .08 * cloud, 0.0, 0.0


@material('nogal', 'Nogal oscuro', 'Dark walnut', 'Madera', 1.6, dirt=('#120a06', .4, 4))
def walnut(t):
    (a, b, c), d, x, y, dx, dy = t.bricks(1, 6, loose=True); ring, fib, pore = grain(t, a + c, 2.0, 9.0, 9.0, 640, t.warp(4, .016, 3)); dark = t.noise(3, 26, 4, .55, plus=b)
    col = mix(ramp(ring, [(0, '#6f4d36'), (.4, '#5a3c29'), (1, '#3b2519')]), ramp(fib, [(.25, '#2c1a10'), (.55, '#6a4630'), (.85, '#946a4a')]), .40); col = mix(col, '#26150d', step(.52, .74, dark) * .62); col = mix(col, '#1b0f08', pore * .55); col = hue(col, .490 + .016 * b, .95 + .2 * c, .82 + .36 * a)
    gap = step(.0004, .0016, d); h = (.0005 * a + .00012 * fib - .00022 * pore) * gap - .0022 * (1.0 - gap) - .0006 * (1.0 - step(0, .004, d)); return mix('#120a06', col, gap), h, .30 + .14 * pore + .10 * (1.0 - fib) + .10 * t.noise(5, 5, 5), 0.0, 0.0


@material('madera_vieja', 'Madera gastada', 'Weathered wood', 'Madera', 2.0, dirt=('#1d1a17', .75, 7), worn=(.30, 6))
def weathered(t):
    (a, b, c), d, x, y, dx, dy = t.bricks(1, 9, loose=True); ring, fib, pore = grain(t, a + b, 2.5, 14.0, 9.0, 430, t.warp(4, .010, 3)); deep = step(.50, .72, t.noise(5, 150, 4, .6, plus=a)); crack = step(.64, .70, t.noise(4, 70, 2.5, .5, plus=c)); stain = t.noise(4, 7, 5, .6)
    col = ramp(fib * .55 + ring * .30 + .1, [(.15, '#4c463f'), (.45, '#8b8379'), (.75, '#b8b0a4')]); col = mix(col, ramp(fib, [(.3, '#4a3524'), (.7, '#8d6b4c')]), step(.50, .72, stain) * .75); col = mix(col, '#2b2622', high(deep * .45, crack * .95)); col = shade(hue(col, .5, .75 + .5 * b, 1.0), .72 + .46 * a); col = mix(col, '#6b7059', step(.60, .78, t.noise(7, 9, 6, .65)) * .35)
    ex = ab(ab(t.u * 1.0 - .5) * 0 + x); nail = sqrt((dx - .045) * (dx - .045) + (ab(y) - .062) * (ab(y) - .062)) + (t.noise(90, det=2) - .5) * .0015; head = 1.0 - step(.0048, .0062, nail); rust = (1.0 - step(.004, .030, nail + (t.noise(30, 12, 4) - .5) * .02)); col = mix(col, '#5a3019', rust * .6); col = mix(col, ramp(t.noise(200, det=3), [(.3, '#3a2218'), (.7, '#6d4630')]), head)
    gap = step(.0015, .0060, d + (fib - .5) * .004 + (t.noise(12, 40, 3) - .5) * .003); h = (.0030 * a + .0011 * fib - .0016 * deep - .0035 * crack - .0008 * ring + .0012 * head) * gap - .010 * (1.0 - gap) - .002 * (1.0 - step(0, .012, d)); return mix('#0e0b09', col, gap), h, .80 + .14 * deep - .10 * head - .05 * fib, 0.0, 0.0


@material('corteza', 'Corteza', 'Bark', 'Madera', 1.0, dirt=('#140e0a', .85, 14), worn=(.25, 10))
def bark(t):
    at = t.warp(3, .035, 4, fv=2); at = t.warp(16, .010, 5, at, fv=7); at = t.warp(70, .0022, 4, at, fv=30); d1, d2, (a, b, c), x, y = t.cells(11, 3, 1.0, 1.0, at, True); e1, e2, (g, i, j), _, _ = t.cells(19, 9, 2.0, 1.0, at, True); f1, f2, (k, l, n), _, _ = t.cells(34, 22, 3.0, 1.0, at, True); fib = t.noise(95, 11, 7, .64, at=at); lump = t.noise(22, 7, 7, .62, at=at); grit = t.noise(210, 90, 4, .68)
    e = (d2 - d1) * .5 + (lump - .5) * .10; plate = step(.0, .30, e); mid = step(.0, .24, (e2 - e1) * .5 + (fib - .5) * .10); small = step(.0, .28, (f2 - f1) * .5); lay = plate * 2.2 + a * 1.3 + lump * 1.6 + g * .7 * mid; k0 = floor(lay); flake = (k0 + step(.45, 1.0, lay - k0)) / 5.0
    h = .013 * plate + .017 * flake * (.35 + .65 * plate) + .0050 * mid * plate + .0016 * small * plate + .0060 * (fib - .5) + .0016 * (grit - .5)
    col = ramp(flake * .55 + .45 * fib + .12 * (grit - .5) - .10 * (1.0 - plate), [(.12, '#1c1410'), (.34, '#3f3025'), (.52, '#64503f'), (.70, '#86735e'), (.92, '#a8987f')]); col = hue(col, .490 + .02 * b, .62 + .45 * c, .80 + .36 * g); col = shade(col, .80 + .36 * grit); lichen = step(.57, .64, t.noise(9, det=9, rough=.70) * .8 + grit * .2) * step(.25, .7, plate); col = mix(col, ramp(grit, [(.3, '#76806a'), (.7, '#b4bba2')]), lichen * .70); col = mix(col, ramp(grit, [(.3, '#303d1c'), (.7, '#66763a')]), step(.55, .72, t.noise(4, det=8, rough=.62)) * (1.0 - .75 * plate) * .8)
    return col, h, .86 + .1 * (1.0 - fib), 0.0, 0.0


# ---------------------------------------------------------------- brick and stone
def wall(t, nx, ny, joint, chip=.0045, at=None, loose=False):
    at = at or t.warp(9, .0016, 3); r, d, x, y, dx, dy = t.bricks(nx, ny, at=at, loose=loose); rough = (t.noise(60, det=5, rough=.6) - .5) * chip * 2 + (t.noise(14, det=3) - .5) * chip; k = .010; q = k - sqrt(high(k - dx, 0.0) * high(k - dx, 0.0) + high(k - dy, 0.0) * high(k - dy, 0.0)); e = low(d, q) + rough; return r, step(joint * .5, joint * .5 + .0035, e), e, x, y


@material('ladrillo', 'Ladrillo rojo', 'Red brick', 'Piedra', 1.8, dirt=('#2b1c16', .55, 7), worn=(.22, 5))
def brick(t):
    (a, b, c), face, e, x, y = wall(t, 8, 24, .010); soft = t.noise(22, det=6, rough=.62, plus=a); sand = t.noise(420, det=3, rough=.7); pit = step(.66, .74, t.noise(150, det=3, rough=.55)); streak = t.noise(30, 220, 3, plus=b)
    clay = ramp(a, [(0, '#74352a'), (.3, '#8c4433'), (.6, '#9c5340'), (.85, '#ad6a52'), (1, '#613029')]); clay = mix(clay, ramp(soft, [(.28, '#542820'), (.5, '#934c39'), (.75, '#bd8268')]), .55); clay = mix(clay, '#3b2724', step(.86, .95, b) * step(.35, .65, soft) * .8); clay = shade(clay, .62 + .56 * sand + .20 * streak); clay = mix(clay, '#d9cbbd', step(.60, .78, t.noise(6, det=8, rough=.66)) * .30); clay = mix(clay, '#4a2018', pit * .6)
    mortar = shade(ramp(t.noise(16, det=6, rough=.6), [(.3, '#8d8478'), (.7, '#bdb4a5')]), .72 + .5 * sand); h = face * (.0065 + .0022 * (c - .5) + .0022 * (soft - .5) + .0011 * (sand - .5) - .0018 * pit) + (1.0 - face) * (.0022 * (t.noise(90, det=4) - .5) + .0011 * (sand - .5)); return mix(mortar, clay, face), h, .80 + .12 * sand + .05 * pit, 0.0, 0.0


@material('ladrillo_blanco', 'Ladrillo blanco viejo', 'Old white brick', 'Piedra', 1.68, dirt=('#3d342b', .65, 8), worn=(.10, 5))
def white_brick(t):
    (a, b, c), face, e, x, y = wall(t, 7, 22, .008, .0055); sand = t.noise(400, det=3, rough=.7); soft = t.noise(20, det=6, rough=.6, plus=b); blot = t.noise(8, det=9, rough=.70); chipn = t.noise(34, det=6, rough=.62) * .55 + blot * .45 + (b - .5) * .10; bare = step(.535, .555, chipn); brush = t.noise(26, 300, 4, .6)
    paint = ramp(t.noise(5, det=7, rough=.6), [(.25, '#b9b2a4'), (.5, '#dcd7cb'), (.8, '#ece8de')]); paint = shade(paint, .86 + .10 * brush + .08 * sand); drip = step(.55, .80, t.noise(46, 5, 5, .6)); paint = mix(paint, '#8f8471', drip * .28); clay = shade(ramp(soft, [(.25, '#6f3023'), (.5, '#9d4d38'), (.8, '#c08064')]), .72 + .36 * sand + .16 * a); mortar = shade(rgb('#9d9486'), .65 + .55 * sand)
    under = mix(mortar, clay, face); col = mix(paint, under, bare); h = face * (.0050 + .0020 * (c - .5) + .0014 * (soft - .5)) + .0006 * (sand - .5) * (.4 + .6 * bare) + .0005 * brush * (1.0 - bare) - .0009 * bare + (1.0 - face) * .0010 * (t.noise(70, det=4) - .5); return col, h, .58 + .30 * bare + .10 * (1.0 - brush), 0.0, 0.0


@material('piedra_caliza', 'Bloques de piedra caliza', 'Limestone blocks', 'Piedra', 2.4, dirt=('#4a3d2c', .55, 10), worn=(.20, 8))
def limestone(t):
    (a, b, c), face, e, x, y = wall(t, 3, 6, .007, .0060, t.warp(7, .0014, 4), loose=True); tool = t.noise(70, 34, 4, .6, plus=a, at=t.warp(12, .012, 3)); soft = t.noise(12, det=8, rough=.62, plus=b); sand = t.noise(380, det=4, rough=.7); pit = step(.62, .70, t.noise(75, det=4, rough=.6, plus=c)); bed = t.noise(3, 60, 5, .6, plus=a); shell = step(.70, .74, t.noise(120, 60, 2))
    col = ramp(soft * .6 + bed * .4, [(.30, '#a48f6c'), (.48, '#c4b08b'), (.62, '#d8c8a6'), (.80, '#e6dbc0')]); col = hue(col, .497 + .010 * b, .72 + .5 * c, .84 + .26 * a); col = shade(col, .82 + .34 * sand); col = mix(col, '#7c6a4d', pit * .6); col = mix(col, '#efe6d0', shell * .5); wet = step(.52, .78, t.noise(9, 4, 7, .62)); col = mix(col, '#6f6550', wet * .30)
    mortar = shade(rgb('#b5a98f'), .62 + .6 * sand); bulge = step(0, .055, e); h = face * (.0050 + .0070 * bulge + .0060 * (a - .5) + .0040 * (tool - .5) + .0035 * (soft - .5) - .0032 * pit + .0008 * (sand - .5)) + (1.0 - face) * .0016 * (sand - .5); return mix(mortar, col, face), h, .84 + .10 * sand - .04 * shell, 0.0, 0.0


@material('adoquin', 'Adoquines', 'Cobblestone', 'Piedra', 1.8, soft=2.0, dirt=('#1f1a14', .60, 12), worn=(.22, 9))
def cobble(t):
    d1, d2, (a, b, c), x, y = t.cells(13, 13, 3.0, .50, t.warp(8, .010, 3)); edge = (d2 - d1) * .5 + (t.noise(40, det=4) - .5) * .05; stone = step(.05, .11, edge); dome = .55 * step(.03, .20, edge) + .45 * (1.0 - clamp(d1 * d1 * 2.4)); soft = t.noise(30, det=7, rough=.62, plus=a); sand = t.noise(420, det=3, rough=.7); speck = step(.60, .68, t.noise(260, det=2, plus=b)); tilt = x * (a - .5) + y * (b - .5)
    col = ramp(a, [(0, '#5a5a5c'), (.25, '#77726b'), (.5, '#8d8579'), (.75, '#6b6d72'), (1, '#9a8c7a')]); col = mix(col, ramp(soft, [(.25, '#48474a'), (.55, '#85807a'), (.8, '#aba498')]), .5); col = shade(mix(col, '#c2bdb2', speck * .35), .80 + .34 * sand)
    grit = d3 = t.noise(150, det=5, rough=.65); earth = ramp(grit, [(.3, '#3a2f22'), (.55, '#5f4f3a'), (.8, '#8a7a60')]); moss = step(.50, .62, t.noise(6, det=6, rough=.6)); earth = mix(earth, ramp(t.noise(300, det=3), [(.3, '#33441c'), (.7, '#6b7f38')]), moss * .85)
    h = stone * (.010 + .021 * dome + .010 * (c - .5) + .020 * tilt + .0060 * (soft - .5) + .0009 * (sand - .5)) + (1.0 - stone) * (.0060 * (grit - .5) + .003 * moss * t.noise(200, det=2)); return mix(earth, col, stone), h, .58 + .34 * (1.0 - stone) + .16 * (1.0 - dome) + .06 * sand, 0.0, 0.0


@material('pizarra', 'Pizarra', 'Slate', 'Piedra', 1.8, dirt=('#14171a', .45, 9), worn=(.25, 6))
def slate(t):
    (a, b, c), face, e, x, y = wall(t, 3, 4, .005, .0040, loose=True); at = t.warp(6, .030, 5); lay = t.noise(5, 4, 7, .55, plus=a, at=at) * 9.0; k = floor(lay); f = lay - k; terr = k + step(.80, 1.0, f); fine = t.noise(24, 70, 6, .62, plus=b); sand = t.noise(380, det=3, rough=.7); tone = t.dice(k, floor(a * 50.0), 6.0)[0]
    col = ramp(fine * .6 + tone * .4, [(.20, '#2b2e32'), (.45, '#43474c'), (.65, '#5a5e62'), (.90, '#7d8082')]); col = hue(col, .49 + .02 * b, .6 + .9 * c, .80 + .36 * a); col = mix(col, '#7a5a3e', step(.62, .80, t.noise(5, det=8, rough=.65, plus=a)) * .55); col = shade(col, .84 + .30 * sand); mortar = shade(rgb('#5b5a57'), .6 + .6 * sand)
    h = face * (.0050 + .0014 * terr + .0016 * (fine - .5) + .0003 * (sand - .5) + .002 * a) + (1.0 - face) * .001 * sand; return mix(mortar, col, face), h, .50 + .18 * fine + .10 * sand + .18 * (1.0 - face), 0.0, 0.0


def lines(t, n, at, width, seed):
    """veins of an even width: the borders between stones, pushed out of shape"""
    q = t.cells(n, seed=seed, at=at); return 1.0 - step(0.0, width, (q[1] - q[0]) * .5)


def veins(t, f, at, width, plus=None, det=4.0):
    n = t.noise(f, det=det, rough=.5, at=at, plus=plus); return 1.0 - step(0.0, width, ab(n - .5))


@material('marmol_blanco', 'Mármol blanco', 'White marble', 'Piedra', 2.0)
def marble(t):
    at = t.warp(2, .11, 5); a2 = t.warp(7, .034, 7, at); a3 = t.warp(26, .006, 6, a2); wide = t.noise(5, det=4); big = lines(t, 3, a3, .004 + .030 * wide * wide * wide, 1.0); halo = lines(t, 3, t.warp(12, .02, 5, a2), .16, 1.0); mid = lines(t, 6, a3, .006 + .012 * wide, 2.0) * step(.46, .60, t.noise(4, det=4)); hair = lines(t, 11, t.warp(30, .008, 5, a2), .006, 3.0) * step(.48, .62, t.noise(5, det=3)); cloud = t.noise(4, det=9, rough=.62, at=a2); fine = t.noise(190, det=5, rough=.64); here = step(.36, .60, t.noise(3, det=4))
    col = ramp(cloud * .85 + fine * .15, [(.28, '#b4b7bb'), (.42, '#d3d5d6'), (.56, '#e9e9e7'), (.80, '#f5f3ef')]); smoke = veins(t, 3, a2, .075, det=6.0) * step(.38, .62, t.noise(4, det=3)); wisp = veins(t, 6, a3, .022, det=6.0) * step(.44, .62, t.noise(4, det=3)); fade = step(.44, .60, t.noise(4, det=5)); col = mix(col, '#8f959d', halo * here * .60); col = mix(col, '#8b9199', smoke * .55 + wisp * .45); col = mix(col, ramp(fine, [(.3, '#474c54'), (.7, '#7f858e')]), big * fade * .88); col = mix(col, '#7d838b', mid * fade * .45); col = mix(col, '#a08f76', hair * .30); col = shade(col, .93 + .11 * fine)
    return col, .00006 * (t.noise(9, det=5) - .5) - .00004 * big, .10 + .05 * t.noise(7, det=6) + .05 * big, 0.0, 0.0


@material('marmol_negro', 'Mármol negro con oro', 'Black marble with gold', 'Piedra', 2.0)
def black_marble(t):
    at = t.warp(2, .12, 5); a2 = t.warp(7, .036, 7, at); a3 = t.warp(26, .007, 6, a2); wide = t.noise(6, det=5, rough=.6); keep = step(.40, .56, t.noise(3, det=4)); big = lines(t, 3, a3, .004 + .060 * wide * wide * wide, 1.0) * keep; mid = lines(t, 6, a3, .005 + .016 * wide, 2.0) * step(.47, .58, t.noise(4, det=3)); hair = lines(t, 12, t.warp(30, .008, 5, a2), .008, 3.0) * step(.50, .60, t.noise(5, det=3)); white = lines(t, 4, t.warp(9, .03, 7, at), .006 + .010 * wide, 4.0) * step(.50, .62, t.noise(3, det=4)); fine = t.noise(210, det=5, rough=.64); halo = lines(t, 3, t.warp(12, .02, 5, a2), .13, 1.0) * keep; cloud = t.noise(5, det=9, rough=.64, at=a2)
    col = ramp(cloud * .8 + fine * .2, [(.30, '#070709'), (.55, '#121216'), (.80, '#2b2b31')]); col = mix(col, '#b9b6af', white * .60); au = clamp(big + mid * .85 + hair * .55) * (.55 + .45 * step(.25, .5, fine)); gold = ramp(fine * .55 + t.noise(34, det=6, rough=.62) * .45, [(.30, '#6d491b'), (.46, '#b28236'), (.60, '#d9b05c'), (.76, '#f3d894')]); col = mix(col, '#3d2a13', halo * .50); col = mix(col, gold, au)
    return col, .00012 * au * fine + .00005 * (t.noise(9, det=5) - .5), .07 + .05 * t.noise(7, det=6) + .16 * au, au * .92, 0.0


@material('granito', 'Granito', 'Granite', 'Piedra', 1.0)
def granite(t):
    at = t.warp(90, .0045, 5); at = t.warp(330, .0016, 3, at); d1, d2, (a, b, c), _, _ = t.cells(95, seed=1.0, at=at); e1, e2, (g, i, j), _, _ = t.cells(210, seed=2.0, at=at); cloud = t.noise(9, det=7, rough=.62); mid = t.noise(60, det=6, rough=.66); fine = t.noise(560, det=4, rough=.7); k = a * .55 + mid * .45
    col = ramp(k, [(.14, '#7a7571'), (.32, '#a29b94'), (.46, '#c0b3a8'), (.58, '#c9ac9a'), (.70, '#d8cfc4'), (.90, '#b2a69c')]); col = mix(col, ramp(j, [(0, '#dcd7cf'), (.5, '#8f8a85'), (1, '#bd9f8c')]), step(.45, .60, g) * .60); m1 = step(.80, .84, i + (cloud - .5) * .7); m2 = step(.88, .92, b + (cloud - .5) * .5) * step(.30, .45, mid); mica = high(m1, m2 * .9); col = mix(col, ramp(fine, [(.3, '#131315'), (.7, '#46444a')]), mica * .92); col = shade(col, .66 + .66 * fine); col = mix(col, '#f1eee8', step(.68, .76, t.noise(420, det=2)) * .45)
    return col, .00005 * (a - .5) - .00006 * mica + .00003 * fine, .16 + .14 * mica + .10 * fine, 0.0, 0.0


# ---------------------------------------------------------------- what people pour
def concrete_base(t):
    cloud = t.noise(4, det=9, rough=.62); mid = t.noise(17, det=7, rough=.6); sand = t.noise(430, det=3, rough=.7); d1, d2, (a, b, c), _, _ = t.cells(46, seed=4.0, at=t.warp(60, .003, 2)); size = .06 + .26 * a * a * a; hole = (1.0 - step(size * .75, size, d1)) * less(.80, b) * step(.30, .55, mid); d3, d4, (e, f, g), _, _ = t.cells(120, seed=5.0); tiny = (1.0 - step(.10 + .18 * e, .16 + .18 * e, d3)) * less(.87, f)
    col = ramp(cloud * .55 + mid * .45, [(.28, '#66635e'), (.44, '#8a8780'), (.57, '#a29f97'), (.76, '#c2bfb6')]); col = shade(col, .74 + .50 * sand); stain = step(.52, .72, t.noise(12, 3, 8, .64)); col = mix(col, '#5d574e', stain * .38); col = mix(col, '#c9c6bd', step(.58, .76, t.noise(8, det=9, rough=.7)) * .35); col = mix(col, '#5a5650', high(hole, tiny) * .65); h = .0022 * (cloud - .5) + .0012 * (mid - .5) + .0004 * (sand - .5) - .0040 * hole * (.4 + a) - .0011 * tiny
    return col, h, .74 + .14 * sand - .10 * step(.5, .7, cloud) + .08 * hole, sand, mid


@material('hormigon', 'Hormigón', 'Concrete', 'Piedra', 2.4, dirt=('#3a3630', .5, 6))
def concrete(t):
    col, h, r, sand, mid = concrete_base(t); (a, b, c), d, x, y, dx, dy = t.bricks(1, 8, at=t.warp(9, .0008, 2)); seam = 1.0 - step(.0015, .0060, dy + (mid - .5) * .004); lip = 1.0 - step(.0, .03, dy); wood = t.noise(6, 260, 4, .6, plus=a); col = shade(mix(col, '#5f5b54', seam * .55), .93 + .10 * a + .06 * wood); return col, h + .0010 * a - .0016 * seam + .0005 * (wood - .5) + .0006 * lip, r, 0.0, 0.0


@material('hormigon_roto', 'Hormigón agrietado', 'Cracked concrete', 'Piedra', 2.4, dirt=('#2b2722', .75, 7), worn=(.18, 5))
def cracked(t):
    col, h, r, sand, mid = concrete_base(t); at = t.warp(7, .030, 6); at = t.warp(40, .0035, 4, at); d1, d2, (a, b, c), x, y = t.cells(4, seed=7.0, at=at); e1, e2, (g, i, j), _, _ = t.cells(13, seed=8.0, at=at); w = .004 + .030 * t.noise(6, det=4) ** 2.0; edge = (d2 - d1) * .5; crack = 1.0 - step(w * .35, w, edge); near = step(.50, .66, t.noise(4, det=4)); web = (1.0 - step(.008, .035, (e2 - e1) * .5)) * near; crack = high(crack, web * .8); spall = step(.60, .635, t.noise(9, det=8, rough=.62) + (1.0 - step(0.0, .12, edge)) * .07)
    stones = t.cells(85, seed=9.0); under = shade(ramp(stones[2][0], [(0, '#6e675d'), (.5, '#94897a'), (1, '#b3a895')]), .65 + .5 * sand); col = mix(shade(col, .88 + .2 * a), under, spall * .85); col = mix(col, '#1f1b17', crack * .92); col = mix(col, '#57534a', (1.0 - step(0.0, .10, edge)) * .35)
    h = h + .0035 * a + .004 * (x * (b - .5) + y * (c - .5)) - spall * (.0045 - .0030 * (1.0 - step(.2, .6, stones[0]))) - .0110 * crack; return col, h, clamp(r + .10 * spall + .08 * crack), 0.0, 0.0


@material('asfalto', 'Asfalto', 'Asphalt', 'Suelo', 2.0, dirt=('#0f0f10', .55, 4), worn=(.35, 3))
def asphalt(t):
    at = t.warp(90, .0022, 3); d1, d2, (a, b, c), _, _ = t.cells(150, seed=1.0, at=at); e1, e2, (g, i, j), _, _ = t.cells(290, seed=2.0, at=at); worn = t.noise(5, det=8, rough=.62); edge = step(.03, .22, (d2 - d1) * .5); out = less(.38, b + (worn - .5) * 1.1) * edge; small = step(.05, .25, (e2 - e1) * .5); sand = t.noise(560, det=3, rough=.7); tar = ramp(t.noise(20, det=7, rough=.62), [(.3, '#1b1b1d'), (.55, '#2b2b2d'), (.8, '#3c3b3b')])
    stone = ramp(a, [(0, '#4a4a4d'), (.3, '#68676a'), (.6, '#7d7a77'), (.85, '#948e86'), (1, '#5c5f66')]); col = mix(shade(tar, .75 + .5 * small * g), stone, out * (.35 + .55 * step(.35, .65, worn))); col = shade(col, .72 + .52 * sand); col = mix(col, '#77716a', step(.56, .80, t.noise(4, det=9, rough=.66)) * .22); oil = step(.66, .74, t.noise(4, det=5, rough=.5)); col = mix(col, '#141417', oil * .55)
    seal = 1.0 - step(.004, .012, (lambda q: (q[1] - q[0]) * .5)(t.cells(2, seed=6.0, at=t.warp(30, .006, 6, t.warp(4, .06, 6))))); h = .0026 * edge * (.4 + .6 * a) + .0010 * small + .0006 * sand + .0040 * (worn - .5) - .0035 * seal; return mix(col, '#0d0d0f', seal * .85), h, clamp(.86 - .16 * out - .30 * oil + .06 * sand), 0.0, 0.0


@material('revoque', 'Revoque', 'Plaster', 'Piedra', 2.4, dirt=('#8a7c66', .35, 8))
def plaster(t):
    at = t.warp(5, .05, 4); sw = t.noise(9, 5, 5, .5, at=at); ridge = t.noise(13, 8, 4, .55, at=at, kind='FBM'); lip = 1.0 - step(0.0, .030, ab(ridge - .52)); sand = t.noise(480, det=3, rough=.7); drag = t.noise(30, 210, 4, .6, at=t.warp(4, .06, 3)); pit = step(.69, .75, t.noise(110, det=3)); hair = veins(t, 6, t.warp(14, .012, 5), .0045, det=3) * step(.54, .64, t.noise(3, det=4)); cloud = t.noise(3, det=8, rough=.6)
    col = ramp(cloud * .6 + sw * .4, [(.30, '#cabda5'), (.48, '#dcd2bd'), (.62, '#e7dfcd'), (.80, '#f0eadb')]); col = shade(col, .80 + .20 * sand + .20 * drag); col = mix(col, '#a8997f', step(.58, .78, t.noise(7, 4, 7, .62)) * .28); col = mix(col, '#7d705c', hair * .7 + pit * .25)
    h = .0050 * (sw - .5) + .00035 * lip + .0016 * (drag - .5) + .0006 * (sand - .5) - .0010 * pit - .0016 * hair; return col, h, .82 + .10 * sand - .08 * lip, 0.0, 0.0


# ---------------------------------------------------------------- metal
@material('acero', 'Acero cepillado', 'Brushed steel', 'Metal', 1.0)
def steel(t):
    a = t.noise(2, 900, 3, .7); b = t.noise(5, 340, 4, .65); c = t.noise(14, 1500, 2, .6); cloud = t.noise(4, det=7, rough=.58); scratch = step(.735, .765, t.noise(7, 420, 1.0, at=t.warp(3, .03, 2))) ; print_ = step(.55, .72, t.noise(6, det=5)); line = a * .45 + b * .30 + c * .25
    col = ramp(line, [(.30, '#94979b'), (.50, '#b9bbbe'), (.70, '#dcdddf')]); col = shade(col, .95 + .08 * cloud); return col, .000060 * (line - .5) - .000050 * scratch, clamp(.26 + .22 * (1.0 - line) + .10 * cloud + .05 * print_ + .12 * scratch), 1.0, 0.0


@material('hierro_oxidado', 'Hierro oxidado', 'Rusty iron', 'Metal', 1.4, dirt=('#1a0d08', .5, 6))
def rust(t):
    at = t.warp(6, .025, 5); big = t.noise(4, det=10, rough=.66, at=at); mid = t.noise(17, det=8, rough=.66, at=at); fine = t.noise(240, det=5, rough=.72); k = big * .62 + mid * .38; ox = step(.455, .53, k + (fine - .5) * .10); deep = step(.52, .66, k + (fine - .5) * .08); flake = step(.56, .60, t.noise(26, det=7, rough=.6)); run = step(.52, .80, t.noise(52, 5, 6, .62)); pit = step(.62, .72, t.noise(130, det=4))
    iron = shade(ramp(t.noise(7, 60, 5, .6), [(.3, '#4d4c4d'), (.6, '#6a6968'), (.8, '#8a8886')]), .85 + .25 * fine); r = ramp(mid * .55 + fine * .45, [(.24, '#2e1710'), (.40, '#552a19'), (.52, '#7b4224'), (.66, '#a0612f'), (.84, '#c08d57')]); r = mix(r, '#2b1711', deep * .60); r = mix(r, '#b5723a', step(.60, .76, t.noise(60, det=6, rough=.72)) * .50); r = mix(r, '#6e3a35', step(.52, .70, t.noise(8, det=7, rough=.62)) * .45); r = shade(r, .70 + .60 * fine); col = mix(iron, r, ox); col = mix(col, '#7a3a1a', run * (1.0 - ox) * .55); col = mix(col, '#2a120b', pit * ox * .5)
    h = .0010 * ox * (.4 + mid) + .0011 * ox * (fine - .5) + .0009 * flake * ox - .0014 * pit * deep - .0010 * deep; return col, h, clamp(.42 + .44 * ox + .10 * (fine - .5) + .15 * run), (1.0 - ox) * (1.0 - .5 * run), 0.0


@material('oro', 'Oro martillado', 'Hammered gold', 'Metal', .6, soft=5.0, dirt=('#7a4a10', .22, 12))
def gold(t):
    at = t.warp(5, .012, 3); d1, d2, (a, b, c), x, y = t.cells(13, seed=1.0, jit=.9, at=at); e1, e2, (g, i, j), _, _ = t.cells(19, seed=2.0, jit=1.0, at=at); dish = low(d1 * d1, e1 * e1 * .75 + .05); fine = t.noise(300, det=5, rough=.68); scr = step(.70, .75, t.noise(9, 330, 2, at=t.warp(3, .10, 2))) + step(.70, .75, t.noise(330, 11, 2, at=t.warp(3, .10, 2))); cloud = t.noise(6, det=7, rough=.6)
    col = ramp(cloud, [(.25, '#dc9c37'), (.5, '#f3bd58'), (.8, '#ffd682')]); col = shade(col, .90 + .13 * fine); return col, .0105 * dish + .0006 * (t.noise(30, det=4) - .5) + .00006 * fine - .00004 * scr, clamp(.13 + .12 * cloud + .08 * fine + .09 * scr), 1.0, 0.0


@material('cobre', 'Cobre con pátina', 'Copper with patina', 'Metal', 1.4, dirt=('#1d2a22', .45, 9))
def copper(t):
    at = t.warp(5, .03, 6); big = t.noise(4, det=9, rough=.64, at=at); run = t.noise(34, 4, 6, .6, at=t.warp(9, .01, 3)); fine = t.noise(230, det=5, rough=.72); mid = t.noise(24, det=7, rough=.64); k = big * .60 + run * .22 + mid * .18 + (fine - .5) * .07; green = step(.485, .55, k); brown = step(.40, .50, k); dent = t.noise(6, det=2, rough=.4); crust = step(.56, .66, k)
    metal = ramp(mid * .5 + t.noise(6, 200, 3) * .5, [(.3, '#a85a38'), (.5, '#c97a52'), (.75, '#e6a27a')]); col = mix(metal, ramp(fine, [(.3, '#3d231a'), (.7, '#74452f')]), brown * .85); pat = ramp(mid * .45 + fine * .35 + run * .2, [(.26, '#2f6457'), (.42, '#4d8f7e'), (.56, '#7ab8a3'), (.74, '#a9d6c4')]); pat = mix(pat, '#cfe5d8', crust * .40); col = mix(col, pat, green)
    h = .0030 * (dent - .5) + green * (.0004 + .0007 * (fine - .3)) + crust * .0005; return col, h, clamp(.24 + .16 * mid + .30 * brown + .34 * green), clamp((1.0 - green) * (1.0 - .55 * brown)), 0.0


# ---------------------------------------------------------------- cloth
@material('cuero', 'Cuero marrón', 'Brown leather', 'Tela', .5, soft=1.6, dirt=('#1c0d07', .50, 5), worn=(.30, 5))
def leather(t):
    at = t.warp(9, .010, 4); at = t.warp(70, .0030, 3, at); d1, d2, (a, b, c), _, _ = t.cells(120, seed=1.0, jit=1.0, at=at); f1, f2, _, _, _ = t.cells(62, seed=3.0, jit=1.0, at=at); e1, e2, (g, i, j), _, _ = t.cells(27, 19, seed=2.0, jit=1.0, at=t.warp(24, .010, 4, at)); edge = step(.0, .26, (d2 - d1) * .5); mid = step(.0, .20, (f2 - f1) * .5); fold = step(.0, .13, (e2 - e1) * .5); crease = veins(t, 5, t.warp(12, .03, 6), .008, det=5) * step(.47, .60, t.noise(3, det=3)); soft = t.noise(6, det=8, rough=.62); fine = t.noise(620, det=4, rough=.66)
    col = ramp(soft * .75 + a * .10 + fine * .15, [(.28, '#46281a'), (.44, '#633a24'), (.60, '#7e4d31'), (.82, '#9d6a47')]); col = shade(col, .80 + .16 * edge * mid + .20 * fine); col = mix(col, '#24120a', (1.0 - fold) * .22 + (1.0 - mid) * .14 + crease * .50); h = .00020 * edge + .00026 * mid + .00022 * fold + .0014 * (soft - .5) + .00005 * fine - .0006 * crease
    return col, h, clamp(.46 + .14 * (1.0 - edge * mid) - .16 * step(.5, .75, soft) + .14 * fine + .15 * crease), 0.0, 0.0


def threads(t, nx, ny, twill):
    """cloth: gives (warp on top?, height of the thread 0..1, dice of the warp thread, dice of the weft thread, along)"""
    at = t.warp(11, .0012, 3); at = t.warp(70, .0005, 2, at); x, y = at[0] * nx, at[1] * ny; i, j = floor(x), floor(y); fx, fy = x - i, y - j; wi, wj = t.dice(mod(i, nx), 1.0, 21.0), t.dice(2.0, mod(j, ny), 22.0); n = twill + 1.0
    top = less(mod(i + j, n), twill - .5) if twill > 1 else less(mod(i + j, 2.0), .5); pw = (mod(i + j, n) + fy) / twill if twill > 1 else fy; pf = fx
    round_w, round_f = sqrt(1.0 - (fx * 2 - 1) * (fx * 2 - 1) * (.85 + .3 * wi[0])), sqrt(1.0 - (fy * 2 - 1) * (fy * 2 - 1) * (.85 + .3 * wj[0])); hw, hf = round_w * (.55 + .45 * sqrt(sin(clamp(pw) * math.pi))), round_f * (.55 + .45 * sqrt(sin(clamp(pf) * math.pi))) * (.8 if twill > 1 else 1.0); return top, lerp(hf, hw, top), wi, wj, fx, fy


@material('mezclilla', 'Mezclilla', 'Denim', 'Tela', .16, dirt=('#0b1020', .55, 4), worn=(.35, 4))
def denim(t):
    top, h, wi, wj, fx, fy = threads(t, 240, 240, 3.0); slub = t.noise(240, 9, 3, .6); slub2 = t.noise(9, 240, 3, .6); fib = t.noise(700, 170, 3, .7); fade = t.noise(4, det=7, rough=.6); fade2 = t.noise(120, 5, 4, .6)
    blue = ramp(wi[0] * .35 + slub * .45 + fade2 * .2, [(.22, '#16223a'), (.45, '#253a5c'), (.65, '#3a5479'), (.85, '#637ea2')]); blue = mix(blue, '#a9bbd3', step(.46, .78, fade) * h * .45); white = ramp(wj[0] * .5 + slub2 * .5, [(.25, '#8f98a8'), (.7, '#cdd2da')]); col = shade(mix(white, blue, top), .50 + .52 * h + .22 * (fib - .5)); hh = .00030 * h + .00005 * (fib - .5) + .00010 * (slub - .5) + .0007 * (fade - .5); return col, hh, .86 + .10 * (1.0 - h), 0.0, 0.0


@material('lino', 'Lino', 'Linen', 'Tela', .18, dirt=('#5c4a34', .55, 4), worn=(.12, 4))
def linen(t):
    top, h, wi, wj, fx, fy = threads(t, 170, 170, 1.0); sw, sf = t.noise(170, 7, 3, .65), t.noise(7, 170, 3, .65); fib = t.noise(620, det=3, rough=.7); thick = step(.55, .75, lerp(sf, sw, top)); tone = lerp(wj[0] * .5 + sf * .5, wi[0] * .5 + sw * .5, top)
    col = ramp(tone, [(.22, '#a5957a'), (.42, '#c4b697'), (.60, '#d8ccb1'), (.82, '#ece3cd')]); col = mix(col, '#8d7a5b', step(.80, .97, lerp(wj[1], wi[1], top)) * .4); col = shade(col, .55 + .46 * h + .24 * (fib - .5)); return col, .00040 * h * (.85 + .5 * thick) + .00006 * (fib - .5) + .0009 * (t.noise(4, det=5) - .5), .84 + .12 * (1.0 - h), 0.0, 0.0


@material('ceramica', 'Azulejos', 'Ceramic tiles', 'Otros', 1.2, dirt=('#2c2a24', .35, 6))
def tiles(t):
    at = t.warp(18, .0010, 3); (a, b, c), d, x, y, dx, dy = t.bricks(10, 10, 0.0, at); k = .006; q = k - sqrt(high(k - dx, 0.0) * high(k - dx, 0.0) + high(k - dy, 0.0) * high(k - dy, 0.0)); e = low(d, q); chip = (t.noise(70, det=4, rough=.6) - .5) * .0026; tile = step(.0016, .0034, e + chip); lip = step(.0, .012, e - .0018); wave = t.noise(22, det=3, rough=.45, plus=a); fine = t.noise(330, det=3, rough=.6); cloud = t.noise(15, det=6, rough=.6, plus=b); craze = 1.0 - step(.004, .014, (lambda z: (z[1] - z[0]) * .5)(t.cells(150, seed=3.0, at=t.warp(50, .003, 3))))
    glaze = ramp(a * .55 + cloud * .45, [(.18, '#0f4a4e'), (.38, '#176a6b'), (.55, '#2a8784'), (.72, '#4ba39b'), (.92, '#86c4b6')]); glaze = mix(glaze, '#0d3a3f', (1.0 - lip) * .55); glaze = mix(glaze, '#0c3134', craze * .28); glaze = mix(glaze, '#c9a77e', (1.0 - step(.0016, .0042, e + chip * 1.6)) * .8); spot = step(.72, .76, t.noise(210, det=2)); glaze = mix(glaze, '#0c3336', spot * .5); sand = t.noise(520, det=3, rough=.7); grout = shade(ramp(t.noise(9, det=6, rough=.6), [(.3, '#8f8a7e'), (.7, '#bdb7a8')]), .7 + .5 * sand)
    h = tile * (.0022 + .0010 * lip + .0009 * (wave - .5) + .050 * (x * (b - .5) + y * (c - .5)) * .35 - .00003 * craze) + (1.0 - tile) * .0006 * sand; return mix(grout, glaze, tile), h, lerp(.86, .07 + .10 * cloud + .10 * craze + .25 * spot, tile), 0.0, 0.0
