#pragma once
// IXA Anime: the engine of the screens (C++20). It draws, moves lists, resolves fingers and does the heavy work on pictures; the screens themselves are C# 14 (app/).
#include <cstdint>
#include <functional>
#include <memory>
#include <span>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>
namespace ixa {
// one piece of the picture: a box with round or cut corners, a letter, a photo. Everything on screen is one of these, drawn many at a time
struct Quad { float x,y,w,h; float u0,v0,u1,v1; float radius,cut,stroke,soft; float clip[4]; uint32_t c0,c1; float mode,dir,skew,extra; };
static_assert(sizeof(Quad)==22*4);
inline constexpr float kShape=0, kPhoto=1, kLetter=2, kDots=3, kRing=4;
struct Backend { virtual ~Backend()=default; virtual uint32_t texture(int w,int h,int channels,const uint8_t* px)=0; virtual void update(uint32_t t,int x,int y,int w,int h,const uint8_t* px)=0; virtual void drop(uint32_t t)=0;
  virtual void begin(int w,int h,const float clear[4])=0; virtual void draw(std::span<const Quad> q,uint32_t photo,uint32_t letters)=0; virtual void end()=0; };
std::unique_ptr<Backend> makeGl();      // backend_gl.cpp: OpenGL ES 3 (Android, preview)
std::unique_ptr<Backend> makeMetal(void* layer);      // backend_metal.mm: iPhone, layer = CAMetalLayer

struct Platform { std::function<void(int op,float a,float b,std::string_view s)> call; };      // what only the phone can do: folders, pictures, network, video (ops in app/Host.cs)

class Engine {
public:
  Engine(std::unique_ptr<Backend> b,std::string assets,std::string data,Platform p); ~Engine();
  bool start(void* library);                                      // the C# library, already opened
  bool frame(float width,float height,float density,float dt,const float insets[4]);      // true while something moves
  void touch(int phase,float x,float y); void event(int type,double a,double b,std::string_view s); void photo(std::string_view key,int w,int h,const uint8_t* rgba); bool back();
  void lost(std::unique_ptr<Backend> b);                          // the GPU context was lost: all pictures again
  struct Impl; std::unique_ptr<Impl> i;
};
// color.cpp
std::vector<uint8_t> blur(const uint8_t* rgba,int w,int h,int radius);
struct Tone { uint32_t rgb; float weight; }; std::vector<Tone> tones(const uint8_t* rgba,int w,int h,int count);      // the colours a picture is made of, most present first
// names.cpp: "[Grupo] Darling in the FranXX - 07 (1080p).mkv" -> series, season, episode
struct Name { std::string series,title; int season=1; float episode=-1; }; Name read(std::string_view file);
// listing.cpp: the answer of a server for one folder
struct Entry { std::string url,name; bool folder; }; std::vector<Entry> listing(std::string_view body,const std::string& at); std::string escape(std::string_view url);
// s3.cpp: Cloudflare R2 and the like
bool isS3(std::string_view url); std::string sign(const std::string& url,std::string_view user,std::string_view key,long now,int lasts,std::vector<std::pair<std::string,std::string>> query={});
std::string listAddress(const std::string& url,std::string_view user,std::string_view key,long now,const std::string& more); std::vector<Entry> objects(std::string_view xml,const std::string& url,std::string& more);      // name = the whole path inside the bucket
}
