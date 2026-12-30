#include "MaterialKinds.h"
#include "../core/Math.h"
#include <cmath>
#include <algorithm>
namespace nx {
const std::vector<MaterialKind>& materialKinds(){
  static const std::vector<MaterialKnob> cloth={{"baseColor","Color",true},{"roughness","Aspereza",true},{"detail","Trama",true},{"sheen","Brillo del borde",true},{"aniso","Reflejo",false},{"soft","Tamaño de la trama",false}};
  static const std::vector<MaterialKind> k={
    {"skin","Piel",kSwitchSkin,Grain::Pores,{{"baseColor","Color",true},{"sheen","Brillo",true},{"roughness","Aspereza",true},{"detail","Poros",true},{"aniso","Luz a través",false},{"soft","Tamaño de los poros",false}}},
    {"eye","Ojos",kSwitchEye,Grain::None,{{"baseColor","Color",true},{"sheen","Humedad",true},{"aniso","Pupila",true},{"detail","Profundidad",true},{"soft","Sombra del párpado",false}}},
    {"hair","Pelo",kSwitchHair,Grain::None,{{"emissiveColor","Color raíz",true},{"baseColor","Color puntas",true},{"sheen","Brillo",true},{"roughness","Aspereza",true},{"detail","Variación",true},{"aniso","Luz en las puntas",true},{"soft","Profundidad",false},{"normalStrength","Relieve",false}}},
    {"cotton","Algodón",kSwitchCloth,Grain::Weave,cloth}, {"silk","Seda",kSwitchCloth,Grain::Weave,cloth}, {"velvet","Terciopelo",kSwitchCloth,Grain::Knit,cloth}, {"wool","Lana",kSwitchCloth,Grain::Knit,cloth},
    {"leather","Cuero",kSwitchCloth,Grain::Leather,{{"baseColor","Color",true},{"roughness","Aspereza",true},{"detail","Grano",true},{"specular","Brillo",true},{"soft","Tamaño del grano",false}}},
    {"paint","Pintura de auto",kSwitchPaint,Grain::None,{{"baseColor","Color",true},{"sheen","Laca",true},{"detail","Brillitos",true},{"metallic","Metalizado",true},{"aniso","Cambio de color",true},{"emissiveColor","Segundo color",true},{"soft","Tamaño de brillitos",false},{"roughness","Aspereza",false}}},
    {"efecto","Efecto",kSwitchEffect,Grain::None,{{"baseColor","Color",true},{"emissiveColor","Segundo color",true},{"sheen","Velocidad",true},{"aniso","Tamaño",true},{"soft","Fuerza",true}}},
    {"metal","Metal",0,Grain::None,{{"baseColor","Color",true},{"roughness","Aspereza",true},{"metallic","Metal",true},{"normalStrength","Relieve",false}}}};
  return k; }
const std::vector<MaterialPreset>& materialPresets(){
  //                                                    rough metal spec  detail sheen aniso soft   tint  colour            grain           picture
  static const std::vector<MaterialPreset> p={
    {"piel_natural","Natural","skin",                   1.f,  0,   .5f,  .26f, .50f, .6f,  .203f, false,{1,1,1},          Grain::Pores,   {.90f,.68f,.56f}},
    {"piel_mate","Mate","skin",                         1.f,  0,   .35f, .22f, .12f, .6f,  .203f, false,{1,1,1},          Grain::Pores,   {.86f,.63f,.51f}},
    {"piel_brillo","Luminosa","skin",                   .82f, 0,   .55f, .20f, .75f, .7f,  .203f, false,{1,1,1},          Grain::Pores,   {.93f,.72f,.60f}},
    {"piel_transpirada","Transpirada","skin",           .55f, 0,   .7f,  .32f, 1.f,  .6f,  .203f, false,{1,1,1},          Grain::Pores,   {.88f,.64f,.52f}},
    {"ojos_naturales","Naturales","eye",                .1f,  0,   .5f,  .80f, .80f, .5f,  .82f,  false,{1,1,1},          Grain::None,    {.30f,.60f,.85f}},
    {"ojos_llorosos","Llorosos","eye",                  .1f,  0,   .5f,  .80f, 1.f,  .58f, .60f,  false,{1,.96f,.95f},    Grain::None,    {.35f,.62f,.84f}},
    {"ojos_noche","De noche","eye",                     .1f,  0,   .5f,  .85f, .85f, .85f, .75f,  false,{1,1,1},          Grain::None,    {.22f,.45f,.72f}},
    {"ojos_mate","Mate","eye",                          .1f,  0,   .5f,  .50f, .15f, .5f,  .80f,  false,{1,1,1},          Grain::None,    {.36f,.56f,.74f}},
    {"pelo_natural","Natural","hair",                   1.f,  0,   .5f,  .55f, .35f, .60f, .70f,  false,{1,1,1},          Grain::None,    {.80f,.42f,.52f}},
    {"pelo_brillo","Con brillo","hair",                 .75f, 0,   .5f,  .50f, .80f, .70f, .70f,  false,{1,1,1},          Grain::None,    {.85f,.45f,.56f}},
    {"pelo_mojado","Mojado","hair",                     .38f, 0,   .5f,  .35f, 1.f,  .25f, .95f,  false,{.62f,.62f,.64f}, Grain::None,    {.50f,.24f,.31f}},
    {"algodon","Algodón suave","cotton",                1.f,  0,   .30f, .45f, .22f, 0,    .46f,  false,{1,1,1},          Grain::Weave,   {.90f,.89f,.86f}},
    {"jean","Jean","cotton",                            1.f,  0,   .25f, .90f, .12f, 0,    .30f,  true, {.20f,.29f,.42f}, Grain::Twill,   {.23f,.33f,.48f}},
    {"seda","Seda","silk",                              .58f, 0,   .6f,  .12f, .35f, .80f, .70f,  false,{1,1,1},          Grain::Weave,   {.86f,.74f,.70f}},
    {"satin","Satén","silk",                            .44f, 0,   .7f,  .05f, .25f, 1.f,  .70f,  false,{1,1,1},          Grain::Weave,   {.70f,.30f,.38f}},
    {"terciopelo","Terciopelo","velvet",                1.f,  0,   .15f, .35f, 1.f,  0,    .60f,  false,{1,1,1},          Grain::Knit,    {.45f,.10f,.20f}},
    {"lana","Lana","wool",                              1.f,  0,   .15f, 1.f,  .45f, 0,    .14f,  false,{1,1,1},          Grain::Knit,    {.78f,.70f,.58f}},
    {"cuero","Cuero","leather",                         .55f, 0,   .6f,  .70f, .05f, 0,    .20f,  false,{1,1,1},          Grain::Leather, {.34f,.20f,.13f}},
    {"cuero_gastado","Cuero gastado","leather",         .85f, 0,   .4f,  1.f,  .12f, 0,    .16f,  false,{1,1,1},          Grain::Leather, {.46f,.33f,.23f}},
    {"charol","Charol","leather",                       .16f, 0,   1.f,  .06f, 0,    0,    .20f,  false,{1,1,1},          Grain::Leather, {.08f,.08f,.09f}},
    {"pintura_lisa","Brillante","paint",                .30f, 0,   .5f,  0,    1.f,  0,    .20f,  false,{1,1,1},          Grain::None,    {.75f,.05f,.06f}},
    {"pintura_metalizada","Metalizada","paint",         .35f, .55f,.5f,  .50f, 1.f,  0,    .20f,  false,{1,1,1},          Grain::None,    {.35f,.45f,.60f}},
    {"pintura_perlada","Perlada","paint",               .35f, .45f,.5f,  .45f, 1.f,  .55f, .12f,  false,{1,1,1},          Grain::None,    {.88f,.84f,.86f}},
    {"pintura_camaleon","Camaleón","paint",             .28f, .90f,.5f,  .35f, 1.f,  1.f,  .16f,  true, {.30f,.12f,.62f}, Grain::None,    {.36f,.18f,.70f}},
    {"pintura_mate","Mate","paint",                     .60f, .30f,.5f,  .10f, .12f, 0,    .20f,  false,{1,1,1},          Grain::None,    {.20f,.21f,.24f}},
    {"efecto_neon","Neón","efecto",                     .30f, 0,   .5f,  3/32.f,.50f,.50f, .50f,  true, {1.f,.18f,.52f},  Grain::None,    {1.f,.40f,.70f}},
    {"acero","Acero","metal",                           .38f, 1.f, .5f,  0,    0,    0,    0,     true, {.77f,.78f,.80f}, Grain::None,    {.77f,.78f,.80f}},
    {"cromo","Cromo","metal",                           .10f, 1.f, .5f,  0,    0,    0,    0,     true, {.90f,.91f,.92f}, Grain::None,    {.90f,.91f,.92f}},
    {"oro","Oro","metal",                               .24f, 1.f, .5f,  0,    0,    0,    0,     true, {1.f,.82f,.42f},  Grain::None,    {1.f,.82f,.42f}},
    {"cobre","Cobre","metal",                           .32f, 1.f, .5f,  0,    0,    0,    0,     true, {.94f,.66f,.54f}, Grain::None,    {.94f,.66f,.54f}}};
  return p; }
const MaterialKind* findMaterialKind(std::string_view id){ for(const auto& k:materialKinds()) if(id==k.id) return &k; return nullptr; }
const MaterialPreset* findMaterialPreset(std::string_view id){ for(const auto& p:materialPresets()) if(id==p.id) return &p; return nullptr; }

// ------------------------------------------------------------------------------------------------ grain
static float hash2(int x,int y,int s){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)s*2246822519u; h=(h^(h>>13))*1274126177u; return (float)((h^(h>>16))&0xFFFFFF)/16777215.f; }
static void cells(float x,float y,int n,int seed,float& near1,float& near2,float& id){      // tiling Worley noise, x and y in 0..1, distances in cells
  x*=n; y*=n; const int cx=(int)std::floor(x), cy=(int)std::floor(y); near1=near2=9; id=0;
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ const int a=((cx+i)%n+n)%n, b=((cy+j)%n+n)%n; const float dx=cx+i+.15f+.7f*hash2(a,b,seed)-x, dy=cy+j+.15f+.7f*hash2(a,b,seed+1)-y, d=std::sqrt(dx*dx+dy*dy);
    if(d<near1){ near2=near1; near1=d; id=hash2(a,b,seed+2); } else near2=std::min(near2,d); } }
static float grainHeight(Grain g,float x,float y){
  const float tau=2*kPi; float a,b,id;
  switch(g){
    case Grain::Pores: { cells(x,y,11,3,a,b,id); const float pit=std::max(0.f,1.f-a/(.20f+.16f*id)); float c,d,e; cells(x,y,7,9,c,d,e); return -.9f*pit*pit*(3-2*pit)+.55f*std::min(d-c,.35f)+.10f*hash2((int)(x*64),(int)(y*64),5); }      // pits, and the fine net of lines between them
    case Grain::Weave: { const float n=16; const int ix=(int)(x*n), iy=(int)(y*n); const float u=x*n-ix-.5f, v=y*n-iy-.5f; const bool over=((ix+iy)&1)==0; const float across=over?u:v, along=over?v:u; return std::sqrt(std::max(0.f,.25f-across*across))*(1.f-.9f*along*along)*(.8f+.4f*hash2(over?ix:-1,over?-1:iy,2)); }
    case Grain::Twill: { const float n=16, t=x*n+y*n*.5f; const float f=t-std::floor(t)-.5f; const float thread=std::fabs(std::sin(y*n*2*kPi)); return std::sqrt(std::max(0.f,.25f-f*f))*(.75f+.25f*thread)*(.75f+.5f*hash2((int)(x*n),(int)(y*n),4)); }
    case Grain::Knit: { const float n=8; const float cx=x*n-std::floor(x*n)-.5f, k=(cx<0?-1.f:1.f), v=y*n*1.f+std::fabs(cx)*1.1f; const float f=v-std::floor(v)-.5f, w=std::fabs(cx)-.25f; return std::sqrt(std::max(0.f,1.f-16.f*w*w))*(.35f+.65f*std::sqrt(std::max(0.f,1.f-4*f*f)))*.7f+.12f*std::sin((v*3+k*x*n)*tau)+.10f*hash2((int)(x*128),(int)(y*128),8); }
    case Grain::Leather: { cells(x,y,9,21,a,b,id); const float crease=std::min(1.f,(b-a)*4.f); float c,d,e; cells(x,y,23,31,c,d,e); return crease*(.75f+.25f*id)+.22f*std::min(1.f,(d-c)*3.f); }
    default: return 0; } }
Image grainImage(Grain g,uint32_t n){
  Image im; im.width=im.height=n; im.pixels.assign((size_t)n*n*4,255); std::vector<float> h((size_t)n*n); 
  for(uint32_t y=0;y<n;y++) for(uint32_t x=0;x<n;x++) h[(size_t)y*n+x]=grainHeight(g,(x+.5f)/n,(y+.5f)/n);
  const float k=(g==Grain::Pores?.9f:g==Grain::Leather?1.1f:1.5f)*n/128.f;
  for(uint32_t y=0;y<n;y++) for(uint32_t x=0;x<n;x++){ const auto H=[&](uint32_t a,uint32_t b){ return h[(size_t)(b%n)*n+a%n]; }; const float dx=(H(x+1,y)-H(x+n-1,y))*k, dy=(H(x,y+1)-H(x,y+n-1))*k, l=1.f/std::sqrt(dx*dx+dy*dy+1.f);
    uint8_t* p=&im.pixels[((size_t)y*n+x)*4]; const auto q=[](float v){ return (uint8_t)std::lround(std::clamp(v*.5f+.5f,0.f,1.f)*255.f); }; p[0]=q(-dx*l); p[1]=q(dy*l); p[2]=q(l); }      // +Y up, v runs downwards
  return im; }
bool bindGrain(MaterialLibrary& L,MaterialHandle h,Grain g){
  if(!L.alive(h)) return false; if(g==Grain::None) return L.clearTexture(h,TextureSlot::Emissive);
  static const char* names[]={"","pores","weave","twill","knit","leather"}; const std::string key=std::string("grain:")+names[(int)g]; TextureManager& T=L.textures();
  TextureId t=T.find(key,TextureUsage::Normal); if(!t.valid()) t=T.create(key,grainImage(g),TextureUsage::Normal); else T.addRef(t); if(!t.valid()) return false;
  const bool ok=L.setTexture(h,TextureSlot::Emissive,t); T.release(t); return ok; }
bool applyMaterialPreset(MaterialLibrary& L,MaterialHandle h,std::string_view id){
  const MaterialPreset* p=findMaterialPreset(id); if(!p||!L.alive(h)) return false; const MaterialKind* k=findMaterialKind(p->kind);
  L.setSwitches(h,(L.switches(h)&~kPersonSwitches)|k->switches); L.setScalar(h,"Roughness",p->roughness); L.setScalar(h,"Metallic",p->metallic); L.setScalar(h,"Specular",p->specular);
  L.setScalar(h,"Detail",p->detail); L.setScalar(h,"Sheen",p->sheen); L.setScalar(h,"Aniso",p->aniso); L.setScalar(h,"Soft",p->soft); if(p->tint) L.setColorSRGB(h,"BaseColor",p->color[0],p->color[1],p->color[2]);
  if(k->switches) L.setScalar(h,"EmissiveIntensity",0.f); if(k->switches==kSwitchHair) L.setColorSRGB(h,"EmissiveColor",.54f,.47f,.53f);      // hair keeps the tint of its roots there; nothing shines
  if(k->switches==kSwitchPaint){ if(p->aniso>=1.f) L.setColorSRGB(h,"EmissiveColor",.05f,.72f,.70f); else L.setColorSRGB(h,"EmissiveColor",.95f,.62f,.78f); }      // the colour at a slant
  bindGrain(L,h,p->grain); return true; }
uint32_t materialKindSwitches(std::string_view id){ const MaterialKind* k=id.empty()?nullptr:findMaterialKind(id); return k?k->switches:0u; }
bool bindKindGrain(MaterialLibrary& L,MaterialHandle h,std::string_view kind,std::string_view preset){ const MaterialKind* k=kind.empty()?nullptr:findMaterialKind(kind); if(!k) return false; const MaterialPreset* p=findMaterialPreset(preset); const Grain g=p&&kind==p->kind?p->grain:k->grain; return g!=Grain::None&&(bindGrain(L,h,g),true); }
const char* characterPreset(std::string_view n){ return n=="calle_ojos"?"ojos_naturales":n.rfind("calle_piel",0)==0||n=="calle_cabeza"?"piel_natural":n=="calle_vestido"?"algodon":n.rfind("pelo",0)==0?"pelo_natural":nullptr; }
bool applyCharacterMaterial(MaterialLibrary& L,MaterialHandle h,std::string_view n){
  if(n.rfind("toon",0)==0){ L.setSwitches(h,(L.switches(h)&~kPersonSwitches)|kSwitchCharacter|kSwitchToon|kSwitchPackedORM); L.setScalar(h,"Roughness",.8f); return true; }      // drawn, not photographed
  const char* p=characterPreset(n);
  if(n.rfind("calle_piel",0)==0){ applyMaterialPreset(L,h,p); L.setScalar(h,"Soft",.53f); L.setScalar(h,"Detail",.2f); return true; }      // the body has 1.5 m to the UV unit, the head 0.55
  if(n=="calle_vestido"){ applyMaterialPreset(L,h,p); L.setScalar(h,"Detail",.80f); L.setScalar(h,"Sheen",.14f); return true; }      // matt cloth whose weave shows from close by; roughness (.85 white, .65 elastic) comes in its picture
  if(n.rfind("pelo",0)==0){ applyMaterialPreset(L,h,p); L.setScalar(h,"Detail",.72f); L.setScalar(h,"Sheen",.55f); L.setScalar(h,"Soft",.80f); return true; }
  if(p) return applyMaterialPreset(L,h,p);
  L.setSwitches(h,(L.switches(h)&~kPersonSwitches)|kSwitchCharacter); return false; }

// ------------------------------------------------------------------------------------------------ pictures for menus: the same ideas as the shaders, on a ball, in plain C++
Image materialChip(const MaterialPreset& p,uint32_t n){
  Image im; im.width=im.height=n; im.pixels.assign((size_t)n*n*4,0); const Vec3 L=normalize(Vec3{-.5f,.65f,.6f}), V{0,0,1}; const auto lin=[](float c){ return std::pow(c,2.2f); };
  const Vec3 base{lin(p.chip[0]),lin(p.chip[1]),lin(p.chip[2])}; const std::string_view kind=p.kind; const bool eye=kind=="eye", metal=kind=="metal", hair=kind=="hair", skin=kind=="skin"; const Image g=p.grain==Grain::None?Image{}:grainImage(p.grain);
  for(uint32_t j=0;j<n;j++) for(uint32_t i=0;i<n;i++){ Vec3 sum{}; float cover=0;
    for(int s=0;s<4;s++){ const float x=((i+.25f+.5f*(s&1))/n*2-1)*1.04f, y=(1-(j+.25f+.5f*(s>>1))/n*2)*1.04f, r2=x*x+y*y; if(r2>=1) continue; cover+=.25f; Vec3 N{x,y,std::sqrt(1-r2)}; Vec3 c=base;
      if(!g.empty()){ const float sc=p.grain==Grain::Pores?1.4f:1.7f; const uint32_t u=(uint32_t)((std::asin(x)*sc+8)*g.width)%g.width, v=(uint32_t)((-std::asin(y)*sc+8)*g.height)%g.height; const uint8_t* q=&g.pixels[((size_t)v*g.width+u)*4]; const float k=p.detail*(skin?.35f:.75f); N=normalize(N+Vec3{(q[0]/127.5f-1)*k,(q[1]/127.5f-1)*k,0}); }
      float gloss=p.roughness*(p.kind==std::string_view("skin")?.6f:metal?1.f:.95f);
      if(eye){ const float d=std::sqrt(r2), pupil=.12f+.30f*p.aniso; const float a=std::atan2(y,x), f=.75f+.25f*std::sin(a*23+2*std::sin(a*7)); c=d<pupil?Vec3{.003f,.003f,.004f}:d<.66f?base*(f*(1.5f-1.2f*(d-pupil))):d<.72f?base*.15f:Vec3{.62f,.55f,.53f}; gloss=.12f+.3f*(1-p.sheen); }
      const float nl=std::max(0.f,dot(N,L)), nv=std::max(0.f,N.z), fr=std::pow(1-nv,4.f); const Vec3 H=normalize(L+V); const float nh=std::max(0.f,dot(N,H)), a=std::max(gloss*gloss,.012f), d=nh*nh*(a*a-1)+1, ggx=std::min(a*a/(kPi*d*d)*.25f,14.f);
      const Vec3 R=N*(2*N.z)-V; const float sky=R.y>0?.55f+.45f*R.y:.10f+.25f*std::max(0.f,1+R.y*3); const float dark=skin||eye||hair||metal?1.f:1.f-std::clamp((p.sheen-.6f)*2,0.f,1.f)*.75f*nv; const float wrap=skin?std::max(0.f,(dot(N,L)+.3f)/1.3f):nl;
      Vec3 o=metal?Vec3{}:c*(1.15f*wrap+.32f+.12f*N.y)*dark; const Vec3 f0=metal?c:Vec3{.08f*p.specular,.08f*p.specular,.08f*p.specular};
      const float mirror=(1-gloss)*(1-gloss); o=o+f0*(ggx*nl*3.f); if(metal) o=o+c*(sky*(.35f+.75f*mirror)+.35f*nl); else o=o+Vec3{1,1,1}*(sky*(f0.x+.6f*fr*mirror)*(.3f+mirror));
      if(!skin&&!eye&&!hair&&!metal) o=o+(c*.7f+Vec3{.10f,.10f,.10f})*(p.sheen*std::pow(1-nv,2.f)*1.6f);
      if(p.aniso>0&&kind=="silk"){ const float th=H.x-N.x*nh; o=o+(c*.6f+Vec3{.12f,.12f,.12f})*(p.aniso*nl*std::pow(std::max(0.f,1-th*th*3),40.f)*1.3f); }
      if(hair){ const float b=N.y-.45f+.05f*std::sin(x*60); o=o*(.8f+.2f*std::sin(x*47+3*std::sin(x*13)))+(c*.7f+Vec3{.06f,.05f,.05f})*(std::exp(-b*b*30)*(.5f+1.2f*p.sheen)); }
      if(skin) o=o+Vec3{1,.97f,.93f}*(p.sheen*.9f*std::pow(nh,38.f)); if(eye){ const float hx=x+.24f, hy=y-.30f; if(hx*hx+hy*hy<.018f) o=o+Vec3{1,1,1}*(.25f+.9f*p.sheen); }
      sum=sum+o*.25f; }
    uint8_t* q=&im.pixels[((size_t)j*n+i)*4]; if(cover<=0) continue; const float k=1.f/cover; const auto out=[&](float v){ v*=k; v=v/(1+v*.35f); return (uint8_t)std::lround(std::pow(std::clamp(v,0.f,1.f),1/2.2f)*255.f); }; q[0]=out(sum.x); q[1]=out(sum.y); q[2]=out(sum.z); q[3]=(uint8_t)std::lround(cover*255.f); }
  return im; }
}
