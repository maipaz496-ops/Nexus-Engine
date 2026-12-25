#include "hud.h"
#include <algorithm>
#include <ranges>
#include <span>
namespace nx2 {
namespace {
#include "letras.inc"
const Letra* find(uint32_t code){ const std::span all{kLetras}; const auto i=std::ranges::find(all,code,&Letra::code); return i==all.end()?&all['?'-32]:&*i; }
uint32_t next(std::string_view& s){ const auto b=[&](size_t i){ return i<s.size()?(uint32_t)(uint8_t)s[i]:0u; }; uint32_t c=b(0); size_t n=1; if((c&0xe0)==0xc0){ c=(c&31)<<6|(b(1)&63); n=2; } else if((c&0xf0)==0xe0){ c=(c&15)<<12|(b(1)&63)<<6|(b(2)&63); n=3; } else if((c&0xf8)==0xf0){ c='?'; n=4; } s.remove_prefix(std::min(n,s.size())); return c; }
}
void Hud::line(std::string_view s,int row,bool right){
  uint8_t tint=1; if(s.starts_with('*')) tint=2; else if(s.starts_with('+')) tint=3; if(tint>1) s.remove_prefix(1); if(s.empty()) return;
  std::vector<const Letra*> g; int w=0; while(!s.empty()){ const Letra* l=find(next(s)); if(w+l->advance>kW-40) break; g.push_back(l); w+=l->advance; }
  const int pad=14, x0=right?kW-w-pad*2:(kW-w)/2-pad; for(int y=0;y<kLine;y++) std::fill_n(px_.begin()+(ptrdiff_t)(row*kLine+y)*kW+x0,w+pad*2,(uint8_t)(tint<<6));
  int x=x0+pad; for(const Letra* l:g){ for(int y=0;y<kLine;y++) for(int i=0;i<l->w;i++){ uint8_t& p=px_[(size_t)((row*kLine+y)*kW+std::min(x+i,kW-1))]; p=(uint8_t)(tint<<6|std::max<int>(p&63,kTinta[l->at+(uint32_t)(y*l->w+i)]>>2)); } x+=l->advance; } }
void Hud::set(std::string_view text){
  if(text==text_) return; text_=text; version_++; std::ranges::fill(px_,(uint8_t)0); const size_t cut=text.find('\f');
  const auto block=[&](std::string_view t,int row,int rows,bool right){ std::vector<std::string_view> l; while(!t.empty()){ const size_t e=t.find('\n'); l.push_back(t.substr(0,e)); t.remove_prefix(e==t.npos?t.size():e+1); } const int n=std::min((int)l.size(),rows), at=right?row:row+rows-n; for(int i=0;i<n;i++) line(l[(size_t)i],at+i,right); };
  block(text.substr(0,cut),0,kTop,true); if(cut!=text.npos) block(text.substr(cut+1),kTop,kH/kLine-kTop,false); }
}
