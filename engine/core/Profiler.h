#pragma once
// Stage 10 profiling: named CPU zones (thread-safe, lock-free on the hot path) aggregated per frame + frame statistics (average / minimum FPS, 1% low, percentiles, hitch detection).
// Zones cost two steady_clock reads when enabled and one relaxed atomic load when disabled. GPU time is NOT measured here: the platform device reports it (IRenderDevice::lastGpuFrameMs).
#include <atomic>
#include <chrono>
#include <cstdint>
#include <mutex>
#include <string>
#include <vector>
#if defined(__linux__)
#include <time.h>
#endif
#include "Json.h"
namespace nx {
// CPU time of the calling thread where the platform has it (waiting for the GPU or the screen does not count); wall clock elsewhere.
inline uint64_t cpuClockNs(){
#if defined(__linux__)
  timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t); return (uint64_t)t.tv_sec*1000000000ull+(uint64_t)t.tv_nsec;
#else
  return (uint64_t)std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct ZoneSample { std::string name; double ms=0, maxMs=0, avgMs=0; uint64_t calls=0; };
class Profiler {
public:
  static constexpr int kMaxZones=64;
  static Profiler& instance();
  int zone(const char* name);                                   // registers (or finds) a zone; call once per site (static local) — takes a mutex
  void setEnabled(bool on){ enabled_.store(on,std::memory_order_relaxed); }
  void setCpuClock(bool on){ cpu_.store(on,std::memory_order_relaxed); }       // zones measure CPU time of their thread instead of wall time
  uint64_t now()const{ return cpu_.load(std::memory_order_relaxed)?cpuClockNs():(uint64_t)std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
  bool enabled()const{ return enabled_.load(std::memory_order_relaxed); }
  void add(int zone,uint64_t ns){ if(zone<0||zone>=kMaxZones) return; Slot& s=slots_[zone]; s.ns.fetch_add(ns,std::memory_order_relaxed); s.calls.fetch_add(1,std::memory_order_relaxed);
    uint64_t m=s.maxNs.load(std::memory_order_relaxed); while(ns>m&&!s.maxNs.compare_exchange_weak(m,ns,std::memory_order_relaxed)){} }
  void endFrame();                                              // closes the frame: moves the accumulators into the last-frame snapshot and the smoothed averages (call once per frame, main thread)
  std::vector<ZoneSample> lastFrame()const;                     // zones of the previous frame (ms of CPU time summed over threads, calls, worst single call)
  Json toJson()const;
  void reset();                                                 // zero all accumulators (keeps zone names)
private:
  struct Slot { std::atomic<uint64_t> ns{0}, calls{0}, maxNs{0}; };
  Slot slots_[kMaxZones]; std::atomic<bool> enabled_{false}, cpu_{false};
  mutable std::mutex mu_; std::vector<std::string> names_; std::vector<ZoneSample> last_;
};
class ScopedZone {
public:
  explicit ScopedZone(int zone):zone_(zone),on_(Profiler::instance().enabled()){ if(on_) t0_=Profiler::instance().now(); }
  ~ScopedZone(){ if(on_) Profiler::instance().add(zone_,Profiler::instance().now()-t0_); }
  ScopedZone(const ScopedZone&)=delete; ScopedZone& operator=(const ScopedZone&)=delete;
private:
  int zone_; bool on_; uint64_t t0_=0;
};
// Sequential phases of one function: begin("a") ... begin("b") ... (end or destructor). Zone ids are cached by the caller through NX_PHASE.
class PhaseTimer {
public:
  PhaseTimer():on_(Profiler::instance().enabled()){}
  ~PhaseTimer(){ end(); }
  void begin(int zone){ if(!on_) return; end(); zone_=zone; t0_=Profiler::instance().now(); }
  void end(){ if(on_&&zone_>=0){ Profiler::instance().add(zone_,Profiler::instance().now()-t0_); zone_=-1; } }
  PhaseTimer(const PhaseTimer&)=delete; PhaseTimer& operator=(const PhaseTimer&)=delete;
private:
  bool on_; int zone_=-1; uint64_t t0_=0;
};
#define NX_PHASE(timer,name) do{ static const int nx_phase_id=::nx::Profiler::instance().zone(name); (timer).begin(nx_phase_id); }while(0)
#define NX_CAT2(a,b) a##b
#define NX_CAT(a,b) NX_CAT2(a,b)
#define NX_ZONE(name) static const int NX_CAT(nx_zone_id_,__LINE__)=::nx::Profiler::instance().zone(name); ::nx::ScopedZone NX_CAT(nx_zone_,__LINE__)(NX_CAT(nx_zone_id_,__LINE__))

// Rolling window of frame times. Pure data: feed it with push(); nothing here reads a clock.
struct FrameStatsSummary { uint32_t frames=0; double avgMs=0, minMs=0, maxMs=0, p50Ms=0, p95Ms=0, p99Ms=0, avgFps=0, minFps=0, onePercentLowFps=0, avgGpuMs=0, avgCpuMs=0;
                           uint32_t hitches=0, overBudget=0; double budgetMs=0; };
class FrameStats {
public:
  explicit FrameStats(size_t window=600):cap_(window<8?8:window){ frame_.reserve(cap_); gpu_.reserve(cap_); cpu_.reserve(cap_); }
  void push(double frameMs,double gpuMs=0,double cpuMs=0);       // non-finite / negative values are ignored
  void setTargetFps(double fps){ target_=(fps>=1&&fps<=1000)?fps:0; }
  FrameStatsSummary summary()const;
  void reset(){ frame_.clear(); gpu_.clear(); cpu_.clear(); head_=0; total_=0; }
  uint64_t totalFrames()const{ return total_; }
  Json toJson()const;
private:
  size_t cap_, head_=0; uint64_t total_=0; double target_=0; std::vector<double> frame_, gpu_, cpu_;
};
}
