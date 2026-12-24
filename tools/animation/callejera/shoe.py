from rt import *
_S=Skel('/home/claude/calle/callejera2.glb');_j,_b=_S.j,_S.b
def shoe(s):   # rest points of the shoe (skeleton space) with their toe weight
    sk=_j['skins'][0];jn=[_j['nodes'][n]['name'] for n in sk['joints']];o=[]
    for m in _j['meshes']:
        for p in m['primitives']:
            a=p['attributes'];v=acc(_j,_b,a['POSITION']);J=acc(_j,_b,a['JOINTS_0']).astype(int);w=acc(_j,_b,a['WEIGHTS_0']);w=w/w.sum(1,keepdims=True)
            f=sum(w[:,k]*np.array([jn[x]==B+s+'Foot' for x in J[:,k]]) for k in range(4));t=sum(w[:,k]*np.array([jn[x]==B+s+'ToeBase' for x in J[:,k]]) for k in range(4));k=(f+t>.98)&(v[:,1]<.03);o.append(np.c_[v[k],t[k]])
    return np.concatenate(o)
def lowest(c,s,V):
    p=c.pos();y=0
    for b,w in(('Foot',1-V[:,3]),('ToeBase',V[:,3])):
        q=qmul(c.G[:,I[s+b]],np.broadcast_to(qc(M.gr[I[s+b]]),(len(c.G),4)));y=y+w[None]*(p[:,I[s+b],1][:,None]+qr(q[:,None],np.broadcast_to(V[:,:3]-M.gt[I[s+b]],(len(q),len(V),3)))[...,1])
    return y.min(1)
