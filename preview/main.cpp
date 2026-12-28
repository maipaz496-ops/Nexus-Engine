// Looks at the app without a phone: runs a list of taps and saves pictures. ixaview app.so assets data script
#include "../core/ixa.h"
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <cstdio>
#include <deque>
#include <dlfcn.h>
#include <fstream>
#include <sstream>
#define STB_IMAGE_IMPLEMENTATION
#define STB_IMAGE_WRITE_IMPLEMENTATION
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wall"
#pragma GCC diagnostic ignored "-Wextra"
#include "../third_party/stb_image.h"
#include "../third_party/stb_image_write.h"
#pragma GCC diagnostic pop
struct Say { int t; double a,b; std::string s; };
int main(int argc,char** argv){ if(argc<5) return 2; const auto getd=(PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT"); EGLDisplay d=getd(EGL_PLATFORM_SURFACELESS_MESA,EGL_DEFAULT_DISPLAY,nullptr); eglInitialize(d,nullptr,nullptr); const EGLint ca[]={EGL_RENDERABLE_TYPE,EGL_OPENGL_ES3_BIT,EGL_SURFACE_TYPE,0,EGL_NONE}; EGLConfig c=nullptr; EGLint n=0; eglChooseConfig(d,ca,&c,1,&n); eglBindAPI(EGL_OPENGL_ES_API); const EGLint xa[]={EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE}; EGLContext x=eglCreateContext(d,c,EGL_NO_CONTEXT,xa); if(!eglMakeCurrent(d,EGL_NO_SURFACE,EGL_NO_SURFACE,x)){ std::puts("no egl"); return 1; }
  float W=720,H=1612,D=1.75f; float in[4]={0,56,0,24}; GLuint fb=0,rb=0; auto room=[&]{ if(!fb){ glGenFramebuffers(1,&fb); glGenRenderbuffers(1,&rb); } glBindRenderbuffer(GL_RENDERBUFFER,rb); glRenderbufferStorage(GL_RENDERBUFFER,GL_RGBA8,(int)W,(int)H); glBindFramebuffer(GL_FRAMEBUFFER,fb); glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,rb); }; room();
  std::deque<Say> say; ixa::Engine* E=nullptr; std::string lib=argv[4]; lib=lib.substr(0,lib.find_last_of('/')); struct Load{ std::string key,path; int max; }; std::deque<Load> loads; ixa::Platform os; std::string answer; bool video=false; double at=0;
  os.call=[&](int op,float a,float b,std::string_view sv){ (void)b; const std::string s(sv); const auto tab=s.find('\t'); if(op!=15) std::printf("op %d %.1f %s\n",op,(double)a,s.substr(0,900).c_str());
    if(op==14){ std::ifstream f(lib+(a==1?"/canciones.txt":"/videos.txt")); std::string l; while(std::getline(f,l)) if(!l.empty()){ for(char& ch:l) if(ch=='|') ch='\t'; say.push_back({10,a,1e8,l}); } say.push_back({11,a,0,s}); }
    else if(op==1) say.push_back({40,a,0,std::string("content://carpeta/")+(a==1?"musica":"anime")+"\t"+(a==1?"Música":"Anime")});
    else if(op==3) say.push_back({12,0,0,s+"\t"+s+".jpg"});
    else if(op==4){ std::string r; int st=0; if(s.find("anilist")!=std::string::npos){ const auto q=s.rfind("\"s\":\""); std::string w=q==std::string::npos?"":s.substr(q+5); w=w.substr(0,w.find('"')); for(char& ch:w) if(ch==' ') ch='-'; std::ifstream f(lib+"/anilist/"+w+".json"); std::stringstream o; o<<f.rdbuf(); r=o.str(); st=r.empty()?200:200; if(r.empty()) r="{\"data\":{\"Page\":{\"media\":[]}}}"; } else { std::ifstream f(lib+"/wiki.json"); std::stringstream o; o<<f.rdbuf(); r=o.str(); st=200; } say.push_back({13,a,(double)st,r}); }
    else if(op==5) loads.push_back({s.substr(0,tab),s.substr(tab+1),(int)a}); else if(op==20){ const auto u=s.substr(0,tab), p=s.substr(tab+1); std::ifstream i(lib+"/"+u.substr(u.find_last_of('/')+1),std::ios::binary); if(i){ std::ofstream o(p,std::ios::binary); o<<i.rdbuf(); say.push_back({14,a,1,""}); } else say.push_back({14,a,0,""}); }
    else if(op==12) { if(!answer.empty()) say.push_back({15,0,0,s.substr(0,tab)+"\t"+answer}); } else if(op==6){ video=true; at=a; say.push_back({20,a,1440,"sigue"}); say.push_back({22,0,0,"a\t1\tJaponés\t1\na\t2\tEspañol latino\t0\ns\t-1\tSin subtítulos\t0\ns\t3\tEspañol\t1\ns\t4\tInglés\t0"}); } else if(op==9) video=false; else if(op==8) at=a; else if(op==16&&a==0) say.push_back({30,63,213,"sigue"}); };
  E=new ixa::Engine(ixa::makeGl(),argv[2],argv[3],os); void* so=dlopen(argv[1],RTLD_NOW); if(!so){ std::puts(dlerror()); return 1; } const bool ok=E->start(so); if(!ok){ std::puts("no start"); return 1; }
  bool busy=true; auto pump=[&]{ while(!say.empty()){ Say v=say.front(); say.pop_front(); E->event(v.t,v.a,v.b,v.s); } while(!loads.empty()){ Load l=loads.front(); loads.pop_front(); int w,h,k; uint8_t* p=stbi_load(l.path.c_str(),&w,&h,&k,4); if(!p){ std::printf("no picture %s\n",l.path.c_str()); continue; } E->photo(l.key,w,h,p); stbi_image_free(p); } };
  auto run=[&](float sec){ for(float t=0;t<sec;t+=1/60.f){ pump(); glBindFramebuffer(GL_FRAMEBUFFER,fb); busy=E->frame(W,H,D,1/60.f,in); } };
  std::ifstream f(argv[4]); std::string line; while(std::getline(f,line)){ std::istringstream i(line); std::string k; i>>k; if(k.empty()||k[0]=='#') continue;
    if(k=="size"){ i>>W>>H>>D>>in[0]>>in[1]>>in[2]>>in[3]; room(); } else if(k=="wait"){ float s; i>>s; run(s); } else if(k=="tap"){ float a,b; i>>a>>b; run(.03f); E->touch(0,a*D,b*D); run(.05f); E->touch(2,a*D,b*D); run(.6f); } else if(k=="hold"){ float a,b; i>>a>>b; E->touch(0,a*D,b*D); run(.25f); } else if(k=="up"){ float a,b; i>>a>>b; E->touch(2,a*D,b*D); run(.4f); }
    else if(k=="drag"){ float a,b,c2,d2; i>>a>>b>>c2>>d2; E->touch(0,a*D,b*D); for(int s=1;s<=14;s++){ E->touch(1,(a+(c2-a)*(float)s/14)*D,(b+(d2-b)*(float)s/14)*D); run(1/60.f); } run(.12f); E->touch(2,c2*D,d2*D); run(1.2f); }
    else if(k=="answer"){ std::getline(i>>std::ws,answer); } else if(k=="event"){ int t; double a,b; std::string s; i>>t>>a>>b; std::getline(i>>std::ws,s); E->event(t,a,b,s); run(.1f); } else if(k=="back"){ std::printf("back %d\n",E->back()); run(.5f); }
    else if(k=="time"){ timespec a,b; run(.1f); glFinish(); clock_gettime(CLOCK_MONOTONIC,&a); for(int s=0;s<60;s++) E->frame(W,H,D,1/60.f,in); clock_gettime(CLOCK_MONOTONIC,&b); std::printf("cpu+soft gpu %.2f ms\n",((double)(b.tv_sec-a.tv_sec)*1e3+(double)(b.tv_nsec-a.tv_nsec)/1e6)/60); }
    else if(k=="shot"){ std::string o; i>>o; run(.05f); glBindFramebuffer(GL_FRAMEBUFFER,fb); std::vector<uint8_t> px((size_t)W*(size_t)H*4); glReadPixels(0,0,(int)W,(int)H,GL_RGBA,GL_UNSIGNED_BYTE,px.data()); for(size_t q=3;q<px.size();q+=4) px[q]=255; stbi_flip_vertically_on_write(1); stbi_write_png(o.c_str(),(int)W,(int)H,4,px.data(),(int)W*4); std::printf("shot %s busy %d\n",o.c_str(),busy); } }
  E->event(50,0,0,""); return 0; }
