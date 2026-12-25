#include "juego.h"
#include <array>
#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
namespace nx2 {
namespace {
#ifdef _WIN32
void* load(const std::string& p){ return (void*)LoadLibraryA(p.c_str()); } void* get(void* l,const char* n){ return (void*)GetProcAddress((HMODULE)l,n); } std::string why(){ return "codigo "+std::to_string(GetLastError()); }
#else
void* load(const std::string& p){ return dlopen(p.c_str(),RTLD_NOW); } void* get(void* l,const char* n){ return dlsym(l,n); } std::string why(){ const char* e=dlerror(); return e?e:""; }
#endif
}
bool Juego::open(const std::string& lib,const std::string& folder,const Funciones& f,std::string& err){
  lib_=load(lib); if(!lib_){ err="No pude abrir "+lib+" ("+why()+")"; return false; } const auto begin=(int32_t(*)(const Funciones*,const char*))get(lib_,"juego_iniciar"); step_=(int32_t(*)(const Entrada*,char*,int32_t))get(lib_,"juego_paso"); end_=(void(*)())get(lib_,"juego_cerrar"); if(!begin||!step_||!end_){ err=lib+" no es de este motor"; step_=nullptr; return false; }
  if(const int32_t v=begin(&f,folder.c_str()); v!=kVersion){ err=lib+" es de otra version ("+std::to_string(v)+")"; step_=nullptr; return false; } return true; }
std::string Juego::step(const Entrada& e){ if(!step_) return {}; std::array<char,4096> b; const int32_t n=step_(&e,b.data(),(int32_t)b.size()); return n>0?std::string(b.data(),(size_t)n):std::string(); }
void Juego::close(){ if(step_&&end_) end_(); step_=nullptr; end_=nullptr; }        // a .NET library stays loaded until the program ends
}
