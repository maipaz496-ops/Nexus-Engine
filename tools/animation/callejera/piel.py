"""piel.py model.glb : paints the zones of the face into the metal-rough picture of calle_cabeza: G roughness (forehead, nose and chin oilier, cheeks drier, wet lips), R = thickness (ears and wings of the nose let light through).
Works from the present picture, so it can be run again: the zones are always written from scratch over the flat value 0.65."""
import sys,json,struct,os,numpy as np,cv2
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hair'));import measure as m
f=sys.argv[1];j,b=m.glb(f);b=b[:j['buffers'][0]['byteLength']];mat=next(x for x in j['materials'] if x['name']=='calle_cabeza')['pbrMetallicRoughness'];src=lambda t:j['images'][j['textures'][t['index']]['source']]
def pic(im):v=j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);return cv2.imdecode(np.frombuffer(b[o:o+v['byteLength']],'u1'),1)
im=src(mat['metallicRoughnessTexture']);o=pic(im);c=pic(src(mat['baseColorTexture'])).astype(float);H,W=o.shape[:2];X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H)
def spot(x,y,rx,ry,p=2):return np.exp(-(np.abs((X-x)/rx)**p+np.abs((Y-y)/ry)**p))
G=np.full((H,W),.65);face=(Y<.52)
G+=face*(.10*(spot(.33,.29,.09,.10)+spot(.67,.29,.09,.10)));G-=face*(.17*spot(.5,.105,.20,.035)+.23*spot(.5,.27,.016,.09)+.27*spot(.5,.315,.035,.028)+.13*spot(.5,.47,.05,.03)+.08*(spot(.345,.245,.05,.02)+spot(.655,.245,.05,.02)))
r=np.random.default_rng(7);n=cv2.resize(r.random((64,64)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(r.random((200,200)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.4;G+=.09*(n-.5)
old=o[...,1]/255.;keep=(old>.70)&(Y<.21)|(Y>.592);lid=cv2.GaussianBlur((np.where((Y>.13)&(Y<.21),np.clip((old-.70)/.12,0,1),0)).astype(np.float32),(0,0),1.5)
b_,g_,r_=c[...,0],c[...,1],c[...,2];lip=((r_-g_)>62)&(Y>.35)&(Y<.45)&(X>.40)&(X<.60);lip=cv2.GaussianBlur(cv2.morphologyEx(lip.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9))).astype(np.float32),(0,0),2.5);G=G*(1-lip)+(.34+.10*n)*lip
base=np.where(Y>.592,old,G);G=base*(1-lid)+np.maximum(old,.7)*lid
R=1-np.clip(face*(1.*(spot(.155,.27,.036,.16,4)+spot(.845,.27,.036,.16,4))+.40*(spot(.468,.325,.022,.022)+spot(.532,.325,.022,.022))),0,1);R=np.where((Y>.605)&(Y<.80)&(X>.26)&(X<.42),.1,R)      # the ear seen from behind has its own patch
out=np.dstack([np.zeros((H,W)),G,R]);out=(np.clip(out,0,1)*255+.5).astype(np.uint8);d=cv2.imencode('.jpg',out,[1,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tobytes()
v=im['bufferView'];B=bytearray();
for i,w in enumerate(j['bufferViews']):
    x=d if i==v else b[w.get('byteOffset',0):w.get('byteOffset',0)+w['byteLength']]
    while len(B)%4:B.append(0)
    w['byteOffset']=len(B);w['byteLength']=len(x);B+=x
while len(B)%4:B.append(0)
im['mimeType']='image/jpeg';j['buffers'][0]['byteLength']=len(B);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
open(f,'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(B))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(B))+b'BIN\0'+bytes(B))
if len(sys.argv)>2:cv2.imwrite(sys.argv[2],np.hstack([cv2.cvtColor(out[...,1],8),cv2.cvtColor(out[...,2],8)]))
