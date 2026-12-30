"""Facades of downtown Mendoza by period. A building is one or more fronts (corner ones have the 'ochava') with the same style."""
import math, random
from malla import Frente
TOLDOS = ['toldo_rojo', 'toldo_verde', 'toldo_azul', 'toldo_crema']
def celda(i, dib=False): c, r = i % 8, (i//8) % 2+(2 if dib else 0); return (c/8+.001, r/4+.001, (c+1)/8-.001, (r+1)/4-.001)
def ventana(f, R, a, b, c, e, d, marco='metal_blanco', det=1, hojas=2):          # what goes inside an opening whose back is at depth d
    if det:
        f.cara('ventana', a, b, c, e, d, celda(R.randrange(16))); w, k = .055, .05
        for x0, x1, y0, y1 in ((a, a+w, c, e), (b-w, b, c, e), (a+w, b-w, c, c+w), (a+w, b-w, e-w, e)): f.cara(marco, x0, x1, y0, y1, d+k)
        f.q(marco, [(a+w, c, d+k), (a+w, c, d), (a+w, e, d), (a+w, e, d+k)][::-1]); f.q(marco, [(b-w, c, d+k), (b-w, c, d), (b-w, e, d), (b-w, e, d+k)])
        f.q(marco, [(a, c+w, d+k), (b, c+w, d+k), (b, c+w, d), (a, c+w, d)])
        for i in range(1, hojas): x = a+(b-a)*i/hojas; f.caja(marco, x-.035, x+.035, c+w, e-w, d, d+k, 'fe')
    else: f.cara('ventana', a, b, c, e, d, celda(R.randrange(16), True))
def persiana(f, R, a, b, c, e, d):
    h = (e-c)*R.choice([.15, .3, .5, .75, 1.]); f.caja('chapa', a, b, e-h, e, d, d+.06, 'fb')
def baranda(f, mat, a, b, y, d, h=1., paso=.13, det=1, lados=0.):                # railing in front at depth d; lados: length of the returns to the wall
    f.caja(mat, a, b, y+h-.05, y+h, d-.05, d, 'ftb' if det else 'ft'); f.caja(mat, a, b, y+.06, y+.1, d-.04, d-.01, 'ft')
    if det:
        n = max(2, int((b-a)/paso))
        for i in range(n+1): x = a+(b-a)*i/n; f.caja(mat, max(a, x-.009), min(b, x+.009), y+.1, y+h-.05, d-.035, d-.017, 'fe' if i % 4 == 0 else 'f')
    if lados:
        for x in (a, b):
            f.caja(mat, x-.02, x+.02, y+h-.05, y+h, d-lados, d, 'fet')
            for i in range(int(lados/.2)+1): z = d-lados*i/max(1, int(lados/.2)); f.caja(mat, x-.01, x+.01, y, y+h-.05, z-.02, z, 'fe')
def balaustres(f, mat, a, b, y, d, h=.95, det=1):
    f.caja(mat, a, b, y, y+.14, d-.24, d); f.caja(mat, a, b, y+h-.14, y+h, d-.26, d+.03)
    n = max(1, round((b-a)/2.4))
    for i in range(n+1): x = a+(b-a)*i/n; f.caja(mat, max(a, x-.17), min(b, x+.17), y+.14, y+h-.14, d-.22, d-.01, 'fe')
    if det:
        k = int((b-a)/.24)
        for i in range(k): x = a+(b-a)*(i+.5)/k; f.q(mat, [(x-.04, y+.14, d-.08), (x+.04, y+.14, d-.08), (x+.07, y+.36, d-.05), (x-.07, y+.36, d-.05)]); f.q(mat, [(x-.07, y+.36, d-.05), (x+.07, y+.36, d-.05), (x+.035, y+h-.14, d-.08), (x-.035, y+h-.14, d-.08)])
def aire(f, a, y, d): f.caja('metal_blanco', a, a+.8, y, y+.56, d, d+.3, 'fetb'); f.cara('metal_negro', a+.08, a+.5, y+.07, y+.49, d+.302)
def cornisa(f, mat, y, alto, sal, a=0, b=None):
    b = f.L if b is None else b; f.perfil(mat, a, b, [(y, 0), (y, sal*.18), (y+alto*.25, sal*.18), (y+alto*.32, sal*.42), (y+alto*.55, sal*.6), (y+alto*.6, sal*.95), (y+alto*.92, sal), (y+alto, sal), (y+alto+.001, 0)])
# ------------------------------------------------------------------ ground floor
def local(f, R, a, b, alto, frente, det=1, pilar='granito'):               # one shop between two pillars
    y1 = alto-1.0; yb = R.choice([.35, .5, .08]); h = -.22; fondo = -2.6 if det else -.5; V = R.randrange(8); base = pilar; mm = R.choice(['aluminio', 'metal_negro', 'metal_marron', 'metal_blanco'])
    cerrado = R.random() < .1
    if cerrado:
        f.pared(frente, a, b, 0, alto, [(a+.05, b-.05, 0, y1)], .18); f.cara('chapa', a+.05, b-.05, 0, y1, -.18, [0, 0, (b-a)/.36, y1/.36]); f.caja('metal_negro', a+.05, b-.05, y1-.3, y1, -.18, .02, 'fb')
    else:
        pw = 1.15; lado = R.random() < .5; pa = a+.12 if lado else b-.12-pw; pb = pa+pw; va, vb = (pb, b-.12) if lado else (a+.12, pa)
        f.pared(frente, a, b, 0, alto, [(a+.12, b-.12, 0, y1)], 0)
        # shop room: side walls, ceiling, floor, back
        A, B = a+.12, b-.12; u0, w0 = V % 4/4, V//4/2; f.cara('vidriera', A, B, 0, y1, fondo, (u0+.004, w0+.006, u0+.246, w0+.494))
        f.q('int_pared', [(A, 0, .0), (A, 0, fondo), (A, y1, fondo), (A, y1, 0)]); f.q('int_pared', [(B, 0, fondo), (B, 0, 0), (B, y1, 0), (B, y1, fondo)])
        f.q('int_piso', [(A, .02, 0), (B, .02, 0), (B, .02, fondo), (A, .02, fondo)]); f.q('int_techo', [(A, y1, fondo), (B, y1, fondo), (B, y1, 0), (A, y1, 0)])
        if det:                                          # stands behind the glass
            n = max(1, int((vb-va)/1.3))
            for i in range(n):
                x = va+(vb-va)*(i+.5)/n; hh = R.uniform(.5, 1.15); w = R.uniform(.25, .42); f.caja(R.choice(['int_mueble', 'metal_blanco', 'int_mueble', 'int_techo']), x-w, x+w, .02, hh, -1.25, -.65, 'fet')
                k = R.randrange(8); ku, kw = k % 4/4, k//4/2; ox = R.random()*.1; f.caja('vidriera', x-w*.7, x+w*.7, hh, hh+.42, -1.05, -.8, 'e'); f.cara('vidriera', x-w*.7, x+w*.7, hh, hh+.42, -.8, (ku+.03+ox, kw+.11, ku+.12+ox, kw+.15))
        # front: plinth, frame, glass, door
        if yb > .1: f.caja(base, va, vb, 0, yb, h-.05, h+.12, 'ft')
        f.cara('vidrio', va, vb, yb, y1, h); m = .06; n = max(1, round((vb-va)/1.7))
        for i in range(n+1): x = min(vb-m, max(va, va+(vb-va)*i/n-m/2)); f.caja(mm, x, x+m, yb, y1, h-.03, h+.05, 'fe')
        f.caja(mm, va, vb, y1-m, y1, h-.03, h+.05, 'fb'); f.caja(mm, va, vb, yb, yb+m, h-.03, h+.05, 'ft')
        if vb-va > 1: f.caja(mm, va, vb, y1-.62, y1-.57, h-.03, h+.04, 'ftb')
        q = h-.02; f.cara('vidrio', pa+.09, pb-.09, .3, 2.12, q); f.caja(mm, pa, pa+.09, 0, 2.2, q-.03, q+.05, 'fe'); f.caja(mm, pb-.09, pb, 0, 2.2, q-.03, q+.05, 'fe'); f.caja(mm, pa+.09, pb-.09, 0, .3, q-.03, q+.05, 'ft'); f.caja(mm, pa+.09, pb-.09, 2.12, 2.2, q-.03, q+.05, 'fbt'); f.caja(mm, pa, pb, 2.2, y1, q-.03, q+.03, 'f')
        if det: tx = pb-.2 if lado else pa+.16; f.caja('aluminio', tx, tx+.035, .85, 1.35, q+.07, q+.11, 'fetb')
    # board with the sign
    c = R.randrange(48); cu, cv = c % 4/4, (c//4)*170/2048; fo = R.choice(['metal_negro', 'metal_blanco', 'madera', 'metal_marron', 'metal_negro']); f.caja(fo, a+.05, b-.05, y1+.05, alto-.08, 0, .12, 'fetb')
    hh = alto-.08-(y1+.05)-.12; w = min(b-a-.4, hh*3.012*1.15); x = (a+b)/2; f.caja('metal_negro', x-w/2-.03, x+w/2+.03, y1+.08, y1+.14+hh, .12, .15, 'etb'); f.cara('cartel', x-w/2-.03, x+w/2+.03, y1+.08, y1+.14+hh, .155, (cu+.001, cv+.001, cu+.249, cv+170/2048-.001))
    if R.random() < .34 and det:
        t = R.choice(TOLDOS); s = R.uniform(1., 1.45); y = y1+.02; f.q(t, [(a+.1, y-.55, s), (b-.1, y-.55, s), (b-.1, y, .16), (a+.1, y, .16)]); f.cara(t, a+.1, b-.1, y-.8, y-.55, s)
        f.q(t, [(a+.1, y-.55, .16), (a+.1, y-.55, s), (a+.1, y, .16)]); f.q(t, [(b-.1, y-.55, s), (b-.1, y-.55, .16), (b-.1, y, .16)]); 
    elif R.random() < .2 and det:                         # sign across the pavement
        c = R.randrange(48); cu, cv = c % 4/4, (c//4)*170/2048; x = R.choice([a+.3, b-.3]); y = alto+.15; f.caja('metal_negro', x-.05, x+.05, y, y+.62, .1, 1.5, 'ftb'); uv = [(cu+.249, cv+.0825), (cu+.001, cv+.0825), (cu+.001, cv+.001), (cu+.249, cv+.001)]
        f.q('cartel', [(x-.052, y, .1), (x-.052, y, 1.5), (x-.052, y+.62, 1.5), (x-.052, y+.62, .1)], [(cu+.001, cv+.082), (cu+.249, cv+.082), (cu+.249, cv+.001), (cu+.001, cv+.001)]); f.q('cartel', [(x+.052, y, 1.5), (x+.052, y, .1), (x+.052, y+.62, .1), (x+.052, y+.62, 1.5)], [(cu+.001, cv+.082), (cu+.249, cv+.082), (cu+.249, cv+.001), (cu+.001, cv+.001)])
def portal(f, R, a, b, alto, frente, piedra, det=1):      # door of the building
    w = min(1.7, b-a-.4); x = (a+b)/2; y = min(2.9, alto-.6); f.pared(piedra, a, b, 0, alto, [(x-w/2, x+w/2, 0, y)], .5); d = -.5; m = R.choice(['madera', 'madera', 'metal_negro', 'metal_marron'])
    f.cara('ventana', x-w/2, x+w/2, 2.25, y, d, celda(R.randrange(16))); f.caja(m, x-w/2, x+w/2, 2.17, 2.27, d, d+.07, 'ftb')
    for k in (0, 1):
        p, q = (x-w/2, x) if not k else (x, x+w/2); f.cara(m, p, q, 0, 2.17, d+.03)
        if det:
            for y0, y1 in ((.2, .85), (1., 2.02)): f.caja(m, p+.1, q-.1, y0, y1, d+.03, d+.06, 'fetb')
            f.caja('aluminio', (q-.09) if not k else (p+.05), (q-.05) if not k else (p+.09), .95, 1.25, d+.06, d+.11, 'fe')
    f.caja('granito', x-w/2, x+w/2, 0, .12, -.5, .0, 'ft'); f.caja('metal_negro', x-w/2-.5, x-w/2-.32, 1.3, 1.65, 0, .03, 'fetb')
def planta_baja(f, R, alto, frente, pilar, det=1, puerta=True, a=0., b=None):
    b = f.L if b is None else b; p = .42; n = max(1, round((b-a)/R.uniform(4.6, 6.6))); w = (b-a)/n; k = R.randrange(n) if puerta and n > 1 else -1
    for i in range(n):
        s0, s1 = a+w*i, a+w*(i+1); f.caja(pilar, s0, s0+p/2, 0, alto, 0, .06, 'fe'); f.caja(pilar, s1-p/2, s1, 0, alto, 0, .06, 'fe')
        if i == k:
            c = 2.6; portal(f, R, s0+p/2, s0+p/2+c, alto, frente, pilar, det)
            if s1-p/2-(s0+p/2+c) > 1.9: local(f, R, s0+p/2+c, s1-p/2, alto, frente, det, pilar)
            else: f.cara(pilar, s0+p/2+c, s1-p/2, 0, alto, 0)
        elif s1-s0-p > 1.8: local(f, R, s0+p/2, s1-p/2, alto, frente, det, pilar)
        else: portal(f, R, s0+p/2, s1-p/2, alto, frente, pilar, det)
# ------------------------------------------------------------------ styles: each one draws from the ground up and gives back the height
def italiana(f, R, S, det):                               # 1880-1920, one or two tall floors, mouldings, balustrade
    m, z = S['muro'], S['piedra']; y = 4.6; planta_baja(f, R, y, m, z, det, S['puerta'])
    f.perfil(m, 0, f.L, [(y, 0), (y, .12), (y+.12, .2), (y+.24, .2), (y+.241, 0)]); y += .24
    for p in range(S['pisos']-1):
        h = 4.5; n = max(1, round(f.L/S['modulo'])); w = f.L/n; v = [(w*(i+.5)-.6, w*(i+.5)+.6, y+.12, y+3.25) for i in range(n)]; f.pared(m, 0, f.L, y, y+h, v, .24)
        for a, b, c, e in v:
            ventana(f, R, a, b, c, e, -.24, S['marco'], det)
            if det:
                for s0, s1 in ((a-.2, a), (b, b+.2)): f.caja(z if S['dos'] else m, s0, s1, c, e, 0, .07, 'fe')
                f.caja(m, a-.26, b+.26, e, e+.22, 0, .1, 'fetb'); f.perfil(m, a-.36, b+.36, [(e+.4, 0), (e+.4, .12), (e+.48, .24), (e+.56, .26), (e+.561, 0)])
                if S['frontis']: f.q(m, [(a-.36, e+.56, .22), (b+.36, e+.56, .22), ((a+b)/2, e+.98, .22)]); f.q(m, [(b+.36, e+.56, .24), (b+.36, e+.56, 0), ((a+b)/2, e+1., 0), ((a+b)/2, e+1., .24)]); f.q(m, [(a-.36, e+.56, 0), (a-.36, e+.56, .24), ((a+b)/2, e+1., .24), ((a+b)/2, e+1., 0)])
            bw = .45; f.caja(m, a-bw, b+bw, y-.02, y+.14, 0, .7, 'fetb'); baranda(f, 'metal_negro', a-bw+.04, b+bw-.04, y+.14, .66, .95, .12, det, .62)
            if det:
                for x in (a-bw+.12, b+bw-.26): f.q(m, [(x, y-.02, .55), (x, y-.5, 0), (x+.14, y-.5, 0), (x+.14, y-.02, .55)][::1]); f.q(m, [(x, y-.02, 0), (x, y-.5, 0), (x, y-.02, .55)]); f.q(m, [(x+.14, y-.02, .55), (x+.14, y-.5, 0), (x+.14, y-.02, 0)])
        if det:
            for i in range(n+1): x = min(f.L-.3, max(0, w*i-.15)); f.caja(m, x, x+.3, y, y+h-.45, 0, .1, 'fe'); f.caja(m, x-.03 if x > .1 else x, x+.33, y+h-.65, y+h-.45, 0, .15, 'fetb')
        y += h
    cornisa(f, m, y-.4, .75, .6)
    if det:
        k = int(f.L/.45)
        for i in range(k): x = f.L*(i+.5)/k; f.caja(m, x-.08, x+.08, y-.2, y-.04, .1, .34, 'fe')
    y += .35; balaustres(f, m, 0, f.L, y, .02, .95, det); return y, y
def racional(f, R, S, det):                               # 1930-1955, horizontal bands, a vertical body, rounded calm
    m, z = S['muro'], S['piedra']; y = 4.1; planta_baja(f, R, y, m, z, det, S['puerta']); f.caja(m, 0, f.L, y, y+.16, 0, .85 if S['alero'] else .2, 'fetb'); y += .16; n = max(1, round(f.L/S['modulo'])); w = f.L/n; H = S['pisos']-1; c = n//2 if n > 2 else -1
    for p in range(H):
        h = 3.2; dd = det and p < 5; v = []
        for i in range(n): k = 1.5 if i == c else min(2.2, w-.9); v.append((w*(i+.5)-k/2, w*(i+.5)+k/2, y+(.15 if i == c else .95), y+2.55))
        f.pared(m, 0, f.L, y, y+h, v, .2)
        for i, (a, b, c0, e) in enumerate(v):
            ventana(f, R, a, b, c0, e, -.2, S['marco'], dd, 3 if b-a > 1.8 else 2)
            if R.random() < .4: persiana(f, R, a+.02, b-.02, c0+.05, e, -.14)
            if i == c: f.caja(m, a-.5, b+.5, y-.04, y+.12, 0, .95, 'fetb'); baranda(f, 'metal_negro' if S['dos'] else 'metal_blanco', a-.46, b+.46, y+.12, .92, .9, .3, dd, .88)
            elif dd: f.caja(S['dos'] and z or m, a-.08, b+.08, c0-.09, c0, 0, .08, 'fetb')
        if dd or p % 2: f.caja(m, 0, f.L, y+2.62, y+2.72, 0, .12, 'fetb'); f.caja(m, 0, f.L, y+.72, y+.82, 0, .06, 'ftb')
        y += h
    if c >= 0:
        for x in (w*c+.08, w*(c+1)-.33): f.caja(z, x, x+.25, 4.26, y+1.6, 0, .22, 'fet')
    f.caja(m, 0, f.L, y, y+.95, -.2, .1, 'ftbi'); f.q(m, [(0, y+.95, -.2), (f.L, y+.95, -.2), (f.L, y, -.2), (0, y, -.2)][::1]); 
    if S['dos'] and f.L > 6: x = f.L/2; f.caja('metal_blanco', x-.03, x+.03, y+.95, y+5.2, -.1, -.04, 'fe')
    return y, y
def depto(f, R, S, det):                                  # 1960-1985 flats with balconies
    m, z = S['muro'], S['piedra']; y = 4.; planta_baja(f, R, y, 'rev_gris' if S['dos'] else m, z, det, S['puerta']); f.caja('hormigon', 0, f.L, y, y+.3, 0, 1.15, 'fetb'); y += .3; n = max(1, round(f.L/S['modulo'])); w = f.L/n; bal = S['balcon']; H = S['pisos']-1
    for p in range(H):
        h = 2.85; dd = det and p < 4; v = []
        for i in range(n):
            x = w*(i+.5); B = (i+bal) % 2 == 0
            v.append((x-w*.36, x+w*.36, y+.08, y+2.3) if B else (x-.75, x+.75, y+1., y+2.3))
        f.pared(m, 0, f.L, y, y+h, v, .18)
        for i, (a, b, c0, e) in enumerate(v):
            ventana(f, R, a, b, c0, e, -.18, S['marco'], dd, 3 if b-a > 1.9 else 2)
            if R.random() < .5: persiana(f, R, a+.02, b-.02, c0+.05, e, -.12)
            if (i+bal) % 2 == 0:
                s0, s1 = max(0.02, w*i+.12), min(f.L-.02, w*(i+1)-.12); f.caja('hormigon', s0, s1, y-.06, y+.08, 0, 1.25, 'fetb')
                if S['reja'] == 0: baranda(f, 'metal_negro', s0+.03, s1-.03, y+.08, 1.22, .95, .13, dd, 1.15)
                elif S['reja'] == 1: f.caja(z if S['dos'] else m, s0, s1, y+.08, y+.95, 1.13, 1.25); f.caja(z if S['dos'] else m, s0, s0+.1, y+.08, y+.95, 0, 1.13, 'et'); f.caja(z if S['dos'] else m, s1-.1, s1, y+.08, y+.95, 0, 1.13, 'et'); f.q(m, [(s1, y+.08, 1.13), (s0, y+.08, 1.13), (s0, y+.95, 1.13), (s1, y+.95, 1.13)])
                else: f.caja('vidrio', s0+.03, s1-.03, y+.14, y+.9, 1.2, 1.21, 'f'); f.caja('aluminio', s0, s1, y+.9, y+.96, 1.17, 1.24, 'fetb'); f.caja('hormigon', s0, s0+.06, y+.08, y+.96, 0, 1.24, 'fet'); f.caja('hormigon', s1-.06, s1, y+.08, y+.96, 0, 1.24, 'fet')
                if dd and R.random() < .35: q = R.uniform(s0+.3, s1-.8); f.caja('int_mueble', q, q+.4, y+.08, y+.42, .7, 1.05, 'fet'); planta(f, R, q+.2, y+.42, .88)
            elif R.random() < .4 and dd: aire(f, (a+b)/2-.4, y+.3, 0)
        f.caja('hormigon', 0, f.L, y+h-.22, y+h-.02, 0, .05, 'ftb'); y += h
    f.caja('hormigon', 0, f.L, y, y+1.05, -.18, .06, 'ft'); f.q('hormigon', [(f.L, y, -.18), (0, y, -.18), (0, y+1.05, -.18), (f.L, y+1.05, -.18)]); return y, y
def oficina(f, R, S, det):                                # 1970-2015 curtain wall
    z = S['piedra']; y = 4.6; planta_baja(f, R, y, 'metal_negro', z, det, S['puerta']); f.caja('aluminio', 0, f.L, y, y+.35, 0, 1.4, 'fetb'); y += .35; H = S['pisos']-1; h = 3.4; Y = y+H*h; n = max(2, round(f.L/1.55)); w = f.L/n
    for p in range(H):
        f.cara(S['antepecho'], 0, f.L, y, y+.85, -.02); f.cara('torre_vidrio', 0, f.L, y+.85, y+h, -.04); f.caja('aluminio', 0, f.L, y+.82, y+.9, -.04, .07, 'ftb'); f.caja('aluminio', 0, f.L, y+h-.05, y+h+.03, -.04, .07, 'ftb'); y += h
    for i in range(n+1): x = min(f.L-.07, max(0, w*i-.035)); f.caja('aluminio', x, x+.07, 4.95, Y, -.04, .13 if i % 2 or not S['dos'] else .3, 'fe')
    f.caja(z, 0, f.L, Y, Y+1.4, -.2, .15, 'fetb'); f.q(z, [(f.L, Y, -.2), (0, Y, -.2), (0, Y+1.4, -.2), (f.L, Y+1.4, -.2)]); return Y, Y
def comercio(f, R, S, det):                               # low modern shop building with a blind front above
    m = S['muro']; y = 4.2; planta_baja(f, R, y, m, S['piedra'], det, S['puerta']); h = 3.4*(S['pisos']-1)+.9; n = max(1, round(f.L/S['modulo'])); w = f.L/n; v = []
    if S['pisos'] > 1: v = [(w*i+.35, w*(i+1)-.35, y+.8, y+2.7) for i in range(n)]
    f.pared(m, 0, f.L, y, y+h, v, .2)
    for a, b, c, e in v: ventana(f, R, a, b, c, e, -.2, S['marco'], det, max(2, round((b-a)/1.1))); f.caja(S['piedra'], a-.1, b+.1, e, e+.16, 0, .32, 'fetb')
    if S['dos']:
        k = int(f.L/.6)
        for i in range(k): x = f.L*(i+.5)/k; f.caja('metal_marron' if S['reja'] else 'aluminio', x-.05, x+.05, y+.2, y+h-.3, .1, .28, 'fe')
    f.caja(m, 0, f.L, y+h, y+h+.12, -.24, .12, 'ftb'); return y+h-.7, y+h
def planta(f, R, s, y, d):                                # a small plant: crossed leaves
    for k in range(3):
        a = R.random()*3.1; c, e = math.cos(a)*.35, math.sin(a)*.35; f.g.poly('hojas', [f.P(s-c, y-.05, d-e), f.P(s+c, y-.05, d+e), f.P(s+c, y+.6, d+e), f.P(s-c, y+.6, d-e)], [(0, .5), (.5, .5), (.5, 0), (0, 0)])
ESTILOS = dict(italiana=italiana, racional=racional, depto=depto, oficina=oficina, comercio=comercio)
GUSTO = None                                            # materials that one side of a block may use, so that it is drawn in few goes
def de(R, L):
    q = [x for x in L if GUSTO is None or x in GUSTO]; return R.choice(q or L)
def ficha(R, estilo=None, pisos=None):
    e = estilo or R.choices(['italiana', 'racional', 'depto', 'oficina', 'comercio'], [24, 26, 28, 8, 14])[0]
    p = pisos or dict(italiana=lambda: R.choice([2, 2, 3]), racional=lambda: R.randint(3, 7), depto=lambda: R.randint(6, 12), oficina=lambda: R.randint(6, 11), comercio=lambda: R.choice([1, 2, 2]))[e]()
    muro = dict(italiana=['rev_crema', 'rev_blanco', 'rev_ocre', 'rev_rosa', 'rev_viejo', 'rev_celeste', 'estuco', 'piedra'], racional=['rev_crema', 'rev_blanco', 'rev_gris', 'travertino', 'rev_verde', 'piedra', 'rev_viejo'], depto=['rev_crema', 'rev_blanco', 'ladrillo', 'ladrillo', 'hormigon', 'ladrillo_gris', 'revest', 'rev_ocre'], oficina=['hormigon'], comercio=['rev_blanco', 'ladrillo', 'hormigon', 'rev_gris', 'ladrillo_blanco', 'estuco'])[e]
    return dict(estilo=e, pisos=p, muro=de(R, muro), piedra=de(R, dict(italiana=['granito', 'sillares', 'piedra'], racional=['granito', 'travertino', 'marmol_negro'], depto=['granito', 'marmol_verde', 'travertino', 'marmol_negro'], oficina=['granito', 'marmol_negro', 'travertino'], comercio=['granito', 'marmol_negro', 'travertino'])[e]),
                marco=R.choice(dict(italiana=['metal_marron', 'metal_blanco', 'metal_marron'], racional=['metal_negro', 'metal_blanco', 'aluminio'], depto=['aluminio', 'metal_blanco', 'metal_negro'], oficina=['aluminio'], comercio=['aluminio', 'metal_negro'])[e]), modulo=R.uniform(*dict(italiana=(2.7, 3.4), racional=(2.9, 3.8), depto=(3.2, 4.2), oficina=(3, 4), comercio=(3.2, 5))[e]),
                dos=R.random() < .5, frontis=R.random() < .5, alero=R.random() < .6, balcon=R.randrange(2), reja=R.randrange(3), antepecho=R.choice(['torre_vidrio', 'aluminio', 'metal_negro']), puerta=True)
def edificio(g, R, planta_, fr, S, det=1):                # planta_: polygon (x,z), counter-clockwise seen from above with x right and z down = clockwise in maths; fr: indices of the edges with a facade (0 party wall, 1 front)
    n = len(planta_); E = [(planta_[i], planta_[(i+1) % n]) for i in range(n)]; y = yp = 0
    nor = []
    for a, b in E: dx, dz = b[0]-a[0], b[1]-a[1]; k = math.hypot(dx, dz); nor.append((-dz/k, dx/k, k))        # outward normal of an edge walked with the street on the right hand of the viewer
    def giro(i, j):
        if not (fr[i] and fr[j]): return 0.
        c = nor[i][0]*nor[j][0]+nor[i][1]*nor[j][1]; return math.tan(math.acos(max(-1, min(1, c)))/2)
    for i, (a, b) in enumerate(E):
        if fr[i]: F = Frente(g, a, nor[i][:2], nor[i][2], giro(i-1, i), giro(i, (i+1) % n)); T = dict(S); T['puerta'] = nor[i][2] > 9; y, yp = ESTILOS[S['estilo']](F, random.Random(R.random()), T, det)
    med = S['muro'] if S['muro'] not in ('revest', 'travertino', 'hormigon') and R.random() < .8 else R.choice([x for x in GUSTO or () if x.startswith('rev_')] or ['rev_gris'])
    for i, (a, b) in enumerate(E):
        if not fr[i]: F = Frente(g, a, nor[i][:2], nor[i][2]); F.cara(med, 0, F.L, 0, y+.9, 0)
    g.poly('membrana', [(p[0], y, p[1]) for p in planta_])
    cx = sum(p[0] for p in planta_)/n; cz = sum(p[1] for p in planta_)/n
    if S['pisos'] > 3:                                    # lift room and water tank
        g.caja(med, cx-2, cx+2, y, y+2.8, cz-1.6, cz+1.6); g.tubo('hormigon', (cx+3, y, cz), (cx+3, y+2.2, cz), .9, .9, 12, True)
    return y
