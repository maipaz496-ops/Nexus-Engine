"""Materials of the Mendoza example: each one is a material of RAGON's library with a tint, or a plain one. Also paints the few pictures of its own
(invented shop signs, street names, windows, shop interiors, mountains)."""
import json, math, os, shutil, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import malla
AQUI = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(AQUI, '../../materiales')
L = {m['id']: m for m in json.load(open(LIB+'/materiales.json'))['materiales']}
W = (1, 1, 1)
# name: (library id, tint, metres of a tile or 0 = the library's, extra)
D = {
 'asfalto': ('asfalto', (1.05, 1.04, 1.04), 3., {}), 'vereda': ('vereda', (.8, .79, .78), 0, {}), 'vereda_gris': ('vereda', (.66, .67, .7), 0, {}), 'peatonal': ('porcelanato', (.86, .8, .72), 0, {}), 'peatonal_banda': ('granito', (.7, .5, .44), 0, {}),
 'cordon': ('granito', (.82, .83, .85), 0, {}), 'acequia': ('canto_rodado', (.95, .95, .95), 0, {}), 'puentecito': ('hormigon', W, 0, {}), 'sendero': ('terrazo', (.82, .76, .68), 0, {}), 'cantero': ('barro', W, 0, {}), 'pasto': ('pasto', (.8, .78, .72), 0, {}),
 'rev_crema': ('revoque', (.86, .82, .74), 0, {}), 'rev_blanco': ('revoque', (.92, .93, .95), 0, {}), 'rev_ocre': ('revoque', (.86, .68, .42), 0, {}), 'rev_rosa': ('revoque', (.84, .6, .52), 0, {}), 'rev_gris': ('revoque', (.6, .62, .65), 0, {}), 'rev_verde': ('revoque', (.6, .7, .58), 0, {}), 'rev_celeste': ('revoque', (.58, .69, .8), 0, {}), 'rev_viejo': ('humedad', (1., .97, .92), 0, {}),
 'estuco': ('estuco', W, 0, {}), 'ladrillo': ('ladrillo', W, 0, {}), 'ladrillo_blanco': ('ladrillo_blanco', W, 0, {}), 'ladrillo_gris': ('ladrillo_gris', W, 0, {}), 'hormigon': ('hormigon', (.92, .92, .9), 0, {}), 'piedra': ('piedra_caliza', (.9, .88, .86), 0, {}), 'sillares': ('sillares', (1.1, 1.06, .98), 0, {}), 'travertino': ('travertino', W, 0, {}),
 'granito': ('granito', (.62, .6, .6), 0, {}), 'marmol_negro': ('marmol_negro', W, 0, {}), 'marmol_verde': ('marmol_verde', W, 0, {}), 'revest': ('ceramica_espiga', W, 0, {}), 'subte': ('subte_blanca', W, 0, {}), 'mosaico': ('hidraulica', W, 0, {}),
 'madera': ('nogal', W, 0, {}), 'roble': ('roble', W, 0, {}), 'hierro': ('hierro_forjado', W, 0, {}), 'chapa': ('chapa_ondulada', (.95, .95, .97), .36, {}), 'teja': ('teja_colonial', W, 0, {}), 'membrana': ('hormigon', (.85, .85, .87), 0, {}),
 'corteza': ('corteza', (1.1, 1.08, 1.), 0, {}),
 'metal_negro': (None, (.07, .07, .08), 1, dict(roughness=.42, metallic=.6)), 'metal_blanco': (None, (.82, .83, .84), 1, dict(roughness=.5)), 'aluminio': (None, (.66, .68, .7), 1, dict(roughness=.35, metallic=.9)), 'pintura': (None, (.86, .86, .83), 1, dict(roughness=.7)), 'pintura_amarilla': (None, (.9, .68, .12), 1, dict(roughness=.7)),
 'vidrio': (None, (.55, .68, .72), 1, dict(roughness=.06, opacity=.16, blend='translucent')), 'torre_vidrio': (None, (.16, .25, .3), 1, dict(roughness=.07, metallic=.75)), 'agua': (None, (.2, .22, .18), 1, dict(roughness=.06, specular=.4)),
 'toldo_rojo': ('lino', (.75, .12, .1), .3, dict(dos=1)), 'toldo_verde': ('lino', (.12, .42, .22), .3, dict(dos=1)), 'toldo_azul': ('lino', (.12, .24, .5), .3, dict(dos=1)), 'toldo_crema': ('lino', (1.1, 1.02, .85), .3, dict(dos=1)),
 'ventana': ('@ventana', W, 1, dict(roughness=.09)), 'cartel': ('@cartel', W, 1, dict(roughness=.35, luz=.18)), 'vidriera': ('@vidriera', W, 1, dict(roughness=.6, luz=.75)), 'nombres': ('@nombres', W, 1, dict(roughness=.45)),
 'hojas': ('@hojas', W, 1, dict(roughness=.62, blend='masked', dos=1)), 'hojas_fresno': ('@hojas_fresno', W, 1, dict(roughness=.62, blend='masked', dos=1)), 'hojas_jaca': ('@hojas_jaca', W, 1, dict(roughness=.7, blend='masked', dos=1)), 'verde': (None, (.07, .3, .16), 1, dict(roughness=.5)), 'rojo': (None, (.6, .08, .07), 1, dict(roughness=.4)), 'globo': (None, (.95, .93, .86), 1, dict(roughness=.35)), 'andes': ('@andes', W, 1, dict(roughness=.95)), 'lejos': ('@lejos', W, 1, dict(roughness=.6)),
}
D.update({'int_pared': (None, (.78, .74, .66), 1, dict(roughness=.8)), 'int_techo': (None, (.9, .9, .88), 1, dict(roughness=.8)), 'int_piso': (None, (.52, .44, .36), 1, dict(roughness=.35)), 'int_mueble': (None, (.42, .28, .17), 1, dict(roughness=.5)), 'metal_marron': (None, (.2, .13, .09), 1, dict(roughness=.4, metallic=.5))})
PALETA = ['metal_negro', 'metal_blanco', 'aluminio', 'rojo', 'verde', 'globo', 'pintura', 'pintura_amarilla', 'int_pared', 'int_techo', 'int_piso', 'int_mueble', 'metal_marron']
for i, k in enumerate(PALETA): malla.LISO[k] = ((i % 4+.5)/4, (i//4+.5)/4)
malla.ALIAS.update(membrana='hormigon', puentecito='cordon')
D['liso'] = ('@liso', W, 1, dict(orm='liso_orm')); D['toldo'] = ('@toldo', W, .5, dict(roughness=.9, dos=1))
for k, v in D.items(): malla.METROS[k] = v[2] or L[v[0]]['metros']
FT = '/usr/share/fonts/truetype/'
def letra(n, px):
    for f in ([FT+x for x in n.split('|')]):
        if os.path.exists(f): return ImageFont.truetype(f, px)
    return ImageFont.truetype(FT+'dejavu/DejaVuSans-Bold.ttf', px)
LETRAS = [f for f in os.popen('fc-list : file').read().replace(':', '').split() if f.endswith(('.ttf', '.otf')) and any(k in f.lower() for k in ('bold', 'black')) and not any(k in f.lower() for k in ('emoji', 'symbol', 'italic', 'oblique', 'math', 'noto', 'cjk', 'mono'))]
CARTELES = ['PANADERIA LA CORDILLERA', 'Café del Zonda', 'LIBRERIA ACEQUIA', 'Óptica Lince', 'CALZADOS HUELLA', 'Helados Nevisca', 'FARMACIA DEL ALAMO', 'Vinoteca El Tonel', 'KIOSCO 25', 'Casa Jarilla', 'RELOJERIA PENDULO', 'Empanadas Doña Elvi', 'JOYERIA CUARZO', 'Modas Retama', 'Juguetería Trompo', 'TELAS URDIMBRE', 'Pizzería El Piamonte', 'FERRETERIA TUERCA', 'Flores Malvón', 'BAR LA ESQUINA', 'Regalos Pañuelo', 'DEPORTES CUMBRE', 'Perfumería Azahar', 'FOTO LUZ', 'Disquería Surco', 'CASA DE CAMBIO SUR', 'Peluquería Tijera', 'PAPELERA CUYUM', 'Sastrería Ojal', 'LA MERCERIA', 'Dulces Membrillo', 'ELECTRO CHISPA', 'Té y Hierbas', 'MUEBLES TABLON', 'Verdulería Huerta', 'CARTERAS BRISA', 'Bazar La Loza', 'ZAPATERIA CORDON', 'Lanas Ovillo', 'PARRILLA QUEBRACHO', 'Turismo Alta Ruta', 'ANTEOJOS NITIDO', 'Colchones Siesta', 'CAMISERIA PUÑO', 'Heladería Copo', 'LIBROS USADOS TINTA', 'Celulares Señal', 'BIJOU LUNA']
def orden(rgb): return tuple(int(max(0, min(1, c))*255) for c in rgb)
def pintar(T):
    r = random.Random(5); os.makedirs(T, exist_ok=True)
    im = Image.new('RGB', (128, 128)); io = Image.new('RGB', (128, 128)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(io)
    for i, k in enumerate(PALETA): b = (i % 4*32, i//4*32, i % 4*32+31, i//4*32+31); d.rectangle(b, fill=orden(D[k][1])); x = D[k][3]; e.rectangle(b, fill=orden((1, x.get('roughness', 1), x.get('metallic', 0))))
    im.save(T+'/liso.png'); io.save(T+'/liso_orm.png'); im = Image.new('RGB', (256, 256)); d = ImageDraw.Draw(im); q = np.random.default_rng(1).normal(0, 5, (256, 256, 1))
    for k, (a, b) in enumerate((((150, 26, 22), (226, 216, 196)), ((28, 92, 52), (222, 218, 200)), ((30, 56, 108), (220, 218, 208)), ((214, 200, 168), (232, 224, 204)))): d.rectangle((0, k*64, 127, k*64+63), fill=a); d.rectangle((128, k*64, 255, k*64+63), fill=b)
    Image.fromarray(np.clip(np.asarray(im)+q, 0, 255).astype(np.uint8)).save(T+'/toldo.png')
    r3 = np.random.default_rng(4); n = 90; P = r3.random((n, 2))*512; Q = np.array([(196, 40, 48), (30, 86, 170), (236, 184, 52), (40, 140, 84), (226, 226, 214), (120, 52, 140), (232, 120, 44)])[r3.integers(0, 7, n)]; yy, xx = np.mgrid[0:512, 0:512]; d2 = np.stack([(np.abs((xx-p[0]+256) % 512-256))**2+(np.abs((yy-p[1]+256) % 512-256))**2 for p in P]); o2 = np.sort(d2, 0); b = (np.sqrt(o2[1])-np.sqrt(o2[0]) < 5)[..., None]; Image.fromarray(np.where(b, 22, Q[d2.argmin(0)]).astype(np.uint8)).save(T+'/vitral.png')
    # --- shop signs: 4 x 12 of 512 x 170
    im = Image.new('RGB', (2048, 2048)); fondos = [('#7a1420', '#f6e7c8'), ('#12352b', '#e9d9a6'), ('#f1ece0', '#24211e'), ('#14233f', '#ffffff'), ('#e8b21c', '#26190a'), ('#ffffff', '#b3151d'), ('#26221f', '#f0a93a'), ('#0f6a74', '#fdf7e6'), ('#d9d2c2', '#5b2b1b'), ('#331c3f', '#f3d7ec'), ('#c8471d', '#fff6e4'), ('#1c1c1e', '#e8e8ea')]
    for i, n in enumerate(CARTELES):
        x, y = i % 4*512, i//4*170; a, b = fondos[(i*5+i//4) % len(fondos)]; c = Image.new('RGB', (1024, 340), a); d = ImageDraw.Draw(c); f = LETRAS[(i*7) % len(LETRAS)] if LETRAS else FT+'dejavu/DejaVuSans-Bold.ttf'; px = 190
        while px > 40:
            q = ImageFont.truetype(f, px); w = d.textlength(n, q)
            if w < 900: break
            px -= 6
        d.text((512, 165), n, b, q, anchor='mm')
        if i % 3 == 0: d.rectangle((16, 16, 1007, 323), outline=b, width=8)
        if i % 3 == 1: d.rectangle((0, 300, 1024, 340), fill=b)
        im.paste(c.resize((512, 170), Image.LANCZOS), (x, y))
    im.save(T+'/cartel.png')
    # --- street names: 2 x 8 of 512 x 128
    im = Image.new('RGB', (1024, 1024), '#12406b'); d = ImageDraw.Draw(im); q = lambda t, m: next(ImageFont.truetype(FT+'dejavu/DejaVuSans-Bold.ttf', p) for p in range(70, 12, -2) if d.textlength(t, ImageFont.truetype(FT+'dejavu/DejaVuSans-Bold.ttf', p)) < m)
    for i, n in enumerate(NOMBRES):
        x, y = i % 2*512, i//2*128; d.rectangle((x+5, y+5, x+506, y+122), outline='white', width=4); d.text((x+256, y+64), n, 'white', q(n, 460), anchor='mm')
    im.save(T+'/nombres.png')
    # --- windows: 8 x 4 of 256 x 512; rows 0-1 plain glass, 2-3 with the frame drawn (far floors)
    im = Image.new('RGB', (2048, 2048)); 
    for i in range(32):
        c = Image.new('RGB', (256, 512)); d = ImageDraw.Draw(c); k = i % 8; R = random.Random(i % 16)
        base = np.linspace(0, 1, 512)[:, None, None]; col = np.array([30, 38, 44])*(1-base)+np.array([52, 60, 64])*base; c = Image.fromarray(np.broadcast_to(col, (512, 256, 3)).astype(np.uint8)); d = ImageDraw.Draw(c)
        if k in (0, 3, 6):                              # curtains
            t = R.choice([(196, 188, 172), (170, 160, 140), (150, 128, 112), (188, 196, 198)]); w = R.choice([128, 90, 60, 128])
            for sx in (0, 1):
                for x in range(w):
                    f = .62+.38*math.sin(x*.42+R.random()*.3)**2; X = x if not sx else 255-x; d.line((X, 0, X, 511), tuple(int(v*f*.8) for v in t))
        elif k in (1, 5):                               # blind, half down
            h = R.randint(180, 480)
            for y in range(0, h, 14): d.rectangle((0, y, 255, y+10), fill=(176, 172, 160)); d.line((0, y+11, 255, y+11), (92, 90, 84), 3)
        elif k == 4:                                    # a lit room
            d.rectangle((0, 0, 255, 511), fill=(128, 98, 58)); d.ellipse((96, 90, 160, 150), fill=(255, 226, 168)); d.rectangle((0, 380, 255, 511), fill=(74, 52, 34)); d.rectangle((20, 250, 90, 400), fill=(92, 62, 40)); c = c.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(c)
        elif k == 7: d.rectangle((40, 330, 210, 511), fill=(44, 40, 36)); d.ellipse((90, 270, 170, 350), fill=(46, 72, 38))
        c = Image.blend(c, Image.new('RGB', c.size, (70, 92, 108)), .16)
        if i >= 16: d = ImageDraw.Draw(c); m = [(224, 222, 214), (62, 50, 42), (150, 153, 156), (40, 42, 44)][i % 4]; d.rectangle((0, 0, 255, 511), outline=m, width=18); d.rectangle((120, 0, 136, 511), fill=m)
        im.paste(c, (i % 8*256, i//8*512))
    im.save(T+'/ventana.png')
    # --- shop interiors: 4 x 2 of 512 x 512
    im = Image.new('RGB', (2048, 1024)); tonos = [((236, 214, 180), (120, 78, 46)), ((226, 230, 232), (150, 156, 160)), ((196, 160, 120), (70, 44, 28)), ((240, 226, 226), (170, 90, 100)), ((214, 226, 212), (70, 96, 72)), ((232, 226, 206), (92, 70, 50)), ((205, 215, 232), (44, 62, 98)), ((244, 236, 220), (188, 150, 96))]
    for i, (a, b) in enumerate(tonos):
        c = Image.new('RGB', (512, 512), a); d = ImageDraw.Draw(c); R = random.Random(40+i)
        for y in (150, 262, 374):
            d.rectangle((20, y, 492, y+12), fill=b); d.rectangle((20, y+12, 492, y+20), fill=tuple(int(v*.55) for v in a)); x = 30
            while x < 470:
                w = R.randint(12, 44); h = R.randint(28, 88); t = tuple(int(v) for v in np.clip(np.array(R.choice([(178, 52, 44), (44, 82, 128), (226, 190, 96), (60, 110, 74), (240, 236, 226), (84, 54, 44), (206, 126, 60), (130, 92, 142)]))*R.uniform(.7, 1.1), 0, 255))
                if R.random() < .82: d.rectangle((x, y-h, min(x+w, 486), y), fill=t); d.rectangle((x, y-h, x+3, y), fill=tuple(int(v*.7) for v in t)); 
                x += w+R.randint(2, 12)
        d.rectangle((0, 420, 512, 512), fill=b); d.rectangle((0, 412, 512, 424), fill=tuple(min(255, int(v*1.4)) for v in b))
        for x in (90, 256, 422): d.ellipse((x-26, 14, x+26, 34), fill=(255, 250, 236))
        n = np.asarray(c.filter(ImageFilter.GaussianBlur(1.1))).astype(float); g = np.clip(1.12-np.linspace(0, .5, 512), 0, 1.2)[:, None, None]; im.paste(Image.fromarray(np.clip(n*g, 0, 255).astype(np.uint8)), (i % 4*512, i//4*512))
    im.save(T+'/vidriera.png')
    # --- far buildings: a tileable wall of windows (8 floors of 3 m, 24 m wide)
    im = Image.new('RGB', (1024, 1024), (196, 186, 170)); d = ImageDraw.Draw(im); R = random.Random(8)
    for f in range(8):
        for k in range(8): d.rectangle((k*128+30, f*128+28, k*128+98, f*128+100), fill=R.choice([(48, 58, 66), (70, 78, 82), (58, 60, 60), (120, 116, 104)]), outline=(150, 142, 130), width=4)
        d.rectangle((0, f*128+118, 1024, f*128+126), fill=(170, 160, 146))
    im.save(T+'/lejos.png')
    b = open(os.path.join(AQUI, '../../../assets/models/park/park_comun.glb'), 'rb').read(); import struct; n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n])      # leaves of our own older map
    for im in j['images']:
        for k, v in (('leaf_platano', 'hojas'), ('leaf_fresno', 'hojas_fresno'), ('leaf_jacaranda', 'hojas_jaca')):
            if im.get('name', '').split('.')[0] == k: w = j['bufferViews'][im['bufferView']]; o = 28+n+w.get('byteOffset', 0); open(T+'/'+v+'.png', 'wb').write(b[o:o+w['byteLength']])
    andes(T)
def relieve(nx, nz):                                     # height of the mountains, 0..1, x to the west (away), z along the range
    r = np.random.default_rng(7); X, Z = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); h = np.zeros_like(X); a = 1.; fz, fx = 7., 1.6; tot = 0
    for o in range(7):
        g = r.random((int(fz)+3, int(fx)+3)); u, v = X*fx, Z*fz; i, k = u.astype(int), v.astype(int); fu, fv = u-i, v-k; fu, fv = fu*fu*(3-2*fu), fv*fv*(3-2*fv)
        q = (g[k, i]*(1-fu)+g[k, i+1]*fu)*(1-fv)+(g[k+1, i]*(1-fu)+g[k+1, i+1]*fu)*fv; h += a*(1-np.abs(2*q-1))**1.5; tot += a; a *= .5; fz *= 2; fx *= 2
    h /= tot; env = np.clip(X*1.9, 0, 1)**1.35; return h*env*(.55+.45*np.clip((X-.3)*2.2, 0, 1))*(.8+.35*np.sin(Z*9+1)**2)
def andes(T):
    h = relieve(512, 2048); gz, gx = np.gradient(h, 1/900, 1/300); n = np.stack([gx, np.ones_like(h)*2.2, -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); luz = np.clip(n@np.array([.35, .75, .55])/1.0, 0, 1)
    roca = np.array([128, 112, 104.])*(.75+.5*h[..., None]); bajo = np.array([118, 112, 88.]); c = bajo*(1-np.clip(h*4, 0, 1))[..., None]+roca*np.clip(h*4, 0, 1)[..., None]; rr = np.random.default_rng(2).random(h.shape)*.05
    nieve = np.clip((h-.42+rr-(1-n[..., 1])*.22)*11, 0, 1)[..., None]; c = c*(1-nieve)+np.array([240, 244, 250.])*nieve; c = c*(.45+.7*luz[..., None]); c = c*.62+np.array([150, 172, 204.])*.38      # air in between
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).transpose(Image.ROTATE_90).save(T+'/andes.png')
NOMBRES = ['AV. SAN MARTÍN', 'PEATONAL SARMIENTO', '9 DE JULIO', 'ESPAÑA', 'PATRICIAS MENDOCINAS', 'ESPEJO', 'RIVADAVIA', 'CHILE', 'GARIBALDI', 'PLAZA INDEPENDENCIA', 'GUTIÉRREZ', 'MONTEVIDEO']
GAN = {}
for _n, (_b, _t, _m, _x) in D.items():
    if _b and _b[0] != '@': GAN[_b] = max(GAN.get(_b, 1), *_t)
def nxmat(n, astc=False):
    b, t, _, x = D[n]; e = '.ktx' if astc else '.jpg'; e2 = '.ktx' if astc else '.png'
    p = dict(baseColor=[round(v/GAN.get(b, 1), 4) for v in t], opacity=x.get('opacity', 1), metallic=x.get('metallic', 0), roughness=x.get('roughness', 1), specular=x.get('specular', .5), emissiveColor=[0, 0, 0], emissiveIntensity=1, normalStrength=1, aoStrength=1, alphaCutoff=.42, uvTiling=[1, 1], uvOffset=[0, 0]); T = {}
    if x.get('brilla'): p['emissiveColor'] = list(x['brilla'])
    if b and b[0] == '@':
        T['baseColor'] = 'Assets/Textures/'+b[1:]+e2
        if x.get('orm'): p['metallic'] = p['roughness'] = 1; [T.update({k: 'Assets/Textures/'+x['orm']+e2}) for k in ('metallic', 'roughness', 'ao')]
        if x.get('luz'): p['emissiveColor'] = [x['luz']]*3; T['emissive'] = T['baseColor']
    elif b: p['metallic'] = p['roughness'] = 1; p['normalStrength'] = L[b]['normal']; T = {k: 'Assets/Textures/%s_%s%s' % (b, s, e) for k, s in (('baseColor', 'color'), ('normal', 'normal'), ('metallic', 'orm'), ('roughness', 'orm'), ('ao', 'orm'))}
    return json.dumps(dict(format='nexus-material', version=1, name=n, parameters=p, textures=T, blend=x.get('blend', 'opaque'), twoSided=bool(x.get('dos'))), indent=1)
D.update({'cristal': (None, (.1, .13, .15), 1, dict(roughness=.07, metallic=.3)), 'cristal_luz': (None, (.95, .78, .5), 1, dict(roughness=.2, brilla=(.8, .58, .3))), 'cristal_tienda': (None, (.13, .19, .22), 1, dict(roughness=.06, metallic=.3)), 'cartel_a': (None, (.5, .1, .13), 1, dict(roughness=.4)), 'cartel_b': (None, (.1, .2, .3), 1, dict(roughness=.4)), 'cartel_c': (None, (.75, .7, .58), 1, dict(roughness=.4)), 'auto_negro': (None, (.03, .03, .035), 1, dict(roughness=.6)), 'auto_vidrio': (None, (.03, .04, .045), 1, dict(roughness=.05, specular=.7)), 'auto_llanta': (None, (.6, .61, .62), 1, dict(roughness=.3, metallic=.9)), 'auto_luz_blanca': (None, (.85, .87, .9), 1, dict(roughness=.15)), 'auto_luz_roja': (None, (.5, .03, .03), 1, dict(roughness=.15)), 'auto_interior': (None, (.1, .1, .11), 1, dict(roughness=.8)), 'trole_pintura': (None, (.86, .84, .76), 1, dict(roughness=.28)), 'trole_franja': (None, (.5, .08, .1), 1, dict(roughness=.28)), 'vitral': ('@vitral', W, 1, dict(roughness=.2, luz=.7))})
def ampliar(ns):                                        # landmark buildings name the materials of the library directly
    for n in ns:
        if n not in D: D[n] = (n, (1, 1, 1), 0, {}); GAN.setdefault(n, 1)
def usadas(ns): return sorted({D[n][0] for n in ns if D[n][0] and D[n][0][0] != '@'})
def fotos(T, usados, lado, astc):
    os.makedirs(T, exist_ok=True); tmp = AQUI+'/fotos'; os.path.exists(tmp+'/andes.png') or pintar(tmp)      # painted once; delete the folder to paint them again
    gan = {}
    for n, (b, t, _, x) in D.items():
        if b and b[0] != '@': gan[b] = max(gan.get(b, 1), *t)
    def salida(im, nombre, normal=False, alfa=False, chico=None):
        l = chico or lado
        if max(im.size) > l: k = l/max(im.size); im = im.resize((max(4, int(im.size[0]*k)), max(4, int(im.size[1]*k))), Image.LANCZOS)
        if astc and os.path.exists(T+'/'+nombre+'.ktx'): return      # already packed: empty the folder to do it again
        if astc: ktx(im, T+'/'+nombre+'.ktx', normal, alfa)
        elif alfa or nombre.count('_') == 0 or nombre.startswith(('hojas', 'liso')): im.save(T+'/'+nombre+'.png')
        else: im.save(T+'/'+nombre+'.jpg', quality=90)
    for b in usadas(usados):
        for s in ('color', 'normal', 'orm'):
            im = Image.open(LIB+'/'+L[b][{'color': 'color', 'normal': 'normales', 'orm': 'orm'}[s]]).convert('RGB')
            if s == 'color' and gan[b] > 1.001: im = Image.fromarray(np.clip(np.asarray(im)*gan[b], 0, 255).astype(np.uint8))
            salida(im, b+'_'+s, s == 'normal', chico=lado//2 if s == 'orm' else None)
    for n in usados:
        b = D[n][0]
        if b and b[0] == '@': im = Image.open(tmp+'/'+b[1:]+'.png'); al = b.startswith('@hojas'); salida(im.convert('RGBA' if al else 'RGB'), b[1:], False, al)
        if D[n][3].get('orm'): salida(Image.open(tmp+'/'+D[n][3]['orm']+'.png').convert('RGB'), D[n][3]['orm'])
def ktx(im, ruta, normal, alfa):                        # ASTC 6x6 (8x8 for roughness) with all its levels
    import struct, tempfile
    bl = '6x6'; q = tempfile.mkdtemp(); niv = []; w, h = im.size; i = 0; cur = im
    while True:
        cur.save(q+'/a.png'); srgb = not (normal or ruta.endswith('_orm.ktx')); r = subprocess.run(['astcenc', '-cs' if srgb else '-cl', q+'/a.png', q+'/a.astc', bl, '-fast', '-silent']+(['-esw', 'rgb1'] if not alfa else [])+['-j', '2'], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stdout+r.stderr)
        niv.append(open(q+'/a.astc', 'rb').read()[16:])
        if max(cur.size) == 1: break
        cur = cur.resize((max(1, cur.size[0]//2), max(1, cur.size[1]//2)), Image.BOX); i += 1
    f = 0x93D4 if srgb else 0x93B4; b = bytes([0xAB, 0x4B, 0x54, 0x58, 0x20, 0x31, 0x31, 0xBB, 0x0D, 0x0A, 0x1A, 0x0A])+struct.pack('<13I', 0x04030201, 0, 1, 0, f, 0x1908, w, h, 0, 0, 1, len(niv), 0)
    for n in niv: b += struct.pack('<I', len(n))+n
    open(ruta, 'wb').write(b); shutil.rmtree(q)
