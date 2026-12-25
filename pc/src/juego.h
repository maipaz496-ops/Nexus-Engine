#pragma once
// The bridge to the game's rules, which are written in C# 14 (folder juego/) and compiled to a native library: juego.dll on Windows.
// The engine asks for one step per picture; the rules answer with the text to show and may call back to the engine.
#include <cstdint>
#include <functional>
#include <string>
namespace nx2 {
struct Entrada { float dt=0,x=0,y=0,z=0,yaw=0,hour=22; int32_t use=0; };   // use: 1 buy, 2 next
                      // must match Motor.cs
struct Funciones { int32_t version, size; void (*log)(const char*); void (*hour)(float); void (*rain)(float); };
class Juego {
public:
  static constexpr int32_t kVersion=1;
  bool open(const std::string& lib,const std::string& folder,const Funciones& f,std::string& err); std::string step(const Entrada& e); void close(); bool on()const{ return step_!=nullptr; } ~Juego(){ close(); }
private:
  void* lib_=nullptr; int32_t (*step_)(const Entrada*,char*,int32_t)=nullptr; void (*end_)()=nullptr;
};
}
