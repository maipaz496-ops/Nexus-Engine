"""Places the landmark buildings (made apart in Blender) in the ground that ciudad.py keeps for them, and brings the parked cars."""
import json, os, shutil, struct
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); OTRO = {'ventana': 'cristal', 'ventana_luz': 'cristal_luz', 'vidriera': 'cristal_tienda'}
def leer(r): b = open(r, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+n]), b[20+n:]
def caja(r):
    j, _ = leer(r); q = [j['accessors'][p['attributes']['POSITION']] for m in j['meshes'] for p in m['primitives']]; return np.min([a['min'] for a in q], 0), np.max([a['max'] for a in q], 0)
def cambios(dir, n, A, usados):                         # copies the model and says which of our materials goes on each of its own
    r = dir+'/'+n+'.glb'; J, resto = leer(r); niveles = any('_LOD' in q['name'] for q in J['meshes'])
    if not niveles:
        for q in J['meshes']: q['name'] += '_NOLOD'
    t = json.dumps(J, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); open(A+'/Ciudad/'+n+'.glb', 'wb').write(struct.pack('<IIIII', 0x46546C67, 2, 20+len(t)+len(resto), len(t), 0x4E4F534A)+t+resto); m = [OTRO.get(q['name'], q['name']) for q in J['materials']]; usados.update(m); return {str(k): 'Assets/Materials/%s.nxmat' % q for k, q in enumerate(m)}
def chorro(n, vel, vida, angulo, ancho): return dict(ParticleEmitter=dict(blend='alpha', space='world', shape='cone', maxParticles=int(n*vida*1.1)+4, rate=n, duration=5, loop=True, playOnStart=True, lifeMin=vida*.8, lifeMax=vida, speedMin=vel*.93, speedMax=vel, shapeSize=.04, coneAngle=angulo, gravity=1, drag=.1, sizeStart=ancho, sizeEnd=ancho*3, sizeVariance=.4, colorStart=[.93, .97, 1], colorEnd=[.86, .93, .98], alphaStart=.42, alphaEnd=.05, fadeIn=.05))
def poner(dir, hitos, A, objeto, usados, tapas, YV, plaza, hay):
    import math
    def traer(n, choca):
        c = dict(Model=dict(path='Assets/Ciudad/%s.glb' % n, materialOverrides=cambios(dir, n, A, usados)))
        if choca: c['Collider'] = dict(shape='mesh', center=[0, 0, 0], rotation=[0, 0, 0], size=[1, 1, 1], radius=.5, height=2, mesh='', isTrigger=False, layer=0, friction=.6, bounce=0)
        return c
    for i, j, s, a, b, n, (x, z) in hitos:
        objeto(n.replace('_', ' ').title(), traer(n, True), (x, YV, z)); lo, hi = caja(dir+'/'+n+'.glb')
        if n == 'pasaje_san_martin': tapas.append((x-52, x-3, z-39, z-3, 19, 9.6))
        elif n == 'edificio_gomez': tapas.append((x+3, x+13, z+3, z+13, 40))
        elif n == 'legislatura' or n == 'iglesia_san_nicolas': tapas.append((x+lo[0]*.7, x+hi[0]*.7, *sorted((z+(4 if s == 'N' else -4), z+(14 if s == 'N' else -14))), hi[1]*.35))
        elif n == 'teatro_independencia': tapas.append((x-42, x-4, z-17, z+17, 12))
    if hay('fuente_plaza'):
        objeto('Fuente', traer('fuente_plaza', True), (plaza[0], YV, plaza[1])); objeto('Chorro', chorro(170, 9.2, 1.9, 5, .13), (plaza[0], YV+2.2, plaza[1]))
        for k in range(10): a = k*math.pi/5+.2; objeto('Chorro', chorro(34, 5.6, 1.15, 4, .09), (plaza[0]+math.cos(a)*9.6, YV+.5, plaza[1]+math.sin(a)*9.6))
    if hay('pergola'):
        c = traer('pergola', True)
        for x in (-62, 60):
            for z in (-11.2, 11.2): objeto('Pérgola', c, (plaza[0]+x, YV+.14, z))
    if hay('parada_mza'):
        c = traer('parada_mza', True)
        for z in (-58, 74): objeto('Parada', c, (380.6, YV, z), math.pi/2); objeto('Parada', c, (405.4, YV, z-14), -math.pi/2)
def auto(dir, n, A, usados):
    shutil.copy(dir+'/'+n+'.glb', A+'/Ciudad/'+n+'.glb'); J, _ = leer(dir+'/'+n+'.glb'); m = [q['name'] for q in J['materials']]; usados.update(q for q in m if q != 'auto_pintura'); return {str(k): 'Assets/Materials/%s.nxmat' % q for k, q in enumerate(m)}, m.index('auto_pintura')
