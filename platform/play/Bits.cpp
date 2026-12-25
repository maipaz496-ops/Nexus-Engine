#include "Bits.h"
#include "City2.h"
#include "core/Json.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
namespace nx::play {
namespace { struct Sale { const char* name; int64_t price; }; const std::map<std::string,Sale> kSales={{"ramen",{"Ramen",200}},{"arcade",{"Ficha de juego",100}},{"ropa",{"Campera Trama 9",500}},{"farma",{"Bebida fr\u00eda",100}}}; }
std::string Bits::text(int64_t n){ std::string s=std::to_string(n<0?-n:n); for(int i=(int)s.size()-3;i>0;i-=3) s.insert((size_t)i,"."); return (n<0?"-":"")+s+" \u0243"; }
void Bits::say(const std::string& s){ event_=std::to_string(++events_)+":"+s; }
void Bits::store()const{ if(save_.empty()) return; const std::string t=save_+".tmp"; { std::ofstream o(t,std::ios::trunc); o<<"cyberbits 1 "<<have_<<"\n"; if(!o.flush()) return; } std::rename(t.c_str(),save_.c_str()); }   // written aside and swapped, so that a crash cannot leave half a file
void Bits::earn(int64_t n,const std::string& what){ if(n<=0) return; have_=std::min(kMost,have_+n); store(); say("+"+text(n)+(what.empty()?"":" \u00b7 "+what)); }
bool Bits::spend(int64_t n,const std::string& what){ if(n<0) return false; if(n>have_){ say("No te alcanza: "+what+" cuesta "+text(n)); return false; } have_-=n; store(); say(what+" \u00b7 -"+text(n)); return true; }
void Bits::create(City2& c,const std::string& layout,const std::string& save){
  city_=&c; save_=save; { std::ifstream in(save); std::string a; int v=0; int64_t n=0; if(in>>a>>v>>n&&a=="cyberbits"&&v==1&&n>=0) have_=std::min(n,kMost); }
  std::ifstream in(layout,std::ios::binary); const std::string t((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>()); Json L; std::string e; if(!Json::parse(t,L,&e)||!L["chips"].isArray()) return;
  for(const Json& q:L["chips"].items()) chips_.push_back({Vec3{q.at(0).asFloat(),q.at(1).asFloat()+.95f,q.at(2).asFloat()},(int64_t)q.at(3).asNumber()}); }
void Bits::update(float dt,Vec3 at,bool driving){
  t_+=dt; const float reach=driving?2.6f:1.25f;
  for(Chip& c:chips_){ if(c.wait>0.f){ c.wait-=dt; continue; } const float d=std::hypot(c.at.x-at.x,c.at.z-at.z);
    if(d<reach&&std::fabs(c.at.y-.95f-at.y)<2.f){ earn(c.worth); if(sound) sound("bits",.55f); if(c.e.valid()) city_->drop(c.e); c.e={}; c.wait=300.f; continue; }      // back after five minutes
    if(d<70.f){ if(!c.e.valid()) c.e=city_->spawn("CB"+std::to_string(c.worth>=500?2:c.worth>=200?1:0)); if(c.e.valid()) city_->move(c.e,c.at+Vec3{0,.10f*std::sin(t_*2.2f+c.at.x),0},t_*2.4f+c.at.z); } else if(d>80.f&&c.e.valid()){ city_->drop(c.e); c.e={}; } } }
int Bits::offer(Vec3 at)const{ if(!city_) return -1; const int k=city_->counterAt(at); return k>=0&&kSales.count(city_->shopName(k))?k:-1; }
bool Bits::buy(Vec3 at){ const int k=offer(at); if(k<0) return false; const Sale& s=kSales.at(city_->shopName(k)); const bool ok=spend(s.price,s.name); if(sound) sound(ok?"compra":"sin_bits",.6f); return true; }
}
