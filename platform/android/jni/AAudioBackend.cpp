#include "AAudioBackend.h"
#include <aaudio/AAudio.h>
#include <android/log.h>
#include <atomic>
namespace nx::audio {
namespace {
class AAudioBackend final:public AndroidAudio {
public:
  ~AAudioBackend() override{ stop(); }
  bool start(int rate,Callback cb) override{ stop(); cb_=std::move(cb); rate_=rate; return open(); }
  void stop() override{ if(stream_){ AAudioStream_requestStop(stream_); AAudioStream_close(stream_); stream_=nullptr; } lost_=false; }   // close() waits for a running callback
  int sampleRate()const override{ return rate_; }
  const char* name()const override{ return "AAudio"; }
  void service() override{ if(!lost_.exchange(false)||!cb_) return; if(stream_){ AAudioStream_close(stream_); stream_=nullptr; } if(!open()) lost_=++retries_<50; else retries_=0; }
  void setPaused(bool p) override{ if(p==paused_) return; paused_=p; if(stream_){ if(p) AAudioStream_requestPause(stream_); else AAudioStream_requestStart(stream_); } }
private:
  bool open(){
    AAudioStreamBuilder* b=nullptr; if(AAudio_createStreamBuilder(&b)!=AAUDIO_OK) return false;
    AAudioStreamBuilder_setFormat(b,AAUDIO_FORMAT_PCM_FLOAT); AAudioStreamBuilder_setChannelCount(b,2); AAudioStreamBuilder_setSampleRate(b,rate_);   // the system resamples when the device runs at another rate
    AAudioStreamBuilder_setPerformanceMode(b,AAUDIO_PERFORMANCE_MODE_NONE);   // a bigger buffer: no clicks on slow phones
    AAudioStreamBuilder_setUsage(b,AAUDIO_USAGE_GAME); AAudioStreamBuilder_setContentType(b,AAUDIO_CONTENT_TYPE_SONIFICATION);
    AAudioStreamBuilder_setDataCallback(b,[](AAudioStream*,void* u,void* out,int32_t n)->aaudio_data_callback_result_t{ static_cast<AAudioBackend*>(u)->cb_(static_cast<float*>(out),n); return AAUDIO_CALLBACK_RESULT_CONTINUE; },this);
    AAudioStreamBuilder_setErrorCallback(b,[](AAudioStream*,void* u,aaudio_result_t){ static_cast<AAudioBackend*>(u)->lost_=true; },this);   // must not close the stream from here
    const aaudio_result_t r=AAudioStreamBuilder_openStream(b,&stream_); AAudioStreamBuilder_delete(b);
    if(r!=AAUDIO_OK){ stream_=nullptr; __android_log_print(ANDROID_LOG_WARN,"Nexus","audio: %s",AAudio_convertResultToText(r)); return false; }
    return paused_||AAudioStream_requestStart(stream_)==AAUDIO_OK; }
  AAudioStream* stream_=nullptr; Callback cb_; int rate_=48000, retries_=0; bool paused_=false; std::atomic<bool> lost_{false};
};
}
std::unique_ptr<AndroidAudio> makeAAudioBackend(){ return std::make_unique<AAudioBackend>(); }
}
