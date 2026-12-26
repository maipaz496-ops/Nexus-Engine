"""prenda.py model.glb out.glb material [material...] : takes the parts with those materials out of a fitted character and writes them as a garment (same skeleton, only the pictures they use).
material@cu,cv takes only the triangles whose UVs lie in that quarter of a 2x2 atlas (one garment per cell); the pictures are cut to it. material@cu,cv,lo,hi: and only the pieces whose middle is between those heights (m); cu,cv = -1,-1: the whole picture, only the heights count.
With --body the listed materials are left OUT: what remains is the body to put garments on."""
import sys,json,struct
def load(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[28+n:]
def split(src,out,mats,body=False):
    import numpy as np
    import copy
    j,b=load(src);cell={};out_=[]
    for n_,m in enumerate(mats):          # every material@... becomes a part of its own, with its own pictures
        if '@' not in m:out_.append(m);continue
        o,q=m.split('@');i=[x['name'] for x in j['materials']].index(o);c=copy.deepcopy(j['materials'][i]);c['name']=o+'_%d'%n_;j['materials'].append(c);cell[c['name']]=[float(x) for x in q.split(',')];out_.append(c['name'])
        def ts(x):
            if isinstance(x,dict):
                for a_,v in x.items():
                    if a_.endswith('Texture') and isinstance(v,dict):yield v
                    else:yield from ts(v)
        for r in ts(c):t=dict(j['textures'][r['index']]);j['images'].append(dict(j['images'][t['source']]));t['source']=len(j['images'])-1;j['textures'].append(t);r['index']=len(j['textures'])-1
        for me in j['meshes']:me['primitives']+=[dict(copy.deepcopy(p),material=len(j['materials'])-1) for p in me['primitives'] if p.get('material')==i]
    mats=out_;names=[m['name'] for m in j['materials']];miss=[m for m in mats if m not in names]
    if miss:raise SystemExit('no material '+', '.join(miss)+'; there are: '+', '.join(names))
    for m in j['meshes']:m['primitives']=[p for p in m['primitives'] if (names[p.get('material',0)] in mats)!=body]
    gone=[i for i,m in enumerate(j['meshes']) if not m['primitives']]
    for n in j['nodes']:
        if n.get('mesh') in gone:n.pop('mesh');n.pop('skin',None)
    nm={};k=[i for i in range(len(j['meshes'])) if i not in gone]
    for n in j['nodes']:
        if 'mesh' in n:n['mesh']=k.index(n['mesh'])
    j['meshes']=[j['meshes'][i] for i in k];j.pop('animations',None)
    def used(objs,key):return sorted({o[key] for o in objs if key in o})
    P=[p for m in j['meshes'] for p in m['primitives']];mu=used(P,'material')
    for p in P:p['material']=mu.index(p['material'])
    j['materials']=[j['materials'][i] for i in mu]
    def refs(x):
        if isinstance(x,dict):
            for a,v in x.items():
                if a.endswith('Texture') and isinstance(v,dict):yield v
                else:yield from refs(v)
        elif isinstance(x,list):
            for v in x:yield from refs(v)
    R=list(refs(j['materials']));tu=used(R,'index')
    for r in R:r['index']=tu.index(r['index'])
    j['textures']=[j['textures'][i] for i in tu];iu=used(j['textures'],'source')
    for t in j['textures']:t['source']=iu.index(t['source'])
    j['images']=[j['images'][i] for i in iu]
    acc=[];blob=bytearray();views=[]
    def view(i):
        v=dict(j['bufferViews'][i]);o=v.get('byteOffset',0)
        while len(blob)%4:blob.append(0)
        v['byteOffset']=len(blob);blob.extend(b[o:o+v['byteLength']]);views.append(v);return len(views)-1
    vm={};am={}
    def raw(i,t,c):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];st=v.get('byteStride') or 0;w=np.dtype(t).itemsize*c;o=v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.stack([np.frombuffer(b,t,c,o+k*st) for k in range(a['count'])]) if st and st!=w else np.frombuffer(b,t,a['count']*c,o).reshape(-1,c)
    C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4};CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
    def put(x,like,mm=False):
        while len(blob)%4:blob.append(0)
        views.append({'buffer':0,'byteOffset':len(blob),'byteLength':x.nbytes});blob.extend(x.tobytes());a={k:v for k,v in like.items() if k in('componentType','type','normalized')};a.update(bufferView=len(views)-1,count=x.size//C[a['type']])
        if mm:a['min'],a['max']=x.min(0).tolist(),x.max(0).tolist()
        acc.append(a);return len(acc)-1
    def V(i):
        if i not in vm:vm[i]=view(i)
        return vm[i]
    def A(i):
        if i not in am:a=dict(j['accessors'][i]);a['bufferView']=V(a['bufferView']);acc.append(a);am[i]=len(acc)-1
        return am[i]
    cut={}
    for p in P:
        q=cell.get(j['materials'][p['material']]['name'])
        if q:          # part of an atlas: only those triangles and their vertices
            at=p['attributes'];U=raw(at['TEXCOORD_0'],'<f4',2);ia=j['accessors'][p['indices']];F=raw(p['indices'],CT[ia['componentType']],1).reshape(-1,3).astype(int);c=np.clip((U[F].mean(1)*2).astype(int),0,1);F=F if q[0]<0 else F[(c[:,0]==q[0])&(c[:,1]==q[1])]
            if len(q)>2:      # whole pieces, by the height of their middle
                Y=raw(at['POSITION'],'<f4',3);w={};par=list(range(len(Y)));ky=[w.setdefault(tuple(np.round(y,4)),i) for i,y in enumerate(Y)]
                def f(x):
                    while par[x]!=x:par[x]=par[par[x]];x=par[x]
                    return x
                for t in F:
                    a_,b_,c_=(f(ky[k]) for k in t);par[b_]=a_;par[f(c_)]=f(a_)
                g=np.array([f(ky[t[0]]) for t in F]);mid={r:(Y[np.unique(F[g==r]),1].min()+Y[np.unique(F[g==r]),1].max())/2 for r in np.unique(g)};F=F[[q[2]<=mid[r]<q[3] for r in g]]
            v,inv=np.unique(F,return_inverse=True)
            D={k:raw(i,CT[j['accessors'][i]['componentType']],C[j['accessors'][i]['type']])[v] for k,i in at.items()};D['TEXCOORD_0']=D['TEXCOORD_0'] if q[0]<0 else (D['TEXCOORD_0']*2-np.array(q[:2])).astype('<f4');p['attributes']={k:put(D[k],j['accessors'][i],k=='POSITION') for k,i in at.items()}
            for r in (refs(j['materials'][p['material']]) if q[0]>=0 else ()):cut[j['textures'][r['index']]['source']]=q[:2]
            p['indices']=put(inv.reshape(-1).astype(CT[ia['componentType']]),ia);continue
        p['attributes']={k:A(v) for k,v in p['attributes'].items()}
        if 'indices' in p:p['indices']=A(p['indices'])
    for s in j['skins']:
        if 'inverseBindMatrices' in s:s['inverseBindMatrices']=A(s['inverseBindMatrices'])
    for n_,i in enumerate(j['images']):
        if n_ in cut:
            import cv2
            v=j['bufferViews'][i['bufferView']];x=cv2.imdecode(np.frombuffer(b,np.uint8,v['byteLength'],v.get('byteOffset',0)),-1);h,w=x.shape[0]//2,x.shape[1]//2;u_,v_=(int(z) for z in cut[n_]);x=x[v_*h:v_*h+h,u_*w:u_*w+w];png='png' in i.get('mimeType','') and x.ndim==3 and x.shape[2]==4
            e=cv2.imencode('.png' if png else '.jpg',x,[] if png else [1,94])[1].tobytes();i['mimeType']='image/png' if png else 'image/jpeg'
            while len(blob)%4:blob.append(0)
            views.append({'buffer':0,'byteOffset':len(blob),'byteLength':len(e)});blob.extend(e);i['bufferView']=len(views)-1
        elif 'bufferView' in i:i['bufferView']=V(i['bufferView'])
    while len(blob)%4:blob.append(0)
    j['accessors']=acc;j['bufferViews']=views;j['buffers']=[{'byteLength':len(blob)}];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(blob))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(blob),0x4E4942)+blob);print(out,len(blob)//1024,'KB',[m['name'] for m in j['materials']])
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--body'];split(a[0],a[1],a[2:],'--body' in sys.argv)
