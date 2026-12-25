"""gente.bin + a picture per person -> the assets of the game"""
from elenco import *; import anim,bpy,struct,sys,os
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
def reduce(m,target):
    bpy.ops.wm.read_factory_settings(use_empty=True); k=np.round(m.p*30000).astype(np.int64); _,f,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); t=inv[m.t]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t=t[ok]; src=m.t[ok]
    me=bpy.data.meshes.new('m'); me.from_pydata(m.p[f].tolist(),[],t.tolist()); u=me.uv_layers.new(name='UVMap'); 
    if len(me.polygons)!=len(t): raise SystemExit('faces lost')
    u.data.foreach_set('uv',m.uv[src.ravel()].ravel()); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
    for j,n in enumerate(J):
        g=o.vertex_groups.new(name=n); w=m.W[f][:,j]
        for i in np.flatnonzero(w>.004): g.add([int(i)],float(w[i]),'REPLACE')
    fg=o.vertex_groups.new(name='cuida'); y=m.p[f][:,1]; z=m.p[f][:,2]; keep=np.clip(sm(1.46,1.50,y)*sm(1.67,1.64,y)*sm(.0,.05,z),0,1)
    for i in np.flatnonzero(keep>.01): fg.add([int(i)],float(keep[i]),'REPLACE')
    if target<len(t) and target<9000: o.modifiers.new("d","DECIMATE").ratio=target/len(t)
    elif target<len(t):
        d=o.modifiers.new('d','DECIMATE'); d.ratio=target/len(t); d.vertex_group='cuida'; d.invert_vertex_group=True; d.vertex_group_factor=.75; d.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); q.shade_smooth(); q.calc_loop_triangles(); co=np.array([v.co for v in q.vertices]); W=np.zeros((len(co),len(J)))
    for v in q.vertices:
        for g in v.groups:
            if g.group<len(J): W[v.index,g.group]=g.weight
    L=np.array([x.loops for x in q.loop_triangles]).ravel(); vi=np.array([l.vertex_index for l in q.loops])[L]; uv=np.array([d.uv for d in q.uv_layers[0].data])[L]; nr=np.array([v.normal for v in q.vertices])
    key=np.concatenate([vi[:,None],np.round(uv*4096).astype(int)],1); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); return M(co[vi[i]],nr[vi[i]],uv[i],W[vi[i]],inv.reshape(-1,3))
def volumen(h,n,vox=.014):
    """hair for the distance: the locks melted into one closed volume"""
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('m'); me.from_pydata(h.p.tolist(),[],h.t.tolist()); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
    a=o.modifiers.new('s','SOLIDIFY'); a.thickness=.016; a.offset=-.6; r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; q=o.modifiers.new('k','SMOOTH'); q.factor=.5; q.iterations=2
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); nf=sum(len(p.vertices)-2 for p in e.to_mesh().polygons); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,n/nf); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); q.shade_smooth(); q.calc_loop_triangles(); p=np.array([v.co for v in q.vertices]); nr=np.array([v.normal for v in q.vertices]); t=np.array([x.vertices for x in q.loop_triangles])
    inner=((p-[0,1.605,-.005])*nr).sum(1)<-.035; f=t[~inner[t].all(1)]; T=cKDTree(h.p); _,i=T.query(p); W=h.W[i]; a=np.arctan2(p[:,0],-p[:,2]); y=p[:,1]; uv=np.stack([.06+.22*np.abs(a)/np.pi*2,.06+.88*np.clip((y.max()-y)/max(.12,y.max()-y.min()),0,1)],1); return to(M(p,nr,uv,W,f),'pelo').keep(np.ones(len(f),bool))
def pack(m):
    o=np.argsort(-m.W,axis=1)[:,:4]; w=np.take_along_axis(m.W,o,1); w=w/np.maximum(w.sum(1,keepdims=True),1e-9); w8=np.round(w*255).astype(int); w8[:,0]+=255-w8.sum(1)
    # vertex order for the cache: as first used
    f=m.t.ravel(); _,first=np.unique(f,return_index=True); order=f[np.sort(first)]; new=np.zeros(len(m.p),int); new[order]=np.arange(len(order)); t=new[m.t]; assert len(order)<65536
    a=np.zeros(len(order),np.dtype([('p','<f4',3),('n','<f4',3),('u','<f4',2),('j','u1',4),('w','u1',4)])); a['p']=m.p[order]; a['n']=m.n[order]; a['u']=m.uv[order]; a['j']=o[order]; a['w']=w8[order]; return struct.pack('<II',len(order),t.size)+a.tobytes()+t.astype('<u2').tobytes()
def objeto(P,clip,s='Right'):                     # something held: modelled where the hand is in that clip, then taken back to the rest shape
    G=[c for c in anim.CLIPS if c[0]==clip][0][1](0.); A=np.linalg.inv((G[s+'Hand']@anim.IB[s+'Hand'])); H=(G[s+'Hand']@anim.IB[s+'Hand'])[:3,:3]@anim.HB[s]; m=P(G[s+'Hand'][:3,3],H); m.p=m.p@A[:3,:3].T+A[:3,3]; m.n=m.n@A[:3,:3].T; return rig(m,s+'Hand')
def paraguas(v):
    def f(h,H):
        g=h+H[:,0]*.075+H[:,2]*.022; top_=np.array([.0,1.99,.03]); d=top_-g; d/=np.linalg.norm(d); L=np.linalg.norm(top_-g); u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u); w=np.cross(d,u); a=np.linspace(0,2*np.pi,25); u0=v/4; R=[]
        for k,(r,y) in enumerate(((.001,.0),(.16,-.018),(.31,-.065),(.44,-.140),(.52,-.215))): s=1-.045*(k/4)**2*(np.cos(a*4)**2<.5); R.append(top_+d*(y+.018*(k/4)**2*np.cos(a*8))[:,None]+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w)*(r*s)[:,None])
        R=np.array(R); g1=grid(R,np.stack(np.meshgrid(np.linspace(u0+.01,u0+.24,25),np.linspace(.02,.5,5)),-1)); g1=g1 if (g1.n@d).mean()>0 else grid(R,g1.uv,flip=True); b=np.linspace(0,2*np.pi,7); S=np.array([g+d*t+(np.cos(b)[:,None]*u+np.sin(b)[:,None]*w)*r for t,r in ((-.13,.011),(.02,.011),(.021,.0045),(L+.05,.0045))]); g2=grid(S,np.stack(np.meshgrid(np.linspace(.02,.2,7),[.80,.86,.92,.98]),-1)); 
        if (g2.n*(g2.p-g-np.outer((g2.p-g)@d,d))).sum()<0: g2=grid(S,g2.uv,flip=True)
        return join([g1,g2])
    return f
def telefono(h,H):
    c=h+H[:,0]*.105+H[:,2]*.022; x,y,z=H[:,1]*.037,H[:,0]*.076,H[:,2]*.0045; f=lambda s,uv:M(np.array([c+s[0]*x+s[1]*y+s[2]*z for s in uv[0]]),np.zeros((4,3)),np.array(uv[1],float),np.zeros((4,len(J))),np.array([[0,1,2],[0,2,3]])); L=[]; sg=np.sign(np.cross(x,y)@z)
    for q,uv in (([(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(.55,.98),(.75,.98),(.75,.62),(.55,.62)]),([(-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1)],[(.82,.70)]*4),([(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(.82,.70)]*4),([(-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)],[(.82,.70)]*4),([(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)],[(.82,.70)]*4),([(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)],[(.82,.70)]*4)): L.append(f(None,(q,uv)))
    m=join(L); m.t=m.t if sg>0 else m.t[:,::-1]; f=np.cross(m.p[m.t[:,1]]-m.p[m.t[:,0]],m.p[m.t[:,2]]-m.p[m.t[:,0]]); 
    for t,q in zip(m.t,f): m.n[t]=q/np.linalg.norm(q)
    return m
B=[]; info=[]
for c in E:
    Q=armar(c); u=[(q.uv.mean(0)*1024) for q in Q]; hair=[k for k,z in enumerate(u) if 512<=z[0]<768 and z[1]>512]; faces=[k for k,z in enumerate(u) if z[0]<512 and z[1]<512]; H=tri_ok(join([Q[k] for k in hair])); F=tri_ok(join([Q[k] for k in faces])); rest=tri_ok(join([q for k,q in enumerate(Q) if k not in hair+faces])); full=tri_ok(join(Q)); vx=.020 if c['id'] in ('nadia','lio') else .013
    for lv,n in enumerate((13500,6000,1500)):
        m=reduce(full,n) if lv==0 else join([reduce(F,(0,2300,420)[lv]),reduce(rest,(0,3200,800)[lv]),volumen(H,(0,1000,320)[lv],vx)]); B.append(struct.pack('<16sII',c['id'].encode(),0,lv)+pack(m)); info.append((c['id'],lv,len(m.p),len(m.t)))
    cv2.imwrite(f"{OUT}/gente_{c['id']}.jpg",atlas(c),[1,88]); print(info[-3:],flush=True)
for v in range(4): m=objeto(paraguas(v),'quieto_par'); B.append(struct.pack('<16sII',f'paraguas{v}'.encode(),1,0)+pack(m))
B.append(struct.pack('<16sII',b'telefono',1,0)+pack(objeto(telefono,'celular')))
o=np.zeros((128,256,3),np.float32); 
for v,(a_,b_) in enumerate((('#15181f','#2fe3ff'),('#e8e4da','#c8504a'),('#7a1f3d','#ff7fa8'),('#1d3a34','#7dffc0'))): o[:64,v*64:v*64+64]=hexc(a_); o[52:60,v*64:v*64+64]=hexc(b_)
o[96:,:64]=hexc('#8b9096'); o[78:127,138:194]=hexc('#0d2c44'); o[82:90,144:176]=hexc('#7fe6ff'); 
for k in range(4): o[94+k*7:97+k*7,144:184-6*(k%2)]=hexc(('#e9f6ff','#ff8ab8')[k%2]); 
o[80:100,200:224]=hexc('#16181c'); cv2.imwrite(f'{OUT}/gente_objetos.png',np.clip(o*255,0,255).astype(np.uint8))
C=[]
for n,f,T,v in anim.CLIPS:
    P=anim.bake(f,T); v=3.2 if v<0 else v; C.append(struct.pack('<16sIff',n.encode(),len(P),T,v)+P[:,:,:3,:].astype('<f4').tobytes()); print(n,len(P))
pv=np.array([anim.REST[n][:3,3] for n in J],'<f4'); ax=np.array([anim.REST[n][:3,0]/np.linalg.norm(anim.REST[n][:3,0]) for n in J],'<f4')
open(f'{OUT}/gente.bin','wb').write(b'GEN2'+struct.pack('<III',len(J),len(C),len(B))+pv.tobytes()+ax.tobytes()+b''.join(C)+b''.join(B)); print(os.path.getsize(f'{OUT}/gente.bin')/1e6,'MB')
