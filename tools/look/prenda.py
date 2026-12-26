"""prenda.py model.glb out.glb material [material...] : takes the parts with those materials out of a fitted character and writes them as a garment (same skeleton, only the pictures they use).
With --body the listed materials are left OUT: what remains is the body to put garments on."""
import sys,json,struct
def load(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[28+n:]
def split(src,out,mats,body=False):
    j,b=load(src);names=[m['name'] for m in j['materials']];miss=[m for m in mats if m not in names]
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
    def V(i):
        if i not in vm:vm[i]=view(i)
        return vm[i]
    def A(i):
        if i not in am:a=dict(j['accessors'][i]);a['bufferView']=V(a['bufferView']);acc.append(a);am[i]=len(acc)-1
        return am[i]
    for p in P:
        p['attributes']={k:A(v) for k,v in p['attributes'].items()}
        if 'indices' in p:p['indices']=A(p['indices'])
    for s in j['skins']:
        if 'inverseBindMatrices' in s:s['inverseBindMatrices']=A(s['inverseBindMatrices'])
    for i in j['images']:
        if 'bufferView' in i:i['bufferView']=V(i['bufferView'])
    while len(blob)%4:blob.append(0)
    j['accessors']=acc;j['bufferViews']=views;j['buffers']=[{'byteLength':len(blob)}];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(blob))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(blob),0x4E4942)+blob);print(out,len(blob)//1024,'KB',[m['name'] for m in j['materials']])
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--body'];split(a[0],a[1],a[2:],'--body' in sys.argv)
