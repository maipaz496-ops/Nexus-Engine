// Test of the rules in C# through the same bridge the game uses:  prueba_juego <library> <empty folder>
#include "../src/juego.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
using namespace nx2;
int main(int c,char** v){
  if(c<3) return 2; int bad=0; std::string err; Juego g; const Funciones f{Juego::kVersion,sizeof(Funciones),[](const char* s){ std::printf("  | %s\n",s); },[](float){},[](float){}};
  if(!g.open(v[1],v[2],f,err)){ std::printf("%s\n",err.c_str()); return 1; }
  const auto at=[&](float x,float z,int use=0){ return g.step({.dt=.016f,.x=x,.y=1.7f,.z=z,.use=use}); }; const auto want=[&](const std::string& s,const char* t){ const bool ok=s.find(t)!=s.npos; std::printf("%s  %s\n",ok?"bien":"MAL ",t); if(!ok){ bad++; std::printf("----\n%s\n----\n",s.c_str()); } };
  want(at(.9f,7.5f),"Ƀ 500"); want(at(.9f,7.5f),"barra de ramen"); want(at(-4.2f,-2.6f),"Ramen picante"); want(at(-4.2f,-2.6f,1),"Ƀ 455"); want(at(0,-12),"café en Órbita"); want(at(6.5f,-3.4f),"Café en lata"); at(6.5f,-3.4f,2); want(at(6.5f,-3.4f),"Pila de mano"); at(6.5f,-3.4f,2); want(at(6.5f,-3.4f,1),"Ƀ 443"); want(at(0,-20),"auto violeta"); want(at(-1.35f,-25.5f),"Misión cumplida"); want(at(-1.35f,-25.5f),"Ƀ 743");
  for(int i=0;i<14;i++) at(6.5f,-3.4f,i?1:2); want(at(6.5f,-3.4f),"No te alcanza"); want(at(6.5f,-3.4f),"Ƀ 23");
  const auto t=std::chrono::steady_clock::now(); for(int i=0;i<100000;i++) at(6.5f,-3.4f); std::printf("%.2f microsegundos por cuadro\n",std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count()/1e5); g.close();
  Juego h; if(!h.open(v[1],v[2],f,err)) bad++; want(h.step({.x=0,.z=-12}),"Ƀ 23"); h.close(); if(FILE* q=std::fopen((std::string(v[2])+"/partida.json").c_str(),"w")){ std::fputs("{roto",q); std::fclose(q); } Juego k; if(!k.open(v[1],v[2],f,err)) bad++; want(k.step({.x=0,.z=-12}),"Ƀ 500"); return bad; }
