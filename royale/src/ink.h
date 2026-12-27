#pragma once
// Colours, letters and little helpers shared by what draws the screen (ui.cpp, front.cpp).
#include "ui.h"
namespace royale {
#include "atlas.inc"
inline constexpr Vec3 kWhite{.92f,.95f,1.f}, kCyan{.05f,.80f,.95f}, kAmber{1.f,.55f,.08f}, kRed{.95f,.10f,.08f}, kDark{.010f,.014f,.024f};
inline std::string_view cut(std::string_view& s){ const size_t k=s.find('|'); const std::string_view a=s.substr(0,k); s.remove_prefix(k==s.npos?s.size():k+1); return a; } inline int number(std::string_view s){ int v=0; for(char c:s) if(c>='0'&&c<='9') v=v*10+c-'0'; return v; }
}
