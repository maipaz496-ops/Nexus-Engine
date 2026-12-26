#include "Look.h"
#include "../core/Json.h"
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <unordered_map>
namespace fs=std::filesystem;
namespace nx {
static const char* kSlots[]={"entero","arriba","abajo","calzado","cabeza","accesorio"};
const char* toString(WearSlot s){ return kSlots[(int)s]; }
bool parseWearSlot(const std::string& s,WearSlot& o){ for(int i=0;i<6;i++) if(s==kSlots[i]){ o=(WearSlot)i; return true; } return false; }
static bool readText(const std::string& p,std::string& t){ std::ifstream f(p,std::ios::binary); if(!f) return false; t.assign(std::istreambuf_iterator<char>(f),{}); return true; }
static bool isFile(const std::string& p){ std::error_code ec; return fs::is_regular_file(p,ec); }
bool readGarment(const std::string& glb,Garment& g,std::string* err){
  g=Garment{}; if(!isFile(glb)){ if(err)*err="no garment at "+glb; return false; }
  g.file=glb; g.id=fs::path(glb).stem().string(); g.name=g.id; const std::string side=fs::path(glb).replace_extension(".json").string(); std::string t; if(!readText(side,t)) return true;
  Json j; std::string e; if(!Json::parse(t,j,&e)||!j.isObject()){ if(err)*err=side+": "+(e.empty()?"not an object":e); return false; }
  g.name=j["name"].asString(g.name); if(j["slot"].isString()&&!parseWearSlot(j["slot"].asString(),g.slot)){ if(err)*err=side+": unknown slot '"+j["slot"].asString()+"'"; return false; }
  for(const Json& h:j["hides"].items()) if(h.isString()) g.hides.push_back(h.asString());
  g.keepBody=j["keepBody"].asBool(false); g.basic=j["basic"].asBool(false); if(j["icon"].isString()) g.icon=(fs::path(glb).parent_path()/j["icon"].asString()).string(); return true; }
std::vector<Garment> wardrobeOf(const std::string& folder){
  std::vector<Garment> v; std::error_code ec; for(fs::recursive_directory_iterator it(folder,fs::directory_options::skip_permission_denied,ec),end;!ec&&it!=end;it.increment(ec)){
    if(!it->is_regular_file(ec)||it->path().extension()!=".glb") continue; Garment g; if(readGarment(it->path().string(),g)) v.push_back(std::move(g)); }
  std::sort(v.begin(),v.end(),[](const Garment& a,const Garment& b){ return a.slot!=b.slot?a.slot<b.slot:(a.name!=b.name?a.name<b.name:a.file<b.file); }); return v; }
bool sameplace(WearSlot a,WearSlot b){
  if(a==WearSlot::Accessory||b==WearSlot::Accessory) return false; if(a==b) return true;
  auto whole=[](WearSlot x,WearSlot y){ return x==WearSlot::Whole&&(y==WearSlot::Top||y==WearSlot::Bottom); }; return whole(a,b)||whole(b,a); }
void wear(Look& l,const Garment& g,const std::vector<Garment>& known,bool off){
  l.wear.erase(std::remove_if(l.wear.begin(),l.wear.end(),[&](const std::string& f){ if(f==g.file) return true; if(off) return false; for(const Garment& k:known) if(k.file==f) return sameplace(k.slot,g.slot); return false; }),l.wear.end());
  if(!off) l.wear.push_back(g.file); }
bool loadLook(const std::string& path,Look& o,std::string* err){
  o=Look{}; std::string t; if(!readText(path,t)){ if(err)*err="cannot open "+path; return false; } Json j; std::string e; if(!Json::parse(t,j,&e)||!j.isObject()||!j["body"].isString()){ if(err)*err=path+": "+(e.empty()?"a look needs a body":e); return false; }
  const fs::path dir=fs::path(path).parent_path(); auto full=[&](const std::string& s){ const fs::path p(s); return (p.is_absolute()?p:dir/p).lexically_normal().string(); };
  o.body=full(j["body"].asString()); for(const Json& w:j["wear"].items()) if(w.isString()) o.wear.push_back(full(w.asString())); return true; }
bool saveLook(const std::string& path,const Look& l,std::string* err){
  std::error_code ec; const fs::path dir=fs::absolute(fs::path(path),ec).parent_path(); fs::create_directories(dir,ec); auto rel=[&](const std::string& s){ const fs::path r=fs::absolute(s,ec).lexically_normal().lexically_relative(dir.lexically_normal()); return r.empty()?s:r.generic_string(); };
  Json j=Json::object(); j.set("body",Json(rel(l.body))); Json w=Json::array(); for(const std::string& f:l.wear) w.push(Json(rel(f))); j.set("wear",w);
  const std::string tmp=path+".tmp"; { std::ofstream f(tmp,std::ios::binary|std::ios::trunc); f<<j.dump(2)<<"\n"; if(!f){ if(err)*err="cannot write "+path; return false; } } fs::rename(tmp,path,ec); if(ec){ if(err)*err="cannot write "+path+": "+ec.message(); return false; } return true; }

// ---- cloth over skin ----
namespace {
struct Tri { Vec3 a,b,c; };
struct Grid {      // triangles of the cloth in cells of 3 cm; rays are only a few centimetres long
  static constexpr float S=.03f; std::vector<Tri> t; std::unordered_map<uint64_t,std::vector<uint32_t>> cell;
  static int at(float x){ return (int)std::floor(x/S); } static uint64_t key(int x,int y,int z){ return ((uint64_t)(uint32_t)(x+(1<<20))<<42)|((uint64_t)(uint32_t)(y+(1<<20))<<21)|(uint32_t)(z+(1<<20)); }
  void add(const Tri& q){ const uint32_t i=(uint32_t)t.size(); t.push_back(q); const Vec3 lo=vmin(vmin(q.a,q.b),q.c), hi=vmax(vmax(q.a,q.b),q.c);
    for(int x=at(lo.x);x<=at(hi.x);x++) for(int y=at(lo.y);y<=at(hi.y);y++) for(int z=at(lo.z);z<=at(hi.z);z++) cell[key(x,y,z)].push_back(i); }
  bool hit(const Vec3& o,const Vec3& d,float len)const{ const Vec3 e=o+d*len, lo=vmin(o,e), hi=vmax(o,e);
    for(int x=at(lo.x);x<=at(hi.x);x++) for(int y=at(lo.y);y<=at(hi.y);y++) for(int z=at(lo.z);z<=at(hi.z);z++){ auto it=cell.find(key(x,y,z)); if(it==cell.end()) continue;
      for(uint32_t i:it->second){ const Tri& q=t[i]; const Vec3 u=q.b-q.a, v=q.c-q.a, p=cross(d,v); const float det=dot(u,p); if(std::fabs(det)<1e-12f) continue; const float in=1.f/det; const Vec3 s=o-q.a; const float a=dot(s,p)*in; if(a<-1e-4f||a>1.0001f) continue;
        const Vec3 r=cross(s,u); const float b=dot(d,r)*in; if(b<-1e-4f||a+b>1.0001f) continue; const float k=dot(v,r)*in; if(k>=0.f&&k<=len) return true; } } return false; } };
uint64_t weldKey(const Vertex& v){ auto q=[](float f){ return (uint64_t)((int64_t)std::lround(f*20000.f)+(1<<20))&0x1FFFFF; }; return (q(v.px)<<42)|(q(v.py)<<21)|q(v.pz); }
int skinnedNode(const ModelData& m){ for(size_t i=0;i<m.nodes.size();i++){ const ModelNode& n=m.nodes[i]; if(n.mesh>=0&&n.mesh<(int)m.meshes.size()&&n.skin>=0&&n.skin<(int)m.skins.size()) return (int)i; } return -1; }
}
bool dress(ModelData& body,const ModelData& gm,const Garment& g,std::string* err,DressStats* st){
  auto fail=[&](const std::string& m){ if(err)*err=g.name+": "+m; return false; }; const int bn=skinnedNode(body), gn=skinnedNode(gm); if(bn<0) return fail("the body has no skeleton"); if(gn<0) return fail("the garment has no skeleton: it has to be fitted to the character first");
  const ModelSkin& gs=gm.skins[(size_t)gm.nodes[(size_t)gn].skin]; ModelSkin bs=body.skins[(size_t)body.nodes[(size_t)bn].skin]; std::vector<ModelNode> nodes=body.nodes; std::unordered_map<std::string,int> byName; for(size_t i=nodes.size();i-->0;) byName[nodes[i].name]=(int)i;
  std::unordered_map<int,int> slotOf; for(size_t i=0;i<bs.joints.size();i++) slotOf[bs.joints[i]]=(int)i; DressStats s;
  // joints, by name; new ones hang under the parent of the same name
  std::vector<uint16_t> map(gs.joints.size()); int shared=0; std::vector<int> fresh;
  auto ensure=[&](auto&& self,int n)->int{ if(n<0) return -1; const ModelNode& src=gm.nodes[(size_t)n]; auto it=byName.find(src.name); if(it!=byName.end()) return it->second; const int p=self(self,src.parent); if(p<0) return -1;
    ModelNode c=src; c.children.clear(); c.parent=p; c.mesh=c.skin=-1; const int id=(int)nodes.size(); nodes.push_back(c); nodes[(size_t)p].children.push_back(id); byName[src.name]=id; fresh.push_back(id); return id; };
  for(size_t i=0;i<gs.joints.size();i++){ const int n=gs.joints[i]; const bool known=byName.count(gm.nodes[(size_t)n].name)>0; const int t=ensure(ensure,n); if(t<0) return fail("bone '"+gm.nodes[(size_t)n].name+"' is not in this character"); if(known) shared++;
    const Mat4 ib=i<gs.inverseBindMatrices.size()?gs.inverseBindMatrices[i]:Mat4{}; auto f=slotOf.find(t); if(f==slotOf.end()){ const int k=(int)bs.joints.size(); bs.joints.push_back(t); bs.inverseBindMatrices.resize((size_t)k); bs.inverseBindMatrices.push_back(ib); slotOf[t]=k; map[i]=(uint16_t)k; }
    else { map[i]=(uint16_t)f->second; if(known&&(size_t)f->second<bs.inverseBindMatrices.size()){ const Mat4& a=bs.inverseBindMatrices[(size_t)f->second]; float d=0; for(int q=0;q<16;q++) d=std::max(d,std::fabs(a.m[q]-ib.m[q])); if(d>.02f) return fail("it was fitted to a body in another pose or size (bone '"+gm.nodes[(size_t)n].name+"')"); } } }
  if(!shared) return fail("it shares no bone with this character"); if(bs.joints.size()>256) return fail("too many bones together ("+std::to_string(bs.joints.size())+")"); s.addedBones=(uint32_t)fresh.size();
  ModelMesh& bm=body.meshes[(size_t)body.nodes[(size_t)bn].mesh]; const ModelMesh& cm=gm.meshes[(size_t)gm.nodes[(size_t)gn].mesh];
  // parts of the body this garment replaces
  auto matName=[&](const ModelPrimitive& p)->std::string{ return p.material>=0&&p.material<(int)body.materials.size()?body.materials[(size_t)p.material].name:std::string(); };
  bm.primitives.erase(std::remove_if(bm.primitives.begin(),bm.primitives.end(),[&](const ModelPrimitive& p){ return std::find(g.hides.begin(),g.hides.end(),matName(p))!=g.hides.end(); }),bm.primitives.end());
  if(!g.keepBody){ Grid cloth; for(const ModelPrimitive& p:cm.primitives){ const bool cut=p.material>=0&&p.material<(int)gm.materials.size()&&gm.materials[(size_t)p.material].alphaMode!=ModelAlphaMode::Opaque; if(cut) continue;   // lace and see-through cloth hide nothing
        const auto& V=p.mesh.vertices; const auto& I=p.mesh.indices; auto P=[&](uint32_t i){ return Vec3{V[i].px,V[i].py,V[i].pz}; }; for(size_t i=0;i+2<I.size();i+=3) cloth.add({P(I[i]),P(I[i+1]),P(I[i+2])}); }
    if(!cloth.t.empty()) for(ModelPrimitive& p:bm.primitives){ const std::string mn=matName(p); if(mn.compare(0,10,"calle_piel")!=0&&mn.compare(0,4,"piel")!=0&&mn.compare(0,4,"skin")!=0) continue;     // only skin: never hair, head, eyes or another garment
      MeshData& M=p.mesh; const size_t n=M.vertices.size(); std::vector<uint32_t> w(n); std::unordered_map<uint64_t,uint32_t> weld; std::vector<uint8_t> under;
      for(size_t i=0;i<n;i++){ auto r=weld.emplace(weldKey(M.vertices[i]),(uint32_t)under.size()); if(r.second) under.push_back(1); w[i]=r.first->second; }
      for(size_t i=0;i<n;i++){ if(!under[w[i]]) continue; const Vertex& v=M.vertices[i]; const Vec3 N=normalize(Vec3{v.nx,v.ny,v.nz}), P=Vec3{v.px,v.py,v.pz}-N*.004f; Vec3 T=std::fabs(N.y)<.9f?normalize(cross(N,Vec3{0,1,0})):Vec3{1,0,0}; const Vec3 B=cross(N,T);
        bool all=cloth.hit(P,N,.055f); for(int k=0;all&&k<4;k++){ const Vec3 d=normalize(N+(k<2?T:B)*((k&1)?-.55f:.55f)); all=cloth.hit(P,d,.07f); } if(!all) under[w[i]]=0; }
      for(int ring=0;ring<2;ring++){ std::vector<uint8_t> next=under; for(size_t i=0;i+2<M.indices.size();i+=3){ const uint32_t a=w[M.indices[i]], b=w[M.indices[i+1]], c=w[M.indices[i+2]]; if(!under[a]||!under[b]||!under[c]) next[a]=next[b]=next[c]=0; } under.swap(next); }     // the rim stays
      std::vector<uint32_t> keep; keep.reserve(M.indices.size()); for(size_t i=0;i+2<M.indices.size();i+=3){ s.bodyTriangles++; if(under[w[M.indices[i]]]&&under[w[M.indices[i+1]]]&&under[w[M.indices[i+2]]]){ s.hiddenTriangles++; continue; } for(int k=0;k<3;k++) keep.push_back(M.indices[i+k]); } M.indices.swap(keep); }
    bm.primitives.erase(std::remove_if(bm.primitives.begin(),bm.primitives.end(),[](const ModelPrimitive& p){ return p.mesh.indices.empty(); }),bm.primitives.end()); }
  // materials, pictures and meshes of the garment go after those of the body
  const int mi=(int)body.materials.size(), ii=(int)body.images.size(); body.images.insert(body.images.end(),gm.images.begin(),gm.images.end());
  for(ModelMaterial m:gm.materials){ for(ModelTextureRef* t:{&m.baseColorTex,&m.metallicRoughnessTex,&m.normalTex,&m.occlusionTex,&m.emissiveTex,&m.metallicTex,&m.roughnessTex}) if(t->image>=0) t->image+=ii; body.materials.push_back(std::move(m)); }
  for(ModelPrimitive p:cm.primitives){ if(p.material>=0) p.material+=mi; for(SkinVertex& v:p.mesh.skin) for(int k=0;k<4;k++) v.joints[k]=v.joints[k]<map.size()?map[v.joints[k]]:0; s.addedTriangles+=(uint32_t)p.mesh.indices.size()/3; bm.primitives.push_back(std::move(p)); }
  body.nodes.swap(nodes); body.skins[(size_t)body.nodes[(size_t)bn].skin]=std::move(bs); body.computeBounds(); if(st){ st->bodyTriangles+=s.bodyTriangles; st->hiddenTriangles+=s.hiddenTriangles; st->addedBones+=s.addedBones; st->addedTriangles+=s.addedTriangles; } return true; }
Image garmentPicture(const ModelData& m,uint32_t size){
  Image im; im.width=im.height=std::max(16u,std::min(size,512u)); im.pixels.assign((size_t)im.width*im.width*4,0); const int gn=skinnedNode(m); if(gn<0) return im; const auto& prims=m.meshes[(size_t)m.nodes[(size_t)gn].mesh].primitives; const int N=(int)im.width*2;      // drawn double, then halved
  auto shown=[&](const ModelPrimitive& p){ return p.material<0||p.material>=(int)m.materials.size()||m.materials[(size_t)p.material].name.compare(0,10,"calle_piel")!=0; };      // the skin that comes with a garment is not part of its picture
  Vec3 lo{1e9f,1e9f,1e9f}, hi{-1e9f,-1e9f,-1e9f}; const float ca=std::cos(.42f), sa=std::sin(.42f); auto turn=[&](float x,float y,float z){ return Vec3{x*ca-z*sa,y,x*sa+z*ca}; };
  for(const auto& p:prims) if(shown(p)) for(uint32_t i:p.mesh.indices){ const Vertex& v=p.mesh.vertices[i]; const Vec3 q=turn(v.px,v.py,v.pz); lo=vmin(lo,q); hi=vmax(hi,q); } if(lo.x>hi.x) return im;
  const float k=.92f*N/std::max(1e-3f,std::max(hi.x-lo.x,hi.y-lo.y)), cx=(lo.x+hi.x)*.5f, cy=(lo.y+hi.y)*.5f; std::vector<float> depth((size_t)N*N,-1e9f), rgb((size_t)N*N*3,0.f); const Vec3 L=normalize(Vec3{-.45f,.6f,.75f});
  for(const auto& p:prims){ if(!shown(p)) continue; const ModelMaterial* mm=p.material>=0&&p.material<(int)m.materials.size()?&m.materials[(size_t)p.material]:nullptr; const Image* tx=mm&&mm->baseColorTex.image>=0&&mm->baseColorTex.image<(int)m.images.size()?&m.images[(size_t)mm->baseColorTex.image].decoded:nullptr; if(tx&&tx->empty()) tx=nullptr; const auto& V=p.mesh.vertices; const auto& I=p.mesh.indices;
    for(size_t t=0;t+2<I.size();t+=3){ const Vertex* v[3]={&V[I[t]],&V[I[t+1]],&V[I[t+2]]}; Vec3 q[3]; for(int i=0;i<3;i++){ q[i]=turn(v[i]->px,v[i]->py,v[i]->pz); q[i].x=(q[i].x-cx)*k+N*.5f; q[i].y=N*.5f-(q[i].y-cy)*k; } const float ar=(q[1].x-q[0].x)*(q[2].y-q[0].y)-(q[2].x-q[0].x)*(q[1].y-q[0].y); if(std::fabs(ar)<1e-9f) continue;
      const int x0=std::max(0,(int)std::floor(std::min({q[0].x,q[1].x,q[2].x}))), x1=std::min(N-1,(int)std::ceil(std::max({q[0].x,q[1].x,q[2].x}))), y0=std::max(0,(int)std::floor(std::min({q[0].y,q[1].y,q[2].y}))), y1=std::min(N-1,(int)std::ceil(std::max({q[0].y,q[1].y,q[2].y})));
      for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ const float X=x+.5f, Y=y+.5f, b=((X-q[0].x)*(q[2].y-q[0].y)-(q[2].x-q[0].x)*(Y-q[0].y))/ar, c=((q[1].x-q[0].x)*(Y-q[0].y)-(X-q[0].x)*(q[1].y-q[0].y))/ar, a=1-b-c; if(a<-.001f||b<-.001f||c<-.001f) continue;
        const float z=a*q[0].z+b*q[1].z+c*q[2].z; const size_t o=(size_t)y*N+x; if(z<=depth[o]) continue; float col[4]={.8f,.8f,.8f,1}; if(mm) for(int i=0;i<4;i++) col[i]=mm->baseColor[i];
        if(tx){ float u=a*v[0]->u+b*v[1]->u+c*v[2]->u, w=a*v[0]->v+b*v[1]->v+c*v[2]->v; u-=std::floor(u); w-=std::floor(w); const uint8_t* s=&tx->pixels[((size_t)std::min<uint32_t>(tx->height-1,(uint32_t)(w*tx->height))*tx->width+std::min<uint32_t>(tx->width-1,(uint32_t)(u*tx->width)))*4]; for(int i=0;i<3;i++) col[i]*=std::pow(s[i]/255.f,2.2f); col[3]*=s[3]/255.f; } if(mm&&mm->alphaMode!=ModelAlphaMode::Opaque&&col[3]<.5f) continue;
        Vec3 n=turn(a*v[0]->nx+b*v[1]->nx+c*v[2]->nx,a*v[0]->ny+b*v[1]->ny+c*v[2]->ny,a*v[0]->nz+b*v[1]->nz+c*v[2]->nz); n=normalize(n); if(n.z<0) n=n*-1.f; const float l=.42f+.75f*std::max(0.f,dot(n,L)), rim=.10f*std::pow(1.f-std::min(1.f,n.z),3.f); depth[o]=z; for(int i=0;i<3;i++) rgb[o*3+i]=col[i]*l+rim; } } }
  for(uint32_t y=0;y<im.height;y++) for(uint32_t x=0;x<im.width;x++){ float s[3]={0,0,0}; int n=0; for(int j=0;j<2;j++) for(int i=0;i<2;i++){ const size_t o=((size_t)y*2+j)*N+x*2+i; if(depth[o]>-1e8f){ n++; for(int c=0;c<3;c++) s[c]+=rgb[o*3+c]; } } uint8_t* d=&im.pixels[((size_t)y*im.width+x)*4]; if(n) for(int c=0;c<3;c++) d[c]=(uint8_t)std::lround(255.f*std::pow(std::min(1.f,s[c]/n),1/2.2f)); d[3]=(uint8_t)(n*255/4); } return im; }
bool importLook(const std::string& path,ModelData& out,std::string* err,const ModelImportOptions& opt){
  out=ModelData{}; Look l; if(!loadLook(path,l,err)) return false; if(fs::path(l.body).extension()==".nxlook"){ if(err)*err=path+": the body of a look cannot be a look"; return false; }
  if(!importModel(l.body,out,err,opt)) return false; std::vector<std::string> warn;
  for(const std::string& f:l.wear){ Garment g; ModelData m; std::string e; if(!readGarment(f,g,&e)||!importModel(f,m,&e,opt)||!dress(out,m,g,&e)) warn.push_back("left out: "+e); }      // a garment that is missing never leaves the player without a character
  out.warnings.insert(out.warnings.end(),warn.begin(),warn.end()); out.name=fs::path(path).stem().string(); out.sourcePath=path; return true; }
}
