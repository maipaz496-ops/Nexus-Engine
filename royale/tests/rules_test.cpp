// The rules in C# through the same bridge the game uses:  rules_test <library> <empty folder>. Runs on Linux, Windows and an Android emulator.
#include "../src/rules.h"
#include <chrono>
#include <cstdio>
#include <fstream>
using namespace royale;
static int bad=0; static void want(bool ok,const char* what){ std::printf("%s  %s\n",ok?"ok ":"BAD",what); bad+=!ok; }
int main(int c,char** v){
  if(c<3) return 2; std::string err, t; Rules r; const auto log=[](const char* s){ std::printf("  | %s\n",s); }; if(!r.open(v[1],v[2],log,err)){ std::printf("%s\n",err.c_str()); return 1; }
  const auto at=[&](float x,float y,float z,RulesIn in={}){ in.dt=in.dt>0?in.dt:.033f; in.x=x; in.y=y; in.z=z; return r.step(in,t); }; const auto says=[&](const char* s){ return t.find(s)!=t.npos; };
  RulesOut o=at(0,0,26); want(o.maxSpeed==3.6f&&o.jumpSpeed==4.6f&&o.alive&&o.health==100,"standing: runs at 3.6 and jumps"); want(says("goal|1/7")&&o.hasMark,"first mark");
  want(at(0,0,26,{.wantsSprint=1}).maxSpeed==5.6f,"sprint"); want(at(0,0,26,{.stance=Stance::Crouch}).maxSpeed==1.9f,"crouched"); want(at(0,0,26,{.wantsSprint=1,.stance=Stance::Prone}).maxSpeed==.75f,"prone: no sprint");
  for(int i=0;i<300;i++) o=at(0,0,26,{.speed=5.6f,.wantsSprint=1}); want(o.maxSpeed==3.6f&&!o.canSprint,"out of breath after about 9 s"); for(int i=0;i<90;i++) o=at(0,0,26); want(o.canSprint,"breath comes back");
  o=at(0,0,26,{.landed=7}); want(o.health==100,"a jump does not hurt"); o=at(0,0,26,{.landed=11}); want(o.health<95&&o.health>50&&says("note|Ca"),"a 6 m fall hurts"); o=at(0,0,26,{.landed=20}); want(!o.alive&&o.maxSpeed==0&&says("big|"),"a 20 m fall kills");
  int back=0; for(int i=0;i<90;i++){ o=at(0,0,26); back+=o.respawn; if(o.respawn) want(o.spawnZ==26.f,"comes back at the start"); } want(back==1&&o.alive&&o.health==100,"one respawn, healed");
  const float M[7][3]={{0,0,14},{0,0,-4},{-14,1.2f,-10},{-14,0,-24},{0,0,-30},{14,0,-30},{17,3.3f,-9}}; o=at(0,0,-30); want(o.checkpoint==0,"marks only count in order"); for(auto& m:M) o=at(m[0],m[1],m[2]); want(o.checkpoint==7&&!o.hasMark&&says("rd"),"course done, record"); 
  o=at(0,0,0,{.restart=1}); want(o.respawn&&o.checkpoint==0,"restart"); const auto t0=std::chrono::steady_clock::now(); for(int i=0;i<100000;i++) at(0,0,20); std::printf("%.2f us per picture\n",std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t0).count()/1e5);
  r.close(); want((bool)std::ifstream(std::string(v[2])+"/training.txt"),"record saved"); std::printf("%d bad\n",bad); return bad; }
