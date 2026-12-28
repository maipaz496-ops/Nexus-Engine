#include "ixa.h"
#include <algorithm>
#include <cctype>
#include <regex>
namespace ixa {
namespace { std::string trim(std::string s){ const auto bad=[](char c){ return std::isspace((unsigned char)c)||c=='-'||c=='_'||c=='.'||c=='~'||c==','; }; while(!s.empty()&&bad(s.back())) s.pop_back(); size_t i=0; while(i<s.size()&&bad(s[i])) i++; return s.substr(i); } }
Name read(std::string_view file){
  using std::regex; constexpr auto I=std::regex::icase; Name n; std::string s(file); if(const size_t d=s.rfind('.');d!=s.npos&&s.size()-d<=5) s.resize(d);
  static const regex tags(R"(\[[^\]]*\]|\{[^}]*\})"), round(R"(\((?!(?:19|20)\d\d\))[^)]*\))"), junk(R"(\b(1080p?|720p|480p|360p|2160p|4k|x26[45]|h\.?26[45]|hevc|avc|10 ?bits?|8 ?bits?|bdrip|bd|blu-?ray|web-?dl|web-?rip|webrip|hdtv|dvdrip|dual ?audio|aac|flac|opus|ac3|sub ?esp(a(ñ|n)ol)?|subtitulado|latino|castellano|espa(ñ|n)ol|jap(on[eé]s)?|vose|hd|fhd|uncensored|sin ?censura|v[2-4]|multi)\b)",I), space(R"([_.\s]+)");
  s=std::regex_replace(s,tags," "); s=std::regex_replace(s,round," "); s=std::regex_replace(s,space," "); s=std::regex_replace(s,junk," "); s=std::regex_replace(s,space," ");
  static const regex se(R"((.*?)\bS(?:eason)? ?(\d{1,2}) ?[-x]? ?E(?:p(?:isode)?)? ?(\d{1,4}(?:\.5)?)\b(.*))",I), sx(R"((.*?)\b(\d{1,2})x(\d{1,3})\b(.*))",I), ep(R"((.*?)\b(?:cap(?:[ií]tulo)?s?|epis(?:odio|ode)s?|ep?|n[º°]) ?#?(\d{1,4}(?:\.5)?)\b(.*))",I), dash(R"((.*) - ?(\d{1,4}(?:\.5)?)\b(.*))"), last(R"((.*?)(?: |([^\d\s])-|(\d)-(?=\d\d))(\d{1,4}(?:\.5)?) ?$)"), only(R"( ?(\d{1,4}(?:\.5)?)(.*))"), season(R"((.*?) (?:S|T|season|temporada) ?(\d{1,2})$|(.*?) (\d{1,2})(?:st|nd|rd|th|ª|a) (?:season|temporada)$)",I);
  std::smatch m; { const std::string q=trim(s); std::smatch f; if(std::regex_match(q,f,season)){ n.season=std::stoi(f[2].matched?f[2]:f[4]); n.series=trim(f[1].matched?f[1]:f[3]); return n; } } if(std::regex_match(s,m,se)||std::regex_match(s,m,sx)){ n.series=m[1]; n.season=std::stoi(m[2]); n.episode=std::stof(m[3]); n.title=m[4]; } else if(std::regex_match(s,m,ep)||std::regex_match(s,m,dash)){ n.series=m[1]; n.episode=std::stof(m[2]); n.title=m[3]; } else if(std::regex_match(s,m,last)){ n.series=m[1].str()+m[2].str()+m[3].str(); n.episode=std::stof(m[4]); } else if(std::regex_match(s,m,only)){ n.episode=std::stof(m[1]); n.title=m[2]; } else n.series=s;
  static const regex year(R"( ?\((?:19|20)\d\d\))"); if(n.series.size()>8) n.series=std::regex_replace(n.series,year,""); n.series=trim(n.series); n.title=trim(n.title); std::smatch t; if(std::regex_match(n.series,t,season)){ n.season=std::stoi(t[2].matched?t[2]:t[4]); n.series=trim(t[1].matched?t[1]:t[3]); } return n; }
}
