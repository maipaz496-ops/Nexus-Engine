#pragma once
#include "audio/AudioBackend.h"
#include <memory>
namespace nx::audio {
// AAudio (Android 8.1+) output for AudioMixer. service() must be called regularly from the engine thread: it reopens the stream after the output changes (headphones, Bluetooth).
class AndroidAudio:public IAudioBackend { public: virtual void service()=0; virtual void setPaused(bool p)=0; };
std::unique_ptr<AndroidAudio> makeAAudioBackend();
}
