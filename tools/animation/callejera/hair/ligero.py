"""ligero.py in.glb out.glb : far version of the loose hair as a part of its own (material pelo_lejos: six of the 16 rings of each card, two corners across, no single hairs) and JPEG for the pictures without alpha.
The engine shows X_alfa from close by and X_lejos beyond (AssetManager::instantiate)."""
import sys,os,json,struct,numpy as np,cv2
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','hair'));import measure as m
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
j,b=m.glb(sys.argv[1]);D=[b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in j['bufferViews']];M=j['meshes'][0]['primitives'];nm=lambda p:j['materials'][p['material']]['name'];p=next(p for p in M if nm(p)=='pelo_alfa');a=p['attributes'];X={k:m.acc(j,b,a[k]) for k in a};n=len(X['POSITION']);F=m.acc(j,b,p['indices']).astype(int).reshape(-1,3)
C=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)),directed=False)[1];keep=[];T=[]
for c in range(C.max()+1):
    v=np.where(C==c)[0]
    if len(v)==24:continue
    w=len(v)//16;v=v.reshape(16,w);r=v[[0,3,6,9,12,15]][:,[0,w-1]];f=F[C[F[:,0]]==c][0];nn=X['NORMAL'][r].mean((0,1));o=len(keep)*1;keep+=list(r.ravel())
    for i in range(5):
        q=[o+2*i,o+2*i+1,o+2*i+3,o+2*i+2];g=X['POSITION'][[keep[z] for z in q]]
        if np.cross(g[1]-g[0],g[3]-g[0])@X['NORMAL'][keep[q[0]]]<0:q=q[::-1]
        T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
keep=np.array(keep);P=X['POSITION'][keep].reshape(-1,2,3);mid=P.mean(1,keepdims=True);X2={k:X[k][keep] for k in X};X2['POSITION']=(mid+(P-mid)*1.06).reshape(-1,3)+X2['NORMAL']*np.tile(np.repeat([.004,.006,.005,.001,0,0],2),len(P)//6)[:,None]          # long straight pieces must not dip into the head
f_=next(x for x in M if nm(x)=='pelo_flequillo')['attributes'];y=m.acc(j,b,f_['TEXCOORD_1']);loc=(m.acc(j,b,f_['TEXCOORD_0'])[:,1]%.5)*2;y[:,0]=np.interp(loc,[0,.25,.5,1],[.17,.33,.58,.64]);D[j['accessors'][f_['TEXCOORD_1']]['bufferView']]=y.astype('<f4').tobytes()          # the fringe is short: it gets the colours of a whole lock
def acc(x,ty,ct,tg,**k):D.append(x.astype({5126:'<f4',5121:'u1',5123:'<u2'}[ct]).tobytes());j['bufferViews'].append({'buffer':0,'target':tg});j['accessors'].append(dict(bufferView=len(D)-1,componentType=ct,count=len(x),type=ty,**k));return len(j['accessors'])-1
at={k:acc(X2[k],{2:'VEC2',3:'VEC3',4:'VEC4'}[X2[k].shape[1]],j['accessors'][a[k]]['componentType'] if k=='JOINTS_0' else 5126,34962,**({'min':X2[k].min(0).astype('f4').tolist(),'max':X2[k].max(0).astype('f4').tolist()} if k=='POSITION' else {})) for k in X2}
q=json.loads(json.dumps(j['materials'][p['material']]));q['name']='pelo_lejos';j['materials'].append(q);M.append({'attributes':at,'indices':acc(np.array(T).reshape(-1),'SCALAR',5123,34963),'material':len(j['materials'])-1})
for im in j['images']:
    if im['name'] in('Pelo_orm','fleq_orm','Pelo_normal','fleq_normal') and im['mimeType']=='image/png':
        x=cv2.imdecode(np.frombuffer(D[im['bufferView']],'u1'),1);D[im['bufferView']]=cv2.imencode('.jpg',x,[1,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tobytes();im['mimeType']='image/jpeg'
B=bytearray()
for v,d in zip(j['bufferViews'],D):
    while len(B)%4:B.append(0)
    v['byteOffset']=len(B);v['byteLength']=len(d);B+=d
while len(B)%4:B.append(0)
j['buffers']=[{'byteLength':len(B)}];t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4);open(sys.argv[2],'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(B))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(B))+b'BIN\0'+bytes(B))
print('hair close %d, far %d triangles, file %.1f MB'%(sum(j['accessors'][x['indices']]['count']//3 for x in M if nm(x).startswith('pelo') and nm(x)!='pelo_lejos'),sum(j['accessors'][x['indices']]['count']//3 for x in M if nm(x).startswith('pelo') and nm(x)!='pelo_alfa'),len(B)/1e6))
