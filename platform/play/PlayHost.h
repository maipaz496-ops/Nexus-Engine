#pragma once
// Runs Nexus Park (Play mode, no editor UI) on any render device. Shared by the Android app (platform/android) and by the headless
// preview tool (tools/preview), so what is checked on the host is the code that runs on the phone.
#include "audio/AudioBackend.h"
#include "rhi/RHI.h"
#include <cstdint>
#include <memory>
#include <string>
#include <vector>
namespace nx::play {
enum class Quality:uint8_t { Low, Medium };
// In-game graphics options. Smooth: fewer pixels; Balanced: resolution follows the GPU; Sharp: always native; Full: complete shading (reflections, bloom), slow on small GPUs.
enum class Detail:uint8_t { Smooth, Balanced, Sharp, Full };
struct GraphicsOptions { Detail detail=Detail::Balanced; bool shadows=true; float sharpness=.7f; };
// The electric car. near: its driver can get in; gear: 'P', 'D' or 'R'.
struct CarState { bool near=false, driving=false, lights=false, inside=false, braking=false; float kmh=0, height=0; char gear='P'; int number=1; bool manual=false; };   // number: 1..6 while gear is 'D'
// The buildings. prompt: 0 nothing, 1 open the door, 2 close it, 3 call the lift, 4 it is coming, 5 buy at the counter, 6 talk to somebody; cabin: inside the lift, level 0..floors, floors+1 = roof terrace.
struct PlaceState { int prompt=0, floors=0, level=0, target=0; bool cabin=false, moving=false; };
struct HostDesc { std::string assetsRoot, projectDir; uint32_t width=720,height=1600; uint64_t deviceMemory=0; Quality quality=Quality::Low; bool backgroundLoading=true, fixedResolution=false; int economy=0; uint32_t samples=1 /* 4: smooth hair, leaves and edges where the GPU works in tiles (iPhone) */; float frameMs=33.3f;   /* economy 0 (strong phones) .. 3: where the governor starts; frameMs: what it defends */ };
class PlayHost {
public:
  PlayHost(); ~PlayHost();
  bool start(rhi::IRenderDevice& device,const HostDesc& desc,std::string* error);   // builds the park and enters Play mode
  void resize(uint32_t width,uint32_t height);
  void frame(float dt);
  void move(float x,float y); void look(float dx,float dy); void zoom(float factor); void jump(); void cycleCamera();
  void drive(float steer,float gas,float brake,bool handbrake); void carAction(); void carLights(); void carShift(int d); void carManual(); CarState car()const;   // carAction: get in / out; steer: right positive
  void use(); void goToFloor(int level); PlaceState place()const;                   // doors and lifts
  void film(bool on,float x=0,float y=0,float z=0,float yaw=0,float pitch=0,float fov=55);   // preview tool: a free camera for trailers and the intro (degrees)
  void placeCar(float x,float z,float yawDeg);     // preview tool
  void setGraphics(const GraphicsOptions& o);      // any time between frames; keeps sky, fog, water and memory state
  void setWeather(int k); int weather()const;      // 0 by itself, 1 clear, 2 clouds, 3 rain, 4 storm
  void answer(int option); std::string dialog()const, captions()const;          // conversations: see People.h
  void where(float out[8],std::vector<float>& dots)const;                       // minimap: x z heading(rad, 0 = -z, clockwise) driving, car x z, night, indoors; dots x z kind (0 person, 1 staff, 2 cyberbit)
  std::string people()const; std::string weatherReport()const;
  void setTimeOfDay(float hours); float timeOfDay()const; void teleport(float x,float y,float z);   // teleport: preview tool
  bool swimming()const; float feetY()const; float feetX()const; float feetZ()const;
  bool attachAudio(std::unique_ptr<audio::IAudioBackend> b); void setVolume(float v);
  void renderAudio(float* stereo,int frames);      // manual pump for the preview tool (no backend attached)
  std::string audioReport()const;
  void setEconomy(int level); int economy()const;  // the governor moves it by itself; the preview tool holds it
  std::string stats()const; std::string zones()const; std::string district()const;
  int64_t money()const; std::string moneyText()const, moneyEvent()const;           // cyberbits: balance, "1.200 \u0243", last movement as "<number>:<text>"     // letters of the loading zones in detail, the current one first
private:
  struct Impl; std::unique_ptr<Impl> i_;
};
}
