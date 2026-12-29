#define WIN32_LEAN_AND_MEAN
#include <initguid.h>
#include <windows.h>
#include <audioclient.h>
#include <mmdeviceapi.h>
#include "WasapiBackend.h"
#include <algorithm>
#include <atomic>
#include <thread>
namespace nx::audio {
namespace {
class Wasapi final:public IAudioBackend {
public:
  ~Wasapi() override{ stop(); }
  bool start(int sr,Callback cb) override{ stop(); rate_=sr; cb_=std::move(cb); go_=true; t_=std::thread([this]{ run(); }); return true; }
  void stop() override{ go_=false; if(t_.joinable()) t_.join(); }
  int sampleRate()const override{ return rate_; } const char* name()const override{ return "WASAPI"; }
private:
  void run(){ CoInitializeEx(nullptr,COINIT_MULTITHREADED); SetThreadPriority(GetCurrentThread(),THREAD_PRIORITY_TIME_CRITICAL); while(go_){ play(); for(int i=0;i<10&&go_;i++) Sleep(50); } CoUninitialize(); }      // no output, or it went away: asks again
  void play(){
    IMMDeviceEnumerator* e=nullptr; IMMDevice* d=nullptr; IAudioClient* c=nullptr; IAudioRenderClient* r=nullptr; HANDLE ev=CreateEventW(nullptr,FALSE,FALSE,nullptr); LPWSTR id=nullptr; WAVEFORMATEX f{}; f.wFormatTag=WAVE_FORMAT_IEEE_FLOAT; f.nChannels=2; f.nSamplesPerSec=(DWORD)rate_; f.wBitsPerSample=32; f.nBlockAlign=8; f.nAvgBytesPerSec=(DWORD)rate_*8; UINT32 size=0;
    if(SUCCEEDED(CoCreateInstance(__uuidof(MMDeviceEnumerator),nullptr,CLSCTX_ALL,__uuidof(IMMDeviceEnumerator),(void**)&e))&&SUCCEEDED(e->GetDefaultAudioEndpoint(eRender,eConsole,&d))&&SUCCEEDED(d->GetId(&id))&&SUCCEEDED(d->Activate(__uuidof(IAudioClient),CLSCTX_ALL,nullptr,(void**)&c))
      &&SUCCEEDED(c->Initialize(AUDCLNT_SHAREMODE_SHARED,AUDCLNT_STREAMFLAGS_EVENTCALLBACK|0x80000000u|0x08000000u,300000,0,&f,nullptr))      /* converts to whatever the output wants */
      &&SUCCEEDED(c->SetEventHandle(ev))&&SUCCEEDED(c->GetBufferSize(&size))&&SUCCEEDED(c->GetService(__uuidof(IAudioRenderClient),(void**)&r))&&SUCCEEDED(c->Start())){
      for(int beat=0;go_;beat++){ WaitForSingleObject(ev,100); UINT32 busy=0; if(FAILED(c->GetCurrentPadding(&busy))) break; if(const UINT32 n=size-std::min(size,busy)){ BYTE* b=nullptr; if(FAILED(r->GetBuffer(n,&b))) break; std::fill_n((float*)b,(size_t)n*2,0.f); if(cb_) cb_((float*)b,(int)n); r->ReleaseBuffer(n,0); }
        if(beat%200==199){ IMMDevice* now=nullptr; LPWSTR q=nullptr; bool other=false; if(SUCCEEDED(e->GetDefaultAudioEndpoint(eRender,eConsole,&now))&&SUCCEEDED(now->GetId(&q))) other=wcscmp(q,id)!=0; if(q) CoTaskMemFree(q); if(now) now->Release(); if(other) break; } }
      c->Stop(); }
    if(id) CoTaskMemFree(id); if(r) r->Release(); if(c) c->Release(); if(d) d->Release(); if(e) e->Release(); CloseHandle(ev); }
  int rate_=48000; Callback cb_; std::atomic<bool> go_{false}; std::thread t_;
};
}
std::unique_ptr<IAudioBackend> makeWasapiBackend(){ return std::make_unique<Wasapi>(); }
}
