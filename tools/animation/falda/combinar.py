"""combinar.py cuerpo.glb cabeza.glb salida.glb
cuerpo: dress, trainers, legs and the skeleton with the cage skirt_NN. cabeza: head, eyes and hair (every primitive whose material is calle_cabeza, calle_ojos or pelo*), and the skin pictures of the
body (cuerpo_normal, cuerpo_base, cuerpo_orm). Bones are matched by name; the bind poses must agree."""
import json,struct,sys,numpy as np
T={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'};K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16};SKIN=('cuerpo_normal','cuerpo_base','cuerpo_orm')
mine=lambda n:not(n in('calle_cabeza','calle_ojos') or n.startswith('pelo'))
def load(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
def arr(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d=np.dtype(T[a['componentType']]);k=K[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride') or d.itemsize*k
    return np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8,offset=o),(a['count'],d.itemsize*k),(s,1)).copy().reshape(-1).view(d).reshape(a['count'],k)
def view(j,B,i):v=j['bufferViews'][i];o=v.get('byteOffset',0);return B[o:o+v['byteLength']]
def run(fa,fb,out):
    a,A=load(fa);b,B=load(fb);na=[a['nodes'][i]['name'] for i in a['skins'][0]['joints']];nb=[b['nodes'][i]['name'] for i in b['skins'][0]['joints']]
    miss=[n for n in nb if n not in na];assert not miss,('bones missing',miss);mp=np.array([na.index(n) for n in nb]);ia,ib=arr(a,A,a['skins'][0]['inverseBindMatrices']),arr(b,B,b['skins'][0]['inverseBindMatrices']);e=np.abs(ia[mp]-ib).max();print('bones',len(na),'and',len(nb),'| largest difference of the bind poses %.6f'%e);assert e<1e-3
    o={k:v for k,v in a.items() if k not in('accessors','bufferViews','buffers','meshes','materials','textures','images','samplers','animations')};blob=bytearray();o.update(accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[]);done={}
    def put(x,tg=None):
        while len(blob)%4:blob.append(0)
        v={'buffer':0,'byteOffset':len(blob),'byteLength':len(x)};blob.extend(x);v.update({'target':tg} if tg else {});o['bufferViews'].append(v);return len(o['bufferViews'])-1
    def acc(j,Z,i,tg,x=None):
        q=dict(j['accessors'][i]);x=arr(j,Z,i) if x is None else x;q['bufferView']=put(x.tobytes(),tg);q.pop('byteOffset',None);o['accessors'].append(q);return len(o['accessors'])-1
    pics={im['name']:im for im in b['images']}
    def image(j,Z,i):
        im=j['images'][i];src=(j,Z)
        if im['name'] in SKIN and im['name'] in pics:im=pics[im['name']];src=(b,B)
        k=('i',im['name'],id(src[0]))
        if k not in done:o['images'].append({**im,'bufferView':put(view(*src,im['bufferView']))});done[k]=len(o['images'])-1
        return done[k]
    def tex(j,Z,i):
        t=j['textures'][i];k=(image(j,Z,t['source']),json.dumps(j['samplers'][t['sampler']],sort_keys=True) if 'sampler' in t else '')
        if k not in done:
            q={'source':k[0]}
            if k[1]:
                s=json.loads(k[1]);q['sampler']=o['samplers'].index(s) if s in o['samplers'] else (o['samplers'].append(s),len(o['samplers'])-1)[1]
            o['textures'].append(q);done[k]=len(o['textures'])-1
        return done[k]
    def mat(j,Z,i):
        m=json.loads(json.dumps(j['materials'][i]));k=('m',m['name'])
        if k in done:return done[k]
        if m['name'].startswith('calle_piel'):m['pbrMetallicRoughness']['metallicFactor']=0
        def walk(x):
            for q,v in x.items():
                if isinstance(v,dict):
                    if q.endswith('Texture'):v['index']=tex(j,Z,v['index'])
                    else:walk(v)
        walk(m);o['materials'].append(m);done[k]=len(o['materials'])-1;return done[k]
    P=[]
    for j,Z,want in((a,A,True),(b,B,False)):
        for p in j['meshes'][0]['primitives']:
            n=j['materials'][p['material']]['name']
            if mine(n)!=want:continue
            q={k:v for k,v in p.items() if k not in('attributes','indices','material')};q['attributes']={}
            for k,i in p['attributes'].items():
                if k.startswith('JOINTS') and not want:x=arr(j,Z,i);q['attributes'][k]=acc(j,Z,i,34962,mp[x].astype(x.dtype))
                else:q['attributes'][k]=acc(j,Z,i,34962)
            q['indices']=acc(j,Z,p['indices'],34963);q['material']=mat(j,Z,p['material']);P.append(q);print('  ','body' if want else 'head',n,j['accessors'][p['indices']]['count']//3,'tris')
    o['meshes']=[{**a['meshes'][0],'primitives':P}];o['skins']=[{**a['skins'][0],'inverseBindMatrices':acc(a,A,a['skins'][0]['inverseBindMatrices'],None)}]
    for k in b.get('extras',{}):o.setdefault('extras',{}).setdefault(k,b['extras'][k])
    if not o['samplers']:del o['samplers']
    while len(blob)%4:blob.append(0)
    o['buffers']=[{'byteLength':len(blob)}];js=json.dumps(o,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(blob))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob),0x4E4942)+blob);print('%.1f MB'%(len(blob)/1e6))
if __name__=='__main__':run(*sys.argv[1:4])
