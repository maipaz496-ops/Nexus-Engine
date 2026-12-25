#pragma once
// The text of the game over the picture. Two blocks parted by '\f': top right (2 lines) and bottom centre (6 lines).
// A line that starts with '*' is cyan and one with '+' amber. One byte per pixel: colour (2 bits) and ink (6 bits); 0 = nothing.
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>
namespace nx2 {
class Hud {
public:
  static constexpr int kW=1024, kH=256, kLine=32, kTop=2;
  void set(std::string_view text);
  bool empty()const{ return text_.empty(); } const std::vector<uint8_t>& layer()const{ return px_; } uint32_t version()const{ return version_; }
private:
  void line(std::string_view s,int row,bool right);
  std::string text_; std::vector<uint8_t> px_=std::vector<uint8_t>((size_t)kW*kH); uint32_t version_=1;
};
}
