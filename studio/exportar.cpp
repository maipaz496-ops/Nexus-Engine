#include "exportar.h"
#include "assets/Image.h"
#include "core/Json.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <sstream>
#include <vector>
namespace fs=std::filesystem;
namespace ragon {
using namespace nx; using Bytes=std::vector<uint8_t>;
namespace {
struct Crc { uint32_t t[256]; Crc(){ for(uint32_t i=0;i<256;i++){ uint32_t c=i; for(int k=0;k<8;k++) c=c&1?0xEDB88320u^(c>>1):c>>1; t[i]=c; } } uint32_t operator()(const uint8_t* p,size_t n,uint32_t c=0)const{ c=~c; for(size_t i=0;i<n;i++) c=t[(c^p[i])&255]^(c>>8); return ~c; } } const crc;
uint32_t r16(const uint8_t* p){ return (uint32_t)p[0]|(uint32_t)p[1]<<8; } uint32_t r32(const uint8_t* p){ return r16(p)|r16(p+2)<<16; }
void w16(Bytes& b,uint32_t v){ b.push_back((uint8_t)v); b.push_back((uint8_t)(v>>8)); } void w32(Bytes& b,uint32_t v){ w16(b,v&0xFFFF); w16(b,v>>16); } void be32(Bytes& b,uint32_t v){ for(int i=3;i>=0;i--) b.push_back((uint8_t)(v>>(8*i))); }
bool read(const std::string& path,Bytes& out){ std::ifstream f(fs::path(path),std::ios::binary|std::ios::ate); if(!f) return false; out.resize((size_t)f.tellg()); f.seekg(0); f.read((char*)out.data(),(std::streamsize)out.size()); return (bool)f; }
struct Entry { std::string name; uint32_t method=0, crc=0, packed=0, size=0, at=0; };
struct ZipIn { Bytes b; std::vector<Entry> list; bool open(const std::string& path){
  if(!read(path,b)||b.size()<22) return false; size_t e=b.size()-22; while(e>0&&r32(&b[e])!=0x06054b50) e--; if(r32(&b[e])!=0x06054b50) return false; size_t p=r32(&b[e+16]); const uint32_t n=r16(&b[e+10]);
  for(uint32_t i=0;i<n;i++){ if(p+46>b.size()||r32(&b[p])!=0x02014b50) return false; Entry q; q.method=r16(&b[p+10]); q.crc=r32(&b[p+16]); q.packed=r32(&b[p+20]); q.size=r32(&b[p+24]); const uint32_t nl=r16(&b[p+28]), xl=r16(&b[p+30]), cl=r16(&b[p+32]), at=r32(&b[p+42]); if(p+46+nl>b.size()||(size_t)at+30>b.size()) return false; q.name.assign((const char*)&b[p+46],nl); q.at=at+30+r16(&b[at+26])+r16(&b[at+28]); if((size_t)q.at+q.packed>b.size()) return false; list.push_back(q); p+=46+nl+xl+cl; } return true; } };
struct ZipOut { std::ofstream f; Bytes dir; uint32_t at=0, n=0; bool big=false;
  void add(const std::string& name,const uint8_t* d,uint32_t packed,uint32_t size,uint32_t c,uint32_t method,bool run=false){
    if((uint64_t)at+packed+name.size()+30>0xF0000000ull||n>=65000){ big=true; return; } Bytes h; w32(h,0x04034b50); w16(h,method?20:10); w16(h,0x0800); w16(h,method); w16(h,0); w16(h,0x5A21); w32(h,c); w32(h,packed); w32(h,size); w16(h,(uint32_t)name.size()); w16(h,0); h.insert(h.end(),name.begin(),name.end()); f.write((const char*)h.data(),(std::streamsize)h.size()); if(packed) f.write((const char*)d,packed);
    w32(dir,0x02014b50); w16(dir,3<<8|20); w16(dir,method?20:10); w16(dir,0x0800); w16(dir,method); w16(dir,0); w16(dir,0x5A21); w32(dir,c); w32(dir,packed); w32(dir,size); w16(dir,(uint32_t)name.size()); w16(dir,0); w16(dir,0); w16(dir,0); w16(dir,0); w32(dir,(0100000u|(run?0755u:0644u))<<16); w32(dir,at); dir.insert(dir.end(),name.begin(),name.end()); at+=(uint32_t)h.size()+packed; n++; }
  void add(const std::string& name,const Bytes& d,bool run=false){ if(d.size()>0xF0000000ull){ big=true; return; } add(name,d.data(),(uint32_t)d.size(),(uint32_t)d.size(),crc(d.data(),d.size()),0,run); }
  bool close(){ const uint32_t from=at; f.write((const char*)dir.data(),(std::streamsize)dir.size()); Bytes e; w32(e,0x06054b50); w16(e,0); w16(e,0); w16(e,n); w16(e,n); w32(e,(uint32_t)dir.size()); w32(e,from); w16(e,0); f.write((const char*)e.data(),(std::streamsize)e.size()); f.close(); return !f.fail()&&!big; } };
// ---- pictures
struct Square { int n=0; std::vector<float> c; };      // rgb, 0..1
Square square(const Image& m){ Square s; s.n=(int)std::min(m.width,m.height); const uint32_t x0=(m.width-(uint32_t)s.n)/2, y0=(m.height-(uint32_t)s.n)/2; s.c.resize((size_t)s.n*s.n*3); for(int y=0;y<s.n;y++) for(int x=0;x<s.n;x++){ const uint8_t* p=&m.pixels[((size_t)(y0+y)*m.width+x0+x)*4]; const float a=p[3]/255.f; for(int k=0;k<3;k++) s.c[((size_t)y*s.n+x)*3+k]=p[k]/255.f*a+(1-a)*.08f; } return s; }      // an icon may not be see-through
Bytes sized(const Square& s,int n){      // the average of what falls under each new pixel (or between the old ones when it grows)
  Bytes o((size_t)n*n*3); const float k=(float)s.n/n; for(int y=0;y<n;y++) for(int x=0;x<n;x++){ float r[3]={}, w=0; if(k<=1){ const float fx=std::clamp((x+.5f)*k-.5f,0.f,(float)s.n-1), fy=std::clamp((y+.5f)*k-.5f,0.f,(float)s.n-1); const int ix=(int)fx, iy=(int)fy; for(int j=0;j<2;j++) for(int i=0;i<2;i++){ const float v=(i?fx-ix:1-fx+ix)*(j?fy-iy:1-fy+iy); const float* p=&s.c[((size_t)std::min(s.n-1,iy+j)*s.n+std::min(s.n-1,ix+i))*3]; for(int c=0;c<3;c++) r[c]+=p[c]*v; } w=1; }
      else for(int j=(int)(y*k);j<std::min(s.n,(int)std::ceil((y+1)*k));j++) for(int i=(int)(x*k);i<std::min(s.n,(int)std::ceil((x+1)*k));i++){ const float v=(std::min((float)i+1,(x+1)*k)-std::max((float)i,x*k))*(std::min((float)j+1,(y+1)*k)-std::max((float)j,y*k)); const float* p=&s.c[((size_t)j*s.n+i)*3]; for(int c=0;c<3;c++) r[c]+=p[c]*v; w+=v; }
      for(int c=0;c<3;c++) o[((size_t)y*n+x)*3+c]=(uint8_t)std::lround(std::clamp(r[c]/std::max(w,1e-6f),0.f,1.f)*255); } return o; }
Bytes png(const Bytes& rgb,int n){
  Bytes raw; for(int y=0;y<n;y++){ raw.push_back(0); raw.insert(raw.end(),rgb.begin()+(size_t)y*n*3,rgb.begin()+(size_t)(y+1)*n*3); } Bytes z{0x78,1}; for(size_t i=0;i<raw.size();){ const size_t k=std::min<size_t>(65535,raw.size()-i); z.push_back(i+k==raw.size()); w16(z,(uint32_t)k); w16(z,~(uint32_t)k&0xFFFF); z.insert(z.end(),raw.begin()+i,raw.begin()+i+k); i+=k; } uint32_t a=1,b=0; for(uint8_t v:raw){ a=(a+v)%65521; b=(b+a)%65521; } be32(z,b<<16|a);
  Bytes o{137,80,78,71,13,10,26,10}; const auto chunk=[&](const char* t,const Bytes& d){ be32(o,(uint32_t)d.size()); const size_t s=o.size(); o.insert(o.end(),t,t+4); o.insert(o.end(),d.begin(),d.end()); be32(o,crc(&o[s],o.size()-s)); }; Bytes h; be32(h,(uint32_t)n); be32(h,(uint32_t)n); for(uint8_t v:{8,2,0,0,0}) h.push_back(v); chunk("IHDR",h); chunk("IDAT",z); chunk("IEND",{}); return o; }
void paintExe(Bytes& e,const Square& s){      // the icons inside the .exe are plain pictures of fixed sizes: the new one is written over them
  const auto s16=[&](size_t p){ return r16(&e[p]); }; for(int n:{16,24,32,48,64,128,256}){ const Bytes px=sized(s,n); for(size_t p=0;p+40+(size_t)n*n*4<e.size();p+=4) if(r32(&e[p])==40&&r32(&e[p+4])==(uint32_t)n&&r32(&e[p+8])==(uint32_t)n*2&&s16(p+12)==1&&s16(p+14)==32&&r32(&e[p+16])==0) for(int y=0;y<n;y++) for(int x=0;x<n;x++){ uint8_t* q=&e[p+40+((size_t)(n-1-y)*n+x)*4]; const uint8_t* c=&px[((size_t)y*n+x)*3]; q[0]=c[2]; q[1]=c[1]; q[2]=c[0]; } } }      // the shape (how see-through) stays: round corners
std::string xml(const std::string& s){ std::string o; for(char c:s) switch(c){ case '&': o+="&amp;"; break; case '<': o+="&lt;"; break; case '>': o+="&gt;"; break; case '"': o+="&quot;"; break; default: o+=c; } return o; }
void swap(std::string& s,const std::string& a,const std::string& b){ for(size_t i=0;(i=s.find(a,i))!=std::string::npos;i+=b.size()) s.replace(i,a.size(),b); }
}
std::string gameSlug(const std::string& n){      // the letters with accents lose them, the rest goes
  static const std::pair<const char*,const char*> k[]={{"á","a"},{"é","e"},{"í","i"},{"ó","o"},{"ú","u"},{"ü","u"},{"ñ","n"},{"Á","A"},{"É","E"},{"Í","I"},{"Ó","O"},{"Ú","U"},{"Ü","U"},{"Ñ","N"}}; std::string s=n, o; for(auto& q:k) swap(s,q.first,q.second); for(char c:s) if((unsigned char)c<0x80&&std::isalnum((unsigned char)c)) o+=c; return o.empty()?"Juego":o; }
bool gameInside(const std::string& assets,GameInfo& g){ Bytes b; if(!read(assets+"/juego/juego.json",b)) return false; Json j; if(!Json::parse(std::string(b.begin(),b.end()),j)) return false; g.folder=assets+"/juego"; g.name=j["name"].asString("Juego"); g.scene=j["scene"].asString(); return true; }
bool exportGame(const ExportJob& j,std::string& file,std::string& err,std::atomic<int>* percent){
  const auto fail=[&](const std::string& m){ err=m; return false; }; const auto at=[&](int p){ if(percent) *percent=p; }; at(1); std::error_code ec; ZipIn in; if(!in.open(j.templates+(j.phone?"/iphone.zip":"/windows.zip"))) return fail(j.phone?"Falta la plantilla de iPhone en esta copia de RAGON.":"Falta la plantilla de Windows en esta copia de RAGON.");
  Square icon; { Image m; Bytes b; const auto load=[&](const std::string& p){ return read(p,b)&&decodeImage(b.data(),b.size(),m)&&m.width&&m.height; }; if(!j.icon.empty()&&!load(j.project+"/"+j.icon)) return fail("No se pudo leer el ícono: "+j.icon); if(j.icon.empty()&&!load(j.templates+"/juego.png")) return fail("Falta el ícono de base."); icon=square(m); } at(6);
  struct File { std::string from, to; uint64_t size; }; std::vector<File> files; uint64_t total=0; const fs::path root=fs::path(j.project); for(fs::recursive_directory_iterator it(root,ec),end;!ec&&it!=end;it.increment(ec)){ const std::string name=it->path().filename().string(); if(!name.empty()&&name[0]=='.'){ if(it->is_directory(ec)) it.disable_recursion_pending(); continue; } if(!it->is_regular_file(ec)) continue; const std::string rel=it->path().lexically_relative(root).generic_string(); if(rel=="juego.json"||rel=="exportar.json") continue; if(rel=="exportar.json"||rel.size()>4&&rel.substr(rel.size()-4)==".tmp") continue; const uint64_t z=it->file_size(ec); files.push_back({it->path().string(),rel,z}); total+=z; } if(ec) return fail("No se pudo leer el proyecto: "+ec.message());
  std::string shown; for(char c:j.name) if(!std::strchr("/\\:*?\"<>|",c)&&(unsigned char)c>=32) shown+=c; while(!shown.empty()&&(shown.back()==' '||shown.back()=='.')) shown.pop_back(); if(shown.empty()) return fail("El juego necesita un nombre."); fs::create_directories(fs::path(j.out),ec); file=j.out+"/"+gameSlug(shown)+(j.phone?".ipa":"-Windows.zip"); const std::string temp=file+".tmp"; ZipOut o; o.f.open(fs::path(temp),std::ios::binary|std::ios::trunc); if(!o.f) return fail("No se pudo escribir en "+j.out);
  const std::string base=j.phone?"Payload/"+gameSlug(shown)+".app/":shown+"/";
  for(const Entry& e:in.list){ if(e.name.rfind("App/",0)||e.name.back()=='/') continue; std::string n=e.name.substr(4); const uint8_t* d=&in.b[e.at]; const bool stored=e.method==0;
    if(n=="Info.plist"&&stored){ std::string s((const char*)d,e.size); swap(s,"@NOMBRE@",xml(shown)); swap(s,"@ID@",xml(j.id)); swap(s,"@VERSION@",xml(j.version)); o.add(base+n,Bytes(s.begin(),s.end())); }
    else if(n=="juego.exe"&&stored){ Bytes x(d,d+e.size); paintExe(x,icon); o.add(base+shown+".exe",x,true); }
    else o.add(base+n,d,e.packed,e.size,e.crc,e.method,n=="Juego"); }
  if(j.phone) for(auto& k:std::initializer_list<std::pair<const char*,int>>{{"icono60x60@2x.png",120},{"icono60x60@3x.png",180},{"icono76x76@2x~ipad.png",152},{"icono83.5x83.5@2x~ipad.png",167},{"icono40x40@2x.png",80},{"icono40x40@3x.png",120},{"icono29x29@2x.png",58},{"icono29x29@3x.png",87}}) o.add(base+k.first,png(sized(icon,k.second),k.second)); at(20);
  { Json g=Json::object(); g.set("name",shown); g.set("scene",j.scene); g.set("version",j.version); const std::string s=g.dump(); o.add(base+"datos/juego/juego.json",Bytes(s.begin(),s.end())); } uint64_t done=0; for(const File& f:files){ Bytes b; if(!read(f.from,b)){ o.f.close(); fs::remove(fs::path(temp),ec); return fail("No se pudo leer "+f.to); } o.add(base+"datos/juego/"+f.to,b); done+=f.size; at(20+(int)(78*done/std::max<uint64_t>(1,total))); if(o.big||!o.f) break; }
  const bool ok=o.close(); if(!ok){ fs::remove(fs::path(temp),ec); return fail(o.big?"El juego pasa los 4 GB: todavía no se puede exportar tan grande.":"No hay lugar para guardar el juego."); } fs::remove(fs::path(file),ec); fs::rename(fs::path(temp),fs::path(file),ec); if(ec) return fail(ec.message()); at(100); return true; }
}
