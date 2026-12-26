# the hidden hips under the skirt 6 mm further in, so that nothing dark shows through in the run
import json,struct,sys,numpy as np
f=sys.argv[1];d=bytearray(open(f,'rb').read());n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);o0=28+n
if j['asset'].get('extras',{}).get('hips_in'):sys.exit('already done')
for p in j['meshes'][0]['primitives']:
    if j['materials'][p['material']]['name']!='calle_piel_piernas':continue
    def view(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert not v.get('byteStride') or v['byteStride']==12;return np.frombuffer(d,'<f4',a['count']*3,o0+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3),a
    P,a=view(p['attributes']['POSITION']);N,_=view(p['attributes']['NORMAL']);t=np.clip((P[:,1]-.84)/.09,0,1);k=t*t*(3-2*t);u,inv=np.unique(P.round(5),axis=0,return_inverse=True);inv=inv.ravel();A=np.zeros((len(u),3));np.add.at(A,inv,N);A/=np.linalg.norm(A,axis=1)[:,None]+1e-9
    P=P.copy();print('moved',(k>0).sum(),'of',len(P));P-=A[inv]*(k*.006)[:,None];v=j['bufferViews'][a['bufferView']];o=o0+v.get('byteOffset',0)+a.get('byteOffset',0);d[o:o+P.size*4]=P.astype('<f4').tobytes();a['min'],a['max']=P.min(0).tolist(),P.max(0).tolist()
j['asset'].setdefault('extras',{})['hips_in']=1;js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);B=bytes(d[o0:]);open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x4E4942)+B)
