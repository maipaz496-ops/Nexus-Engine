// Looks: a body and its garments put together by bone name; places that exclude each other; skin left out under the cloth; files.
#include "../engine/assets/Look.h"
#include "../engine/animation/ModelRig.h"
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <cmath>
using namespace nx; namespace fs=std::filesystem;
static int fails=0; static Mat4 move(Vec3 t){ return Mat4::TRS(t,Quat{},{1,1,1}); }
#define CHECK(x) do{ if(!(x)){ std::printf("FAIL %d: %s\n",__LINE__,#x); fails++; } }while(0)
// a tube round the y axis with a skeleton of three bones; `joints` in any order
static ModelData tube(float r,float y0,float y1,const std::vector<std::string>& joints,const std::string& mat,const std::string& extra=""){
  ModelData m; const char* names[]={"Root","Hips","Spine"}; for(int i=0;i<3;i++){ ModelNode n; n.name=names[i]; n.parent=i-1; n.translation={0,i?.5f:0.f,0}; n.local=move(n.translation); if(i) m.nodes[(size_t)i-1].children.push_back(i); m.nodes.push_back(n); }
  if(!extra.empty()){ ModelNode n; n.name=extra; n.parent=1; n.translation={0,-.1f,0}; n.local=move(n.translation); m.nodes[1].children.push_back(3); m.nodes.push_back(n); }
  ModelSkin s; for(auto& j:joints) for(size_t i=0;i<m.nodes.size();i++) if(m.nodes[i].name==j){ s.joints.push_back((int)i); const Mat4 w=m.nodeWorld((int)i); s.inverseBindMatrices.push_back(move({0,-w.at(1,3),0})); } m.skins.push_back(s);
  ModelMaterial mm; mm.name=mat; mm.baseColorTex.image=0; m.materials.push_back(mm); ModelImage im; im.name=mat; m.images.push_back(im); ModelPrimitive p; p.material=0; const int N=48, H=(int)std::lround((y1-y0)/.02f);
  for(int h=0;h<=H;h++) for(int i=0;i<N;i++){ const float a=6.2831853f*i/N; Vertex v{}; v.nx=std::cos(a); v.nz=std::sin(a); v.ny=0; v.px=r*v.nx; v.pz=r*v.nz; v.py=y0+(y1-y0)*h/H; p.mesh.vertices.push_back(v); SkinVertex k; k.joints[0]=(uint16_t)(joints.size()-1); k.weights[0]=1; p.mesh.skin.push_back(k); }
  for(int h=0;h<H;h++) for(int i=0;i<N;i++){ const uint32_t a=h*N+i, b=h*N+(i+1)%N; for(uint32_t q:{a,a+N,b,b,a+N,b+N}) p.mesh.indices.push_back(q); }
  ModelMesh me; me.name=mat; me.primitives.push_back(p); m.meshes.push_back(me); ModelNode n; n.name="mesh"; n.mesh=0; n.skin=0; m.nodes.push_back(n); m.roots={0,(int)m.nodes.size()-1}; m.computeBounds(); return m; }
static Garment G(const char* id,WearSlot s){ Garment g; g.id=g.name=id; g.file=std::string("/w/")+id+".glb"; g.slot=s; return g; }
int main(){
  { // places
    std::vector<Garment> k{G("vestido",WearSlot::Whole),G("remera",WearSlot::Top),G("pantalon",WearSlot::Bottom),G("zapas",WearSlot::Shoes),G("anillo",WearSlot::Accessory),G("collar",WearSlot::Accessory)}; Look l; l.body="/w/b.glb";
    wear(l,k[1],k); wear(l,k[2],k); wear(l,k[3],k); CHECK(l.wear.size()==3); wear(l,k[0],k); CHECK((l.wear==std::vector<std::string>{k[3].file,k[0].file})); wear(l,k[1],k); CHECK((l.wear==std::vector<std::string>{k[3].file,k[1].file}));
    wear(l,k[4],k); wear(l,k[5],k); CHECK(l.wear.size()==4); wear(l,k[4],k); CHECK(l.wear.size()==4); wear(l,k[4],k,true); CHECK(l.wear.size()==3); for(int i=0;i<6;i++){ WearSlot s; CHECK(parseWearSlot(toString((WearSlot)i),s)&&s==(WearSlot)i); } }
  { // body + dress whose joints come in another order and with a bone of its own
    ModelData b=tube(.10f,.2f,1.2f,{"Root","Hips","Spine"},"calle_piel"); const ModelData d=tube(.12f,.4f,.9f,{"Spine","skirt_00","Hips"},"vestido","skirt_00"); Garment g=G("vestido",WearSlot::Whole); DressStats s; std::string e; const size_t t0=b.triangleCount();
    CHECK(dress(b,d,g,&e,&s)); CHECK(s.addedBones==1); const ModelSkin& k=b.skins[0]; CHECK(k.joints.size()==4&&k.inverseBindMatrices.size()==4); CHECK(b.nodes[(size_t)k.joints[3]].name=="skirt_00"&&b.nodes[(size_t)b.nodes[(size_t)k.joints[3]].parent].name=="Hips");
    CHECK(b.meshes[0].primitives.size()==2&&b.materials.size()==2&&b.materials[1].baseColorTex.image==1&&b.images.size()==2); CHECK(b.meshes[0].primitives[1].mesh.skin[0].joints[0]==1);      // Hips
    CHECK(s.hiddenTriangles>0&&b.triangleCount()+s.hiddenTriangles==t0+d.triangleCount()); float lo=9,hi=-9; bool in=true;     // skin is missing only well inside the dress
    std::map<int,int> rows; for(uint32_t i:b.meshes[0].primitives[0].mesh.indices) rows[(int)std::lround(b.meshes[0].primitives[0].mesh.vertices[i].py*50)]++; for(int r=10;r<=60;r++) if(!rows.count(r)){ lo=std::min(lo,r/50.f); hi=std::max(hi,r/50.f); } in=lo>=.42f&&hi<=.88f; CHECK(in&&hi>lo); std::printf("  skin left out from %.2f to %.2f m under a dress from 0.40 to 0.90 m\n",lo,hi);
    anim::ModelRig rig; CHECK(anim::buildModelRig(b,rig,&e)); CHECK(rig.skeleton->find("skirt_00")>=0); for(size_t i=0;i<k.joints.size();i++){ const Mat4 q=b.nodeWorld(k.joints[i])*k.inverseBindMatrices[i]; for(int c=0;c<16;c++) CHECK(std::fabs(q.m[c]-Mat4{}.m[c])<1e-4f); } }
  { // refused, and the body stays as it was
    ModelData b=tube(.10f,.2f,1.2f,{"Root","Hips","Spine"},"calle_piel"), w=b; std::string e; ModelData other=tube(.12f,.4f,.9f,{"Hips"},"x"); for(ModelNode& n:other.nodes) n.name="z"+n.name; CHECK(!dress(b,other,G("x",WearSlot::Top),&e)&&!e.empty()); ModelData far=tube(.12f,.4f,.9f,{"Hips"},"x"); far.skins[0].inverseBindMatrices[0]=move({0,-.9f,0}); e.clear(); CHECK(!dress(b,far,G("x",WearSlot::Top),&e)&&!e.empty());
    ModelData bare=far; bare.nodes.back().skin=-1; CHECK(!dress(b,bare,G("x",WearSlot::Top),&e)); CHECK(b.triangleCount()==w.triangleCount()&&b.nodes.size()==w.nodes.size()&&b.materials.size()==1); Garment h=G("t",WearSlot::Top); h.hides={"calle_piel"}; CHECK(dress(b,tube(.12f,.4f,.9f,{"Hips"},"x"),h,&e)); CHECK(b.meshes[0].primitives.size()==1); }
  { // files
    const std::string d=std::string(NX_TEST_TMP)+"/looks"; fs::remove_all(d); fs::create_directories(d+"/a"); Look l; l.body=d+"/b.glb"; l.wear={d+"/a/v.glb"}; std::string e; CHECK(saveLook(d+"/ella.nxlook",l,&e)); Look r; CHECK(loadLook(d+"/ella.nxlook",r,&e)&&fs::path(r.body)==fs::path(l.body).lexically_normal()&&r.wear.size()==1); { std::ifstream f(d+"/ella.nxlook"); std::string t((std::istreambuf_iterator<char>(f)),{}); CHECK(t.find(d)==std::string::npos); }     // can be moved to another phone
    std::ofstream(d+"/mal.nxlook")<<"{\"wear\":3"; CHECK(!loadLook(d+"/mal.nxlook",r,&e)); ModelData m; CHECK(!importModel(d+"/ella.nxlook",m,&e)); std::ofstream(d+"/a/v.glb")<<"no"; std::ofstream(d+"/a/v.json")<<"{\"name\":\"Vestido\",\"slot\":\"entero\",\"hides\":[\"ropa\"]}"; auto w=wardrobeOf(d); CHECK(w.size()==1&&w[0].name=="Vestido"&&w[0].slot==WearSlot::Whole&&w[0].hides.size()==1); std::ofstream(d+"/a/v.json")<<"{\"slot\":\"nariz\"}"; CHECK(wardrobeOf(d).empty()); }
  if(const char* q=std::getenv("NX_LOOK")){ ModelData m; std::string e; CHECK(importModel(q,m,&e)); if(m.skins.empty()){ std::printf("  %s\n",e.c_str()); return 1; } std::printf("  %s: %zu triangles, %zu bones, %zu parts\n",q,m.triangleCount(),m.skins[0].joints.size(),m.meshes[0].primitives.size()); for(auto& s:m.warnings) std::printf("  %s\n",s.c_str()); }
  std::printf(fails?"look_tests: %d FAILED\n":"look_tests: ok\n",fails); return fails?1:0; }
