#!/usr/bin/env python3
"""Brings finished materials from another folder into studio/materiales: the three pictures, a small ball for the shelf and the line in materiales.json.   juntar.py <folder with materiales.json and fotos/> <file with ids>"""
import json, os, shutil, sys, cv2, numpy as np
S = sys.argv[1].rstrip('/') + '/'; D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materiales')) + '/'
N = 168; yy, xx = np.mgrid[0:N, 0:N]; u = (xx + .5 - N/2)/(N*.44); v = -(yy + .5 - N/2)/(N*.44); r2 = u*u + v*v; z = np.sqrt(np.clip(1 - r2, 0, 1)); nrm = np.dstack([u, v, z]); al = np.clip((1 - np.sqrt(r2))*N*.44, 0, 1); L = np.array([-.5, .62, .62]); L /= np.linalg.norm(L); H = L + np.array([0, 0, 1]); H /= np.linalg.norm(H)
def ball(c, n, o):
    k, nn, oo = [cv2.resize(i, (512, 512), interpolation=cv2.INTER_AREA)[:, :, ::-1] for i in (c, n, o)]; k = k/255.; nn = nn/127.5 - 1; oo = oo/255.
    a = np.arcsin(np.clip(u/np.sqrt(np.clip(1 - v*v, 1e-4, 1)), -1, 1)); b = np.arcsin(np.clip(v, -1, 1)); px = ((a/np.pi*1.15 + .5)*511).astype(int) % 512; py = ((.5 - b/np.pi*1.15)*511).astype(int) % 512; al2 = k[py, px]**2.2; t = nn[py, px]; q = oo[py, px]
    T = np.dstack([z, 0*z, -u]); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-6; B = np.cross(nrm, T); w = nrm*np.maximum(t[:, :, 2:], .2) + T*t[:, :, :1]*1.3 + B*t[:, :, 1:2]*1.3; w /= np.linalg.norm(w, axis=2, keepdims=True)
    dif = np.clip(w@L, 0, 1); rough = np.clip(q[:, :, 1], .12, 1); met = q[:, :, 2]; sp = np.clip(w@H, 0, 1)**(2/rough**2.4)*(.06/rough**1.8 + .02); f0 = .04*(1 - met)[..., None] + al2*met[..., None]; sky = np.clip(w[:, :, 1]*.6 + .5, 0, 1)[..., None]*np.array([.75, .85, 1.]) + .12
    col = al2*(1 - met[..., None])*(dif*2.1 + .30 + .25*(w[:, :, 1]*.5 + .5))[..., None]*q[:, :, :1] + f0*(sky*1.1 + dif[..., None]*.6) + sp[..., None]*(f0*6 + .12) + ((1 - z)**4)[..., None]*.10*np.array([.7, .85, 1.]); col = np.clip(col, 0, None); col = col/(1 + col*.28); bg = np.array([.133, .145, .178])**2.2
    return ((col*al[..., None] + bg*(1 - al[..., None])).clip(0, 1)**(1/2.2)*255).astype(np.uint8)[:, :, ::-1]
new = {m['id']: m for m in json.load(open(S + 'materiales.json'))['materiales']}; mine = json.load(open(D + 'materiales.json')); have = {m['id'] for m in mine['materiales']}; n = 0
for i in open(sys.argv[2]).read().split():
    if i in have or i not in new: continue
    m = dict(new[i]); src = [S + m[k] for k in ('color', 'normales', 'orm')]; p = [cv2.imread(f) for f in src]
    if any(q is None or q.shape[:2] != (2048, 2048) for q in p): print('not ready:', i); continue
    for f, k in zip(src, ('color', 'normal', 'orm')): shutil.copyfile(f, D + 'fotos/%s_%s.jpg' % (i, k)) if f.endswith('.jpg') else sys.exit('expected jpg: ' + f)
    m.update(color='fotos/%s_color.jpg' % i, normales='fotos/%s_normal.jpg' % i, orm='fotos/%s_orm.jpg' % i, mini='minis/%s.jpg' % i); cv2.imwrite(D + m['mini'], ball(*p), [1, 93]); mine['materiales'].append(m); n += 1
json.dump(mine, open(D + 'materiales.json', 'w'), ensure_ascii=False, indent=1); print(n, 'new,', len(mine['materiales']), 'in all,', sum(os.path.getsize(D + 'fotos/' + f) for f in os.listdir(D + 'fotos'))//10**6, 'MB')
