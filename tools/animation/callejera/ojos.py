"""ojos.py in.glb out.glb : gives the eyes of the character a material of their own (calle_ojos) for the eye shader.
Moves the triangles of face_eye_L / face_eye_R out of calle_cabeza, subdivides them once, puts sphere normals and a flat UV (iris in the middle, 45.4 mm wide, v down) on them
and paints a texture without lights or shadows: the shader adds the depth, the wet surface and the shade of the lid."""
import sys,json,struct,os,numpy as np,cv2
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hair'));import measure as m
IRIS,PUPIL=.204,.38          # radius of the iris in UV; radius of the painted pupil / iris (the shader opens and closes it): must match NX_EYE in scene_lite.frag
def paint(n=512,seed=4):
    S=4*n;r=np.random.default_rng(seed);x=(np.arange(S)+.5)/S-.5;X,Y=np.meshgrid(x,x);R=np.hypot(X,Y)/IRIS;A=np.arctan2(Y,X)/(2*np.pi)+.5
    def ang(k,rad,lo=0.,hi=1.):          # noise in polar coordinates: k strands round, rad along
        g=r.random((rad,k)).astype(np.float32);g=np.c_[g[:,-2:],g,g[:,:2]];return cv2.remap(g,((A*k+1.5)%(k+4)).astype(np.float32),(np.clip((R-lo)/(hi-lo),0,1)*(rad-1)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    t=np.clip((R-PUPIL)/(1-PUPIL),0,1);f=.45*ang(70,4)+.35*ang(150,6)+.2*ang(320,5);f=np.clip((f-.28)*2.1,0,1);dark=np.clip(ang(46,3)*1.6-.95,0,1);wave=.10*(ang(34,1+1)-.5)
    c=lambda *v:np.array(v,float)[None,None]
    inner,mid,outer,ring=c(.27,.50,.62),c(.085,.31,.58),c(.030,.135,.36),c(.008,.022,.055)          # linear light: light blue, darker to the rim
    k1=np.clip((t+wave)/.42,0,1)[...,None];k2=np.clip((t+wave-.45)/.5,0,1)[...,None];col=inner*(1-k1)+mid*k1;col=col*(1-k2)+outer*k2
    col=col*(.50+.85*f[...,None])*(1-.45*(dark*np.clip(t*3,0,1))[...,None]);co=np.exp(-((t-.23-wave)/.055)**2)*(.4+.6*f);col=col*(1+.55*co[...,None])          # collarette: the raised, lighter ring
    q=np.clip((R-.80)/.17,0,1)**1.4;col=col*(1-.86*q[...,None])+ring*(.86*q)[...,None];p=np.clip((PUPIL+.02-R)/.035,0,1)[...,None];col=col*(1-p)+.0025*p
    sc=np.ones((S,S,3))*c(.57,.505,.49);edge=np.clip((np.abs(X)-.24)/.20,0,1);inn=np.clip((-X-.17)/.20,0,1);sc=sc*(1-.55*edge[...,None]*c(.10,.30,.30))*(1-inn[...,None]*c(.03,.24,.22))
    lo=cv2.resize(r.random((24,24)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC);sc*=(1-.07*lo)[...,None]*c(1,1,1)
    v=np.zeros((S,S),np.float32)
    for w,cnt,al in((3,16,.55),(2,46,.35)):
        l=np.zeros((S,S),np.uint8)
        for _ in range(cnt):
            s=r.choice([-1,1]);px,py=s*.47,r.normal(0,.10);a=np.pi*(s>0)+r.normal(0,.35);stop=r.uniform(.23,.36);pts=[]
            for _ in range(160):
                pts.append(((px+.5)*S,(py+.5)*S));a+=r.normal(0,.10);px+=.0022*np.cos(a);py+=.0022*np.sin(a)
                if np.hypot(px,py)<stop:break
            cv2.polylines(l,[np.array(pts,np.int32)],False,255,w,cv2.LINE_AA)
        v=np.maximum(v,cv2.GaussianBlur(l,(0,0),1.6).astype(np.float32)/255*al)
    sc=sc*(1-v[...,None]*c(.10,.62,.60));e=cv2.GaussianBlur((R<1).astype(np.float32),(0,0),S*.0045)[...,None];o=sc*(1-e)+col*e
    o=cv2.resize(o.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA);return (np.clip(np.where(o<.0031308,o*12.92,1.055*np.maximum(o,1e-6)**(1/2.4)-.055),0,1)*255+.5).astype(np.uint8)[...,::-1]
def main(src,dst):
    j,b=m.glb(src);b=bytearray(b[:j['buffers'][0]['byteLength']]);M=j['meshes'][0];p=next(p for p in M['primitives'] if j['materials'][p['material']]['name']=='calle_cabeza');a=p['attributes']
    if any(x['name']=='calle_ojos' for x in j['materials']):sys.exit('the eyes are already apart')
    P,U,J,W=[m.acc(j,b,a[k]) for k in('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')];F=m.acc(j,b,p['indices']).astype(int).reshape(-1,3);s=j['skins'][0];jn=[j['nodes'][k]['name'] for k in s['joints']]
    V,Nn,T,Jn,I=[],[],[],[],[];gone=np.zeros(len(F),bool)
    for e in('face_eye_L','face_eye_R'):
        bone=jn.index(e);on=(W*(J==bone)).sum(1)>.5;f=on[F].all(1);gone|=f;T3=F[f];ids=np.unique(T3);re={v:i for i,v in enumerate(ids)};pos=[P[i] for i in ids];uv=[(U[i]-[.1293,.7234])/.25+.5 for i in ids];uv=[np.array([1-q[0],q[1]]) for q in uv] if e.endswith('R') else uv;tri=[[re[v] for v in t] for t in T3]
        x=np.c_[2*P[ids],np.ones(len(ids))];C=np.linalg.lstsq(x,(P[ids]**2).sum(1),rcond=None)[0][:3];mid={}
        def half(a_,b_):          # by position: both sides of a seam get the same point
            k=(min(a_,b_),max(a_,b_))
            if k not in mid:
                A,B=pos[a_]-C,pos[b_]-C;d=A+B;d/=np.linalg.norm(d);mid[k]=len(pos);pos.append(C+d*(np.linalg.norm(A)+np.linalg.norm(B))/2);uv.append((uv[a_]+uv[b_])/2)
            return mid[k]
        out=[]
        for q in tri:x0,y0,z0=q;u0,v0,w0=half(x0,y0),half(y0,z0),half(z0,x0);out+=[[x0,u0,w0],[u0,y0,v0],[w0,v0,z0],[u0,v0,w0]]
        o=sum(map(len,V));V.append(np.array(pos));d=np.array(pos)-C;Nn.append(d/np.linalg.norm(d,axis=1,keepdims=True));T.append(np.array(uv));Jn+=[[bone,0,0,0]]*len(pos);I+=[[o+k for k in q] for q in out]
    V,Nn,T=[np.concatenate(x).astype('<f4') for x in(V,Nn,T)];Jn=np.array(Jn,'u1');Wn=np.tile(np.array([1,0,0,0],'<f4'),(len(V),1));I=np.array(I,'<u2').reshape(-1);F=F[~gone].astype('<u2').reshape(-1)
    ia=j['accessors'][p['indices']];iv=ia['bufferView'];o=j['bufferViews'][iv].get('byteOffset',0);b[o:o+F.nbytes]=F.tobytes();ia['count']=len(F);j['bufferViews'][iv]['byteLength']=F.nbytes
    def view(d,target=None):
        while len(b)%4:b.append(0)
        v={'buffer':0,'byteOffset':len(b),'byteLength':len(d)};v.update({'target':target} if target else {});b.extend(d);j['bufferViews'].append(v);return len(j['bufferViews'])-1
    def acc(x,ty,ct,target,**k):j['accessors'].append(dict(bufferView=view(x.tobytes(),target),componentType=ct,count=len(x),type=ty,**k));return len(j['accessors'])-1
    at={'POSITION':acc(V,'VEC3',5126,34962,min=V.min(0).tolist(),max=V.max(0).tolist()),'NORMAL':acc(Nn,'VEC3',5126,34962),'TEXCOORD_0':acc(T,'VEC2',5126,34962),'JOINTS_0':acc(Jn,'VEC4',5121,34962),'WEIGHTS_0':acc(Wn,'VEC4',5126,34962)}
    j['images'].append({'name':'ojos_base','mimeType':'image/jpeg','bufferView':view(cv2.imencode('.jpg',paint(),[1,93])[1].tobytes())});j['textures'].append({'sampler':0,'source':len(j['images'])-1})
    j['materials'].append({'name':'calle_ojos','pbrMetallicRoughness':{'baseColorTexture':{'index':len(j['textures'])-1},'metallicFactor':0,'roughnessFactor':.1}})
    M['primitives'].append({'attributes':at,'indices':acc(I,'SCALAR',5123,34963),'material':len(j['materials'])-1})
    while len(b)%4:b.append(0)
    j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(dst,'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(b))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(b))+b'BIN\0'+bytes(b));print('eyes: %d triangles, %d vertices apart; head keeps %d'%(len(I)//3,len(V),len(F)//3))
if __name__=='__main__':
    if sys.argv[1]=='paint':cv2.imwrite(sys.argv[2],paint())
    else:main(sys.argv[1],sys.argv[2])
