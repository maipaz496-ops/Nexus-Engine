// What a server answers when asked for a folder: WebDAV (PROPFIND) or a plain web page with links
#include "ixa.h"
#include <algorithm>
#include <cctype>
namespace ixa {
namespace {
std::string low(std::string_view s){ std::string o(s); for(char& c:o) c=(char)std::tolower((unsigned char)c); return o; }
std::string entities(std::string s){ const std::pair<const char*,const char*> t[]={{"&lt;","<"},{"&gt;",">"},{"&quot;","\""},{"&#39;","'"},{"&apos;","'"},{"&#34;","\""},{"&amp;","&"}}; for(auto [a,b]:t) for(size_t p=0;(p=s.find(a,p))!=s.npos;p+=1) s.replace(p,std::string_view(a).size(),b); return s; }
std::string plain(std::string_view s){ std::string o; for(size_t i=0;i<s.size();i++){ if(s[i]=='%'&&i+2<s.size()&&std::isxdigit((unsigned char)s[i+1])&&std::isxdigit((unsigned char)s[i+2])){ o+=(char)std::stoi(std::string(s.substr(i+1,2)),nullptr,16); i+=2; } else o+=s[i]; } return o; }
std::string origin(const std::string& u){ const size_t a=u.find("://"); const size_t b=a==u.npos?u.npos:u.find('/',a+3); return b==u.npos?u:u.substr(0,b); }
}
std::string escape(std::string_view s){ static const char* h="0123456789ABCDEF"; std::string o; for(size_t i=0;i<s.size();i++){ const auto c=(unsigned char)s[i]; const bool pair=c=='%'&&i+2<s.size()&&std::isxdigit((unsigned char)s[i+1])&&std::isxdigit((unsigned char)s[i+2]); if(c>32&&c<127&&(pair||(c!='%'&&std::string_view("\"<>\\^`{|}").find((char)c)==std::string_view::npos))) o+=(char)c; else { o+='%'; o+=h[c>>4]; o+=h[c&15]; } } return o; }
std::vector<Entry> listing(std::string_view body,const std::string& at){
  std::vector<Entry> out; const std::string l=low(body), base=at.ends_with('/')?at:at+"/"; const bool dav=l.find("multistatus")!=l.npos; size_t p=0;
  const auto add=[&](std::string href,bool dir){ href=entities(href); if(href.empty()||href[0]=='?'||href[0]=='#'||href.starts_with("..")) return; if(const size_t q=href.find_first_of("?#");q!=href.npos&&!dav) href.resize(q); std::string u; if(href.find("://")!=href.npos) u=href; else if(href[0]=='/') u=origin(base)+href; else { if(href.starts_with("./")) href=href.substr(2); u=base+href; }
    u=escape(u); if(low(origin(u))!=low(origin(base))) u=origin(base)+(u.size()>origin(u).size()?u.substr(origin(u).size()):"/"); if(dir&&!u.ends_with('/')) u+='/'; const std::string a=plain(u), b=plain(base); if(a.size()<=b.size()||!a.starts_with(b)) return; std::string n=a.substr(b.size()); if(n.ends_with('/')) n.pop_back(); if(n.empty()||n.find('/')!=n.npos||n[0]=='.') return; for(char& c:n) if(c=='\t'||c=='\n'||c=='\r') c=' '; out.push_back({u,n,dir}); };      // only what is directly inside, and only in the same server
  if(dav) while((p=l.find("response",p))!=l.npos){ if(p==0||l[p-1]=='/'||(l[p-1]!=':'&&l[p-1]!='<')){ p+=8; continue; } size_t e=p; while((e=l.find("response>",e+1))!=l.npos){ const size_t t=l.rfind('<',e); if(t!=l.npos&&t+1<l.size()&&l[t+1]=='/') break; } if(e==l.npos) e=l.size(); const std::string_view part=std::string_view(l).substr(p,e-p); size_t h=part.find("href>"); if(h!=part.npos){ h+=5; const size_t k=part.find('<',h); if(k!=part.npos){ size_t c=part.find("collection"); std::string v(body.substr(p+h,k-h)); while(!v.empty()&&std::isspace((unsigned char)v.back())) v.pop_back(); while(!v.empty()&&std::isspace((unsigned char)v[0])) v.erase(0,1); add(v,c!=part.npos&&c>0&&(part[c-1]==':'||part[c-1]=='<')); } } p=e+1; if(p>=l.size()) break; }
  else while((p=l.find("href=",p))!=l.npos){ p+=5; const char q=l[p]; size_t e; if(q=='"'||q=='\''){ p++; e=l.find(q,p); } else e=l.find_first_of(" >",p); if(e==l.npos) break; const std::string v(body.substr(p,e-p)); add(v,v.ends_with('/')); p=e; }
  return out; }
}
