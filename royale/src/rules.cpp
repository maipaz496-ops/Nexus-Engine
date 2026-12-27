#include "rules.h"
#include <array>
#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
namespace royale {
namespace {
#ifdef _WIN32
void* load(const std::string& p){ return (void*)LoadLibraryA(p.c_str()); } void* get(void* l,const char* n){ return (void*)GetProcAddress((HMODULE)l,n); } std::string why(){ return "code "+std::to_string(GetLastError()); }
#else
void* load(const std::string& p){ return dlopen(p.c_str(),RTLD_NOW); } void* get(void* l,const char* n){ return dlsym(l,n); } std::string why(){ const char* e=dlerror(); return e?e:""; }
#endif
}
bool Rules::open(const std::string& library,const std::string& saveDir,Log log,std::string& err){
  void* l=load(library); if(!l){ err="rules: cannot open "+library+" ("+why()+")"; return false; }
  const auto begin=(int32_t(*)(int32_t,int32_t,int32_t,Log,const char*))get(l,"rules_begin"); const auto step=(decltype(step_))get(l,"rules_step"); end_=(decltype(end_))get(l,"rules_end"); hit_=(decltype(hit_))get(l,"rules_hit"); blast_=(decltype(blast_))get(l,"rules_blast"); things_=(decltype(things_))get(l,"rules_things"); places_=(decltype(places_))get(l,"rules_places"); targets_=(decltype(targets_))get(l,"rules_targets"); others_=(decltype(others_))get(l,"rules_others"); botHit_=(decltype(botHit_))get(l,"rules_bot_hit"); name_=(decltype(name_))get(l,"rules_name"); if(!begin||!step||!end_||!hit_||!blast_||!things_||!places_||!targets_||!others_||!botHit_){ err="rules: "+library+" is not a rules library"; return false; }
  if(const int32_t v=begin(kVersion,(int32_t)sizeof(RulesIn),(int32_t)sizeof(RulesOut),log,saveDir.c_str());v!=kVersion){ err="rules: "+library+" does not match this engine ("+std::to_string(v)+")"; return false; } step_=step; return true; }
RulesOut Rules::step(const RulesIn& in,std::string& text){ RulesOut o; text.clear(); if(!step_) return o; std::array<char,8192> b; if(const int32_t n=step_(&in,&o,b.data(),(int32_t)b.size());n>0) text.assign(b.data(),(size_t)n); return o; }
HitResult Rules::hit(int t,int zone,float d){ HitResult h; if(hit_) hit_(t,zone,d,&h); return h; }
HitResult Rules::blast(int t,float d){ HitResult h; if(blast_) blast_(t,d,&h); return h; }
void Rules::close(){ if(step_&&end_) end_(); step_=nullptr; }     // a .NET library stays in memory until the program ends
}
