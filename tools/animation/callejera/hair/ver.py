import json,struct,numpy as np,cv2,collections
b=open('base.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
bv=j['bufferViews'];ac=j['accessors']
T={5126:'f4',5123:'u2',5125:'u4',5121:'u1',5122:'i2',5120:'i1'};K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def A(i):
    a=ac[i];v=bv[a['bufferView']];dt=np.dtype(T[a['componentType']]);k=K[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',dt.itemsize*k)
    return np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8,offset=o)[:],(a['count'],dt.itemsize*k),(st,1)).copy().reshape(-1).view(dt).reshape(a['count'],k)
for i in(6,7,9,10,11):
    v=bv[j['images'][i]['bufferView']];q=cv2.imdecode(np.frombuffer(B,np.uint8,v['byteLength'],v.get('byteOffset',0)),-1);print(j['images'][i]['name'],q.shape,q.mean((0,1)));cv2.imwrite(j['images'][i]['name']+'.png',q)
print(j.get('extensionsUsed'));sk=j['skins'][0]['joints'];nm=[j['nodes'][x]['name'] for x in sk]
for p in j['meshes'][0]['primitives']:
    m=j['materials'][p['material']]['name']
    if not m.startswith('pelo'):continue
    P=A(p['attributes']['POSITION']).astype(float);U=A(p['attributes']['TEXCOORD_0']).astype(float);I=A(p['indices']).reshape(-1,3).astype(int);J=A(p['attributes']['JOINTS_0']);W=A(p['attributes']['WEIGHTS_0'])
    # islands by welded position
    _,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.ravel();par=list(range(inv.max()+1))
    def f(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    for t in inv[I]:par[f(t[1])]=f(t[0]);par[f(t[2])]=f(t[0])
    c=collections.defaultdict(list)
    for k,t in enumerate(I):c[f(inv[t[0]])].append(k)
    print('==',m,'islands',len(c),'U',U.min(0),U.max(0),'W',W.dtype)
    for r,ks in sorted(c.items(),key=lambda x:-len(x[1]))[:60]:
        vs=np.unique(I[ks]);d=collections.Counter()
        for v in vs:
            for a,w in zip(J[v],W[v]):d[nm[a]]+=w/(255 if W.dtype==np.uint8 else 1)
        print(len(ks),'u',U[vs].min(0).round(2),U[vs].max(0).round(2),'p',P[vs].min(0).round(3),P[vs].max(0).round(3),[(k.replace('mixamorig:','').replace('spring_',''),int(w)) for k,w in d.most_common(2)])
