"""Every picture of the game again at 2048, for the iPhone: drawn twice as fine by the same programs that make the small ones (not enlarged), and packed as ASTC, which Apple's GPUs read as it is (2.5 MB each instead of 21).
python3 royale/tools/pack2k.py [paredes suelos plantas arboles autos carteles gente armas ella | junta name ...]  ->  assets2k/ ; platform: royale/tools/collect.sh with NX_ASTC=1.   Needs astcenc."""
import glob, os, shutil, struct, subprocess, sys, tempfile, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); R = H + '/../..'; O = H + '/../assets2k'; HD = os.environ.get('HD2K', '/tmp/hd2k'); os.makedirs(HD + '/fuente', exist_ok=True); os.makedirs(O + '/textures', exist_ok=True)
GL = {4: 0x93B0, 6: 0x93B4, 8: 0x93B7}
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def astc(px, kind, block=6, effort='-medium'):
    """px: height x width x 3 or 4, u1. kind c colour as seen, n relief, m plain numbers. The KTX file, with its smaller copies worked out in light, not in screen values"""
    h, w = px.shape[:2]; a = px[..., :3].astype('f4') / 255; al = px[..., 3].astype('f4') / 255 if px.shape[2] == 4 else None; v = lin(a) if kind == 'c' else a * 2 - 1 if kind == 'n' else a; L = []; t = tempfile.mkdtemp()
    while True:
        H_, W_ = v.shape[:2]; c = srgb(v) if kind == 'c' else v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4) * .5 + .5 if kind == 'n' else v; q = c if al is None else np.dstack([c, al]); q = (np.clip(q, 0, 1) * 255 + .5).astype('u1'); cv2.imwrite(t + '/a.png', q[..., [2, 1, 0] + [3] * (al is not None)], [16, 1])
        subprocess.run(['astcenc', '-cs' if kind == 'c' else '-cl', t + '/a.png', t + '/a.astc', f'{block}x{block}', effort, '-silent', '-j', '1'], check=True); b = open(t + '/a.astc', 'rb').read()[16:]; assert len(b) == -(-W_ // block) * -(-H_ // block) * 16; L.append(b)
        if max(H_, W_) == 1: break
        k = (max(1, W_ // 2), max(1, H_ // 2)); v = cv2.resize(v.astype('f4'), k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0], 3); al = al if al is None else cv2.resize(al, k, interpolation=cv2.INTER_AREA).reshape(k[1], k[0])
    shutil.rmtree(t); return b'\xabKTX 11\xbb\r\n\x1a\n' + struct.pack('<13I', 0x04030201, 0, 1, 0, GL[block], 0x1908, w, h, 0, 0, 1, len(L), 0) + b''.join(struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4) for b in L)
def run(*a, **e): print('·', *a, flush=True); subprocess.run([sys.executable, *a], check=True, env={**os.environ, 'NX_2K': HD, **e})
def people():
    """their clothes and faces out of the 2048 pictures they were made from"""
    for s in ('/home/claude/gente', R + '/tools/gente'): sys.path.insert(0, s)
    import partes, elenco
    for c in elenco.E:
        if c['id'] in ('mora', 'vera', 'nadia', 'pixel', 'bruno', 'teo', 'don', 'lio'): cv2.imwrite(f"{HD}/fuente/gente_{c['id']}.png", partes.atlas(c, 2))
    run(H + '/gente.py')
def arms():      # baked at 3072 x 1536 already, its colour as light (linear): 4x4, they are always on the screen
    A = np.load(os.environ.get('FORJA', '/tmp/fj') + '/skin.npz')
    for k, s, q in (('c', '', 'c'), ('orm', '_orm', 'm'), ('n', '_n', 'n')): cv2.imwrite(f'{HD}/forja{s}.{q}.png', (np.clip(srgb(A[k].astype('f4')) if q == 'c' else A[k].astype('f4'), 0, 1) * 255 + .5).astype('u1')[..., ::-1])
def her():
    """painted at 2048 (ella.py), modelled in Blender with four times the triangles on the skin (esculpe.py), dressed (ropa.py), with her drawn face (cara.py) and hair (pelo.py), and her pictures kept inside the GLB as ASTC"""
    run(H + '/ella.py', HD + '/ella.glb'); run(H + '/esculpe.py', HD + '/ella.glb', HD + '/cuerpo.glb', '1', '2048'); run(H + '/ropa.py', HD + '/cuerpo.glb', HD + '/vestida.glb', '1', '2048'); run(H + '/cara.py', HD + '/vestida.glb', HD + '/cabeza.glb', '2048'); run(H + '/pelo.py', HD + '/cabeza.glb', HD + '/callejera.glb', '2048'); shutil.copy(HD + '/callejera.glb', O + '/callejera_pc.glb'); glb(HD + '/callejera.glb', O + '/callejera.glb')
def glb(src, dst):
    import io, json; from PIL import Image
    b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; use = {}
    for m in J['materials']:
        p = m.get('pbrMetallicRoughness', {})
        for t, k in ((p.get('baseColorTexture'), 'c'), (p.get('metallicRoughnessTexture'), 'm'), (m.get('normalTexture'), 'n')):
            if t: use[J['textures'][t['index']]['source']] = k
    V = [B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in J['bufferViews']]
    def one(i): im = J['images'][i]; k = use.get(i, 'c'); a = np.asarray(Image.open(io.BytesIO(V[im['bufferView']]))); q = 4 if k == 'n' or a.shape[2] == 4 or any(w in im['name'] for w in ('cabeza', 'ojos', 'vestido_base', 'pelo_base')) else 6; V[im['bufferView']] = astc(a, k, q); im['mimeType'] = 'image/ktx'; print(f"{im['name']:24s} {a.shape[1]} x {a.shape[0]}  {len(V[im['bufferView']]) / 1048576:.1f} MB", flush=True)
    with ThreadPoolExecutor(2) as p: list(p.map(one, range(len(J['images']))))
    out = bytearray()
    for v, d in zip(J['bufferViews'], V): out.extend(b'\0' * (-len(out) % 4)); v.update(byteOffset=len(out), byteLength=len(d)); out.extend(d)
    out.extend(b'\0' * (-len(out) % 4)); J['buffers'] = [dict(byteLength=len(out))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(dst, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out); print(dst, os.path.getsize(dst) // 1024, 'KB')
STEP = dict(telas=lambda: run(H + '/assets.py', 'telas', 'isla'), arboles=lambda: run(H + '/arte/arboles.py'), paredes=lambda: run(H + '/arte/paredes.py'), suelos=lambda: run(H + '/arte/suelos.py'), plantas=lambda: run(H + '/arte/plantas.py'), autos=lambda: run(H + '/arte/autos.py'), carteles=lambda: run(H + '/arte/carteles.py'), gente=people, armas=arms, ella=her)
def join(names):
    def one(f):
        n, kind = os.path.basename(f)[:-4].rsplit('.', 1)
        if names and n not in names: return
        b = astc(cv2.cvtColor(q, cv2.COLOR_BGRA2RGBA) if (q := cv2.imread(f, -1)).ndim == 3 and q.shape[2] == 4 else q[..., ::-1], kind, 4 if n.startswith('forja') else 6); open(f'{O}/textures/{n}.ktx', 'wb').write(b); print(f'{n:18s} {q.shape[1]} x {q.shape[0]}  {len(b) / 1048576:.1f} MB', flush=True)
    with ThreadPoolExecutor(2) as p: list(p.map(one, sorted(glob.glob(HD + '/*.png'))))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['junta']: join(a[1:])
    else: [f() for n, f in STEP.items() if not a or n in a]; a or join([])
