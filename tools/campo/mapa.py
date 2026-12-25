import numpy as np,cv2,cairocffi as cairo,json,math
W,H,S=1601,1301,5.; X0,Y0=1000.,-3500.; h=np.fromfile('alt2.bin','f4').reshape(H,W); V=dict(np.load('vias.npz'))
k=1.25; L=700; IW,IH=int(L/ (2000/1601)*0)+2300,1700   # picture: x from -1000 (first city) to 9000
x0,x1=-900.,9000.; IW=2000; sc=IW/(x1-x0); y0,y1=-3400.,3000.; IH=int((y1-y0)*sc)
P=lambda x,y:((x-x0)*sc,(y1-y)*sc)
g=np.gradient(h,5.); n=np.dstack([-g[1],-g[0],np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); s=.35+.8*(n@np.array([-.55,.5,.67])).clip(0,1); sl=np.hypot(*g)
rk=np.clip((sl-.35)/.4,0,1)[...,None]; c=np.array([74,104,124.])[::1]*(1-rk)+np.array([92,112,140.])*rk; c=c*s[...,None]; c=np.where((h<.5)[...,None],np.array([58,34,14.]),c).clip(0,255).astype('u1')
u=np.float32([[sc*S,0,(X0-x0)*sc],[0,-sc*S,(y1-Y0)*sc]]); im=cv2.warpAffine(c,u,(IW,IH),flags=cv2.INTER_AREA if 0 else 1,borderValue=(58,34,14))
a=np.dstack([im,np.full(im.shape[:2],255,'u1')]).copy(); sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,IW,IH,a,IW*4) if False else cairo.ImageSurface.create_for_data(bytearray(a.tobytes()),cairo.FORMAT_ARGB32,IW,IH); q=cairo.Context(sf); q.set_line_join(1); q.set_line_cap(1)
def line(v,w,col,dash=None): q.set_source_rgba(*col); q.set_line_width(w); q.set_dash(dash or []); [q.line_to(*P(*p)) for p in v]; q.stroke(); q.set_dash([])
for kk,v in V.items():
    if kk[0]=='F': line(v,5,(.10,.08,.07,.8)); line(v,2.6,(.86,.78,.62,1))
for kk,v in V.items():
    if kk[0]=='R': line(v,8,(.12,.05,.03,.85)); line(v,4.4,(1,.55,.16,1))
for kk,v in V.items():
    if kk[0]=='A': line(v,17,(.02,.05,.09,.9)); line(v,10,(.08,.85,1,1)); line(v,2,(.02,.12,.2,1))
br=[(450,-1*-50*0-0),(1250,0)]; line([(430,0),(1200,0)],15,(.02,.05,.09,.9)); line([(430,0),(1200,0)],9,(.92,.95,1,1)); line([(2100,-250),(3150,-250)],10,(.08,.85,1,1)); line([(2100,250),(3150,250)],10,(.08,.85,1,1))
# cities
q.set_source_rgba(.36,.45,.36,1); q.arc(*P(20,0),410*sc,0,7); q.fill()
def blocks(xa,xb,ya,yb,st,col,seed):
    r=np.random.default_rng(seed)
    for x in np.arange(xa,xb,st):
        for y in np.arange(ya,yb,st): t=r.uniform(.55,1.15); q.set_source_rgba(*[min(1,e*t) for e in col],1); X,Y=P(x+st*.14,y+st*.86); q.rectangle(X,Y,st*.72*sc,st*.72*sc); q.fill()
q.set_source_rgba(.07,.06,.13,.95); X,Y=P(1200,550); q.rectangle(X,Y,2000*sc,1500*sc); q.fill(); blocks(1200,3200,-950,550,100,(.52,.36,.86),2); blocks(-230,270,-250,250,83,(.80,.80,.76),3)
def zone(x,y,w,hh,col):                       # a solar field
    X,Y=P(x-w/2,y+hh/2); q.set_source_rgba(*col); q.rectangle(X,Y,w*sc,hh*sc); q.fill(); q.set_source_rgba(.6,.75,1,.6); q.set_line_width(1.2); [ (q.move_to(X,Y+i*7),q.line_to(X+w*sc,Y+i*7),q.stroke()) for i in range(1,int(hh*sc/7))]
for z in((4750,-650,420,340),(4210,445,420,390),(5410,-790,420,340),(4815,510,330,260)): zone(*z,(.05,.12,.36,1))
def dot(x,y,t,XY=None):
    X,Y=XY or P(x,y); q.new_path(); q.set_source_rgba(.05,.04,.04,.95); q.arc(X,Y,17,0,7); q.fill(); q.set_source_rgba(1,.93,.8,1); q.set_line_width(3); q.arc(X,Y,16,0,7); q.stroke(); q.select_font_face('DejaVu Sans',0,1); q.set_font_size(19); e=q.text_extents(t); q.move_to(X-e[2]/2-e[0],Y+7); q.show_text(t)
def lab(x,y,t,sz=34,col=(1,1,1)):
    q.select_font_face('DejaVu Sans',0,1); q.set_font_size(sz)
    for i,w in enumerate(t.split('\n')): e=q.text_extents(w); X,Y=P(x,y); X-=e[2]/2; Y+=i*sz*1.2; q.move_to(X,Y); q.text_path(w); q.set_source_rgba(.03,.02,.02,.9); q.set_line_width(sz*.28); q.stroke_preserve(); q.set_source_rgb(*col); q.fill()
for x,y,t in((4330,-110,'1'),(5650,-1390,'2'),(3445,-85,'3'),(2290,1060,'4'),(5300,-3050,'5'),(7665,1295,'5'),(4700,1330,'6'),(6480,250,'7'),(6150,-520,'8'),(4760,-1160,'9'),(5000,1010,'10'),(5480,-560,'11'),(6250,-1230,'12')): dot(x,y,t)
lab(20,560,'Primera ciudad',30); lab(2200,-150,'CIUDAD\nFUTURISTA',50); lab(5560,-560-650,'',1); lab(5820,870,'CAMPO',66); lab(2600,2250,'MONTAÑAS',58); lab(7700,-2300,'MONTAÑAS',58); lab(650,-700,'Mar',50,(.55,.75,.95))
q.set_source_rgb(1,1,1); q.set_line_width(5); X,Y=P(-650,-3200); q.move_to(X,Y); q.line_to(X+1000*sc,Y); q.stroke(); lab(-150,-3120,'1 km',28)
q.select_font_face('DejaVu Sans',0,0)
for i,(t,w) in enumerate((('1','Estación abandonada'),('2','Casa abandonada'),('3','Cruce de autopistas'),('4','Subida con curvas'),('5','Miradores'),('6','Molinos de viento'),('7','Planta nuclear'),('8','Gasolinería abierta'),('9','Baldío de vándalos'),('10','Refugio de los buenos'),('11','Zona de energía'),('12','Basurero y reciclaje'))): dot(0,0,t,(545+(i%2)*0-480,830+i*32)); q.select_font_face('DejaVu Sans',0,0); q.set_font_size(24); q.set_source_rgb(.93,.95,1); q.move_to(95,838+i*32); q.show_text(w)
for i,(co,w) in enumerate((((.08,.85,1),'Autopistas'),((1,.55,.16),'Calles de montaña'),((.86,.78,.62),'Rutas del campo'),((.16,.30,.85),'Paneles solares'))): q.set_source_rgb(*co); q.set_line_width(9); q.move_to(480,1012+i*52); q.line_to(530,1012+i*52); q.stroke(); q.set_source_rgb(.93,.95,1); q.move_to(545,1021+i*52); q.show_text(w)
a=np.frombuffer(sf.get_data(),'u1').reshape(IH,IW,4)[...,:3]; cv2.imwrite('mapa.png',a)
