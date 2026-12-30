"""Places the landmark buildings (made apart in Blender) in the ground that ciudad.py keeps for them, and brings the parked cars."""
import json, os, shutil, struct
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); OTRO = {'ventana': 'cristal', 'ventana_luz': 'cristal_luz', 'vidriera': 'cristal_tienda'}
def leer(r): b = open(r, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+n]), b[20+n:]
def caja(r):
    j, _ = leer(r); q = [j['accessors'][p['attributes']['POSITION']] for m in j['meshes'] for p in m['primitives']]; return np.min([a['min'] for a in q], 0), np.max([a['max'] for a in q], 0)
def poner(dir, hitos, A, objeto, usados, tapas, YV, plaza, hay):
    def traer(n, choca):
        r = dir+'/'+n+'.glb'; shutil.copy(r, A+'/Ciudad/'+n+'.glb'); J, _ = leer(r); m = [OTRO.get(q['name'], q['name']) for q in J['materials']]; usados.update(m); c = dict(Model=dict(path='Assets/Ciudad/%s.glb' % n, materialOverrides={str(k): 'Assets/Materials/%s.nxmat' % q for k, q in enumerate(m)}))
        if choca: c['Collider'] = dict(shape='mesh', center=[0, 0, 0], rotation=[0, 0, 0], size=[1, 1, 1], radius=.5, height=2, mesh='', isTrigger=False, layer=0, friction=.6, bounce=0)
        return c
    for i, j, s, a, b, n, (x, z) in hitos:
        objeto(n.replace('_', ' ').title(), traer(n, True), (x, YV, z)); lo, hi = caja(dir+'/'+n+'.glb')
        if n == 'pasaje_san_martin': tapas.append((x-52, x-3, z-39, z-3, 19, 9.6))
        elif n == 'edificio_gomez': tapas.append((x+3, x+13, z+3, z+13, 40))
        elif n == 'legislatura' or n == 'iglesia_san_nicolas': tapas.append((x+lo[0]*.7, x+hi[0]*.7, *sorted((z+(4 if s == 'N' else -4), z+(14 if s == 'N' else -14))), hi[1]*.35))
    if hay('fuente_plaza'): objeto('Fuente', traer('fuente_plaza', False), (plaza[0], YV, plaza[1]))
def auto(dir, n, A, usados):
    shutil.copy(dir+'/'+n+'.glb', A+'/Ciudad/'+n+'.glb'); J, _ = leer(dir+'/'+n+'.glb'); m = [q['name'] for q in J['materials']]; usados.update(q for q in m if q != 'auto_pintura'); return {str(k): 'Assets/Materials/%s.nxmat' % q for k, q in enumerate(m)}, m.index('auto_pintura')
