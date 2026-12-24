from poses import *;import json,struct
OUTP='/home/claude/v13/legs/NX_Callejera'
S=M.j;keep=[i for i,n in enumerate(S['nodes']) if n['name'].startswith(B) or n['name']=='Rig'];mp={o:k for k,o in enumerate(keep)}
nodes=[]
for o in keep:
    n={k:v for k,v in S['nodes'][o].items() if k in('name','translation','rotation','scale','matrix','children')}
    if 'children' in n:
        n['children']=[mp[c] for c in n['children'] if c in mp]
        if not n['children']:del n['children']
    nodes.append(n)
name2={n['name']:i for i,n in enumerate(nodes)};buf=bytearray();views=[];accs=[]
def put(a,ty,mm=False):
    a=np.asarray(a,'<f4');views.append({'buffer':0,'byteOffset':len(buf),'byteLength':a.nbytes});buf.extend(a.tobytes());d={'bufferView':len(views)-1,'componentType':5126,'count':len(a),'type':ty}
    if mm:d['min']=[float(a.min())];d['max']=[float(a.max())]
    accs.append(d);return len(accs)-1
anims=[];meta=[];ims=[]
LOOP={'CJ_Stand','CJ_Idle','CJ_Walk','CJ_Run','CJ_Sprint','CJ_Air','CJ_Fall'}
for nm,c in [('CJ_Stand',Clip(IDLE.G[:2].copy(),IDLE.hip[:2].copy(),30))]+AL:
    if nm=='CJ_Stand':c.G[1]=c.G[0];c.hip[1]=c.hip[0];c.T=1/30
    T=(len(c.G)-1)/c.fps if nm in('CJ_Walk','CJ_Run','CJ_Sprint') else c.T;R=60 if nm in('CJ_Walk','CJ_Run','CJ_Sprint') else 30;F=int(round(T*R))+1;d=resample(c,F) if F!=len(c.G) else c
    if nm in('CJ_Walk','CJ_Run','CJ_Sprint'):d.contact=c.contact
    r,t=d.local();tm=put(np.linspace(0,T,F),'SCALAR',True);t1=None;sm=[];chn=[];anim_bones=0
    for k,n in enumerate(M.names):
        if n not in name2 or n=='Rig':continue
        q=qn(r[:,k]).copy()
        for i in range(1,F):
            if (q[i]*q[i-1]).sum()<0:q[i]=-q[i]
        if nm in LOOP:q[-1]=q[0] if (q[-1]*q[0]).sum()>0 else -q[0]
        if np.abs(q-q[0]).max()<2e-4:
            if np.abs(np.abs((q[0]*M.r[k]).sum())-1)<1e-7:continue
            if t1 is None:t1=put([0.],'SCALAR',True)
            sm.append({'input':t1,'output':put(q[:1],'VEC4'),'interpolation':'LINEAR'})
        else:sm.append({'input':tm,'output':put(q,'VEC4'),'interpolation':'LINEAR'});anim_bones+=1
        chn.append({'sampler':len(sm)-1,'target':{'node':name2[n],'path':'rotation'}})
    h=I['Hips'];sm.append({'input':tm,'output':put(t[:,h],'VEC3'),'interpolation':'LINEAR'});chn.append({'sampler':len(sm)-1,'target':{'node':name2[B+'Hips'],'path':'translation'}})
    anims.append({'name':nm,'samplers':sm,'channels':chn});m={'name':nm,'loop':nm in LOOP,'duration':round(T,4)}
    if hasattr(c,'v'):m['speed']=c.v;m['contacts']={s.lower():[round(float(x),3) for x in c.contact[s]] for s in c.contact}
    if nm=='CJ_LandRun':m['endPhase']=round(float(c.endphase),4)
    meta.append(m);print(nm,F,round(T,3),'bones',anim_bones)
par={c for n in nodes for c in n.get('children',[])};root=[i for i in range(len(nodes)) if i not in par]
j={'asset':{'version':'2.0','generator':'Nexus callejera clip pack'},'scene':0,'scenes':[{'nodes':root}],'nodes':nodes,'animations':anims,'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);buf+=b'\0'*(-len(buf)%4)
open(OUTP+'.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf))
json.dump({'private':True,'prefix':'CJ_','clips':meta},open(OUTP+'.json','w'),indent=1)
import os;print(os.path.getsize(OUTP+'.glb'))
