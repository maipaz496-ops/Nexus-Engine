from pelo import *
def _logo(txt,col):
    def f(z):
        import subprocess
        from PIL import Image,ImageDraw,ImageFont
        i=Image.fromarray((np.clip(z[...,::-1],0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(i); s=60
        import glob; F=[p for p in glob.glob('/usr/share/fonts/**/NotoSansCJK-Bold.ttc',recursive=True)]+glob.glob('/usr/share/fonts/**/InterDisplay-Bold.otf',recursive=True); d.text((128,60),txt,font=ImageFont.truetype(F[0],s),fill=col,anchor='mm'); z[:]=np.asarray(i)[...,::-1]/255.
    return f
HOM=dict(mandibula=.16,menton=.8,ojo_x=.90,ojo_y=.80,nariz_x=.28,nariz_z=.6,nariz_y=.7,ceja=1.,labio_y=.25,boca_x=.10,cuello=.20,ancho=.02)
H=lambda **k:{**HOM,**k}
E=[
 dict(id='mora',cara=dict(ojo_x=.95,ojo_y=.92,nariz_x=.12,mejilla=.02),piel='#c98f68',pelo='#241a18',ojos='#5b3a22',arriba='remera',musculosa='#e9b23c',abajo='13',pantalon='#40557c',zapas='#efece6',cab=lambda:[caida(fondo=lambda c:1.475+.02*c,n=20)]),
 dict(id='vera',cara=dict(ojo_x=.92,ojo_y=.90,mandibula=.05,nariz_z=.3),piel='#f3cdb4',pelo='#a4502c',ojos='#3f7a4a',pecas=1,arriba='campera',campera='#d9d2c3',vivo='#8c5a3a',remera='#2c2f36',abajo='ancho',pantalon='#33363d',zapatillas=1,zapas='#d8d4cc',cab=lambda:[cola(largo=.27)]),
 dict(id='nadia',cara=dict(ojo_x=.96,ojo_y=.94,nariz_x=.34,labio_y=-.22,mejilla=.03),piel='#8f5a40',pelo='#1a1312',ojos='#2f1c12',arriba="musculosa",musculosa='#c94f6d',abajo='ancho',pantalon='#e7e1d6',zapas='#f3f1ee',cab=lambda:[rulos()]),
 dict(id='irina',cara=dict(ojo_x=.93,ojo_y=.88,mandibula=.03,menton=.2),piel='#efc7ab',pelo='#d8b071',ojos='#5a86a8',arriba='campera',campera='#e9eef1',vivo='#46b59b',remera='#3fae97',abajo='13',pantalon='#e4e8ea',zapas='#f0f2f2',abrigo='#e9eef1',extra=lambda L:[coat(L,.58)],delantal='#1c2126',cab=lambda:[cola(rodete=True)]+anteojos()),
 dict(id='pixel',cara=dict(ojo_x=1.02,ojo_y=1.0),piel='#f1c8ae',pelo='#29b7b0',cejas='#1d5b5c',ojos='#7a4fc0',arriba='campera',campera='#35235c',vivo='#ff4fb0',remera='#15151c',abajo='13',pantalon='#22222b',zapas='#ff7ac2',delantal='#ff4fb0',cab=lambda:[caida(seed=7,fondo=lambda c:1.40,n=22,flare=.010)]+auris()),
 dict(id='bruno',hombre=1,cara=H(),piel='#e0ab85',pelo='#3a2618',ojos='#4a3018',barba=.55,arriba='campera',campera='#2f4a3a',vivo='#24382d',remera='#d9d6cf',abajo='13',pantalon='#3b4a63',zapas='#e4e1dc',cab=lambda:[corto()]),
 dict(id='teo',hombre=1,cara=H(mandibula=.12,nariz_x=.50,labio_y=-.15,ojo_y=.84),piel='#7d4f38',pelo='#120d0c',ojos='#23140c',barba=.25,arriba='remera',musculosa='#e8e6e1',abajo='ancho',pantalon='#586349',zapas='#2a2c31',delantal='#d9443c',cab=lambda:[corto(seed=5,largo=.5,alto=.004,lado=0,punta=.0)]+gorra()),
 dict(id='kenji',hombre=1,cara=H(mandibula=.13,ojo_y=.68,ojo_x=.92,nariz_z=.2,ceja=.4),piel='#e8b88f',pelo='#16141a',ojos='#2a1a12',barba=.18,arriba='remera',musculosa='#20222a',abajo='13',pantalon='#23252c',zapas='#3a3c42',delantal='#a8202a',abrigo='#f0ece2',logo=_logo('麺','#fff3e0'),extra=lambda L:apron(L),cab=lambda:[corto(seed=8,largo=1.05,alto=.016,punta=.010,front=61)]+vincha()),
 dict(id='don',hombre=1,cara=H(mandibula=.20,menton=.6,ojo_y=.72,nariz_x=.40,nariz_y=1.2),piel='#dba381',pelo='#b9b6b2',cejas='#8d8a86',ojos='#5a6a72',barba=.60,arriba='campera',campera='#3b3a42',vivo='#33323a',remera='#7c2f35',abajo='13',pantalon='#2c2a2a',zapas='#3a2a22',abrigo='#3b3a42',delantal='#1b1b1e',extra=lambda L:[coat(L,.50)],cab=lambda:[corto(seed=11,largo=.9,alto=.010,lado=.6,punta=.004)]+anteojos()),
 dict(id='lio',hombre=1,cara=H(mandibula=.10,menton=.5,ojo_x=.95,ojo_y=.88),piel='#c78a5f',pelo='#4a2c1a',ojos='#4c5a2a',arriba='buzo',campera='#7f8790',vivo='#7f8790',remera='#6a717a',abajo='ancho',pantalon='#1f2126',zapas='#e8b13a',cab=lambda:[rulos(seed=12,alto=.026,front=70)]),
]
def cuerpo(c):
    L=top(c['arriba'],c)+bottom('ancho' if c['abajo']=='ancho' else '13',c)
    if c.get('hombre'): 
        [male(m,.024) for m in L]
    if c['arriba']!='remera' and c['arriba']!='musculosa' or True: pass
    if 'extra' in c: L+=c['extra'](L)
    return L
def armar(c):
    L=cuerpo(c); h=head(c); X=c['cab'](); 
    if c.get('hombre'): 
        for m in L: s=sm(1.38,1.42,m.p[:,1])*(np.hypot(m.p[:,0],m.p[:,2]+.0)<.075); m.p[:,0]*=1+.20*s; m.p[:,2]*=1+.16*s
    return L+[h]+X
