// The engine and the C# screens inside Android. Everything here runs on the thread of the GL surface.
#include "../../../../../core/ixa.h"
#include <android/bitmap.h>
#include <android/log.h>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
#include <jni.h>
#include <pthread.h>
#include <unistd.h>
namespace {
JavaVM* vm=nullptr; jclass cls=nullptr; jmethodID mCall=nullptr; ixa::Engine* E=nullptr;
JNIEnv* env(){ JNIEnv* e=nullptr; if(vm->GetEnv((void**)&e,JNI_VERSION_1_6)!=JNI_OK) vm->AttachCurrentThread(&e,nullptr); return e; }
std::string str(JNIEnv* e,jbyteArray a){ const jsize n=e->GetArrayLength(a); std::string s((size_t)n,0); e->GetByteArrayRegion(a,0,n,(jbyte*)s.data()); return s; }
void* pump(void* p){ FILE* f=fdopen((int)(intptr_t)p,"r"); char l[800]; while(std::fgets(l,sizeof l,f)) __android_log_write(ANDROID_LOG_WARN,"IXA",l); return nullptr; }      // what the C# side complains about ends in the log
}
extern "C" JNIEXPORT jint JNI_OnLoad(JavaVM* v,void*){ vm=v; JNIEnv* e=env(); cls=(jclass)e->NewGlobalRef(e->FindClass("com/ixa/anime/MainActivity")); mCall=e->GetStaticMethodID(cls,"call","(IFF[B)V"); int p[2]; if(pipe(p)==0){ dup2(p[1],2); pthread_t t; pthread_create(&t,nullptr,pump,(void*)(intptr_t)p[0]); } return JNI_VERSION_1_6; }
#define J(r,n) extern "C" JNIEXPORT r JNICALL Java_com_ixa_anime_MainActivity_##n
J(jboolean,nSurface)(JNIEnv* e,jclass,jbyteArray assets,jbyteArray data){ if(E){ E->lost(ixa::makeGl()); return true; } ixa::Platform os; os.call=[](int op,float a,float b,std::string_view s){ JNIEnv* q=env(); jbyteArray t=q->NewByteArray((jsize)s.size()); q->SetByteArrayRegion(t,0,(jsize)s.size(),(const jbyte*)s.data()); q->CallStaticVoidMethod(cls,mCall,op,a,b,t); if(q->ExceptionCheck()){ q->ExceptionDescribe(); q->ExceptionClear(); } q->DeleteLocalRef(t); };
  void* so=dlopen("libixaapp.so",RTLD_NOW); if(!so){ __android_log_print(ANDROID_LOG_ERROR,"IXA","%s",dlerror()); return false; } E=new ixa::Engine(ixa::makeGl(),str(e,assets),str(e,data),os); const bool ok=E->start(so); __android_log_print(ANDROID_LOG_INFO,"IXA","start %s",ok?"ok":"error"); return ok; }
J(jboolean,nFrame)(JNIEnv*,jclass,jfloat w,jfloat h,jfloat d,jfloat dt,jfloat l,jfloat t,jfloat r,jfloat b){ if(!E) return false; const float in[4]={l,t,r,b}; return E->frame(w,h,d,dt,in); }
J(void,nTouch)(JNIEnv*,jclass,jint p,jfloat x,jfloat y){ if(E) E->touch(p,x,y); }
J(void,nEvent)(JNIEnv* e,jclass,jint t,jdouble a,jdouble b,jbyteArray s){ if(E) E->event(t,a,b,str(e,s)); }
J(jboolean,nBack)(JNIEnv*,jclass){ return E&&E->back(); }
J(void,nPhoto)(JNIEnv* e,jclass,jbyteArray k,jobject bmp){ AndroidBitmapInfo i{}; void* px=nullptr; if(!E||AndroidBitmap_getInfo(e,bmp,&i)<0||i.format!=ANDROID_BITMAP_FORMAT_RGBA_8888||AndroidBitmap_lockPixels(e,bmp,&px)<0) return; if(i.stride==i.width*4) E->photo(str(e,k),(int)i.width,(int)i.height,(const uint8_t*)px); else { std::vector<uint8_t> v((size_t)i.width*i.height*4); for(uint32_t y=0;y<i.height;y++) std::memcpy(v.data()+(size_t)y*i.width*4,(const uint8_t*)px+(size_t)y*i.stride,(size_t)i.width*4); E->photo(str(e,k),(int)i.width,(int)i.height,v.data()); } AndroidBitmap_unlockPixels(e,bmp); }
J(jbyteArray,nList)(JNIEnv* e,jclass,jbyteArray body,jbyteArray at){ std::string o; for(const auto& x:ixa::listing(str(e,body),str(e,at))) o+=(x.folder?"d\t":"f\t")+x.url+"\t"+x.name+"\n"; jbyteArray t=e->NewByteArray((jsize)o.size()); e->SetByteArrayRegion(t,0,(jsize)o.size(),(const jbyte*)o.data()); return t; }
J(jbyteArray,nEscape)(JNIEnv* e,jclass,jbyteArray u){ const std::string o=ixa::escape(str(e,u)); jbyteArray t=e->NewByteArray((jsize)o.size()); e->SetByteArrayRegion(t,0,(jsize)o.size(),(const jbyte*)o.data()); return t; }
namespace { jbyteArray give(JNIEnv* e,const std::string& o){ jbyteArray t=e->NewByteArray((jsize)o.size()); e->SetByteArrayRegion(t,0,(jsize)o.size(),(const jbyte*)o.data()); return t; } }
J(jboolean,nIsS3)(JNIEnv* e,jclass,jbyteArray u){ return ixa::isS3(str(e,u)); }
J(jbyteArray,nSign)(JNIEnv* e,jclass,jbyteArray u,jbyteArray n,jbyteArray k,jlong now){ return give(e,ixa::sign(str(e,u),str(e,n),str(e,k),(long)now,21600)); }      // good for six hours: longer than any chapter
J(jbyteArray,nListS3)(JNIEnv* e,jclass,jbyteArray u,jbyteArray n,jbyteArray k,jlong now,jbyteArray more){ return give(e,ixa::listAddress(str(e,u),str(e,n),str(e,k),(long)now,str(e,more))); }
J(jbyteArray,nObjects)(JNIEnv* e,jclass,jbyteArray xml,jbyteArray u){ std::string more,o; for(const auto& x:ixa::objects(str(e,xml),str(e,u),more)) o+=x.url+"\t"+x.name+"\n"; return give(e,more+"\n"+o); }      // first line: where to go on
