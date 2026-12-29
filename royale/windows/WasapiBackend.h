#pragma once
#include "audio/AudioBackend.h"
#include <memory>
namespace nx::audio { std::unique_ptr<IAudioBackend> makeWasapiBackend(); }      // Windows 7 and later: the output the person chose, opened again when it changes (headphones)
