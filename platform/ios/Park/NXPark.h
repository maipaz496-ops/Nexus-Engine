// Nexus Park on iPhone: the same game as the Android app (platform/play) on its own thread. The main thread only writes input and hands over the layer (compare platform/android/jni/main.cpp).
#import <QuartzCore/CAMetalLayer.h>
#import <UIKit/UIKit.h>
NS_ASSUME_NONNULL_BEGIN
@interface NXPark : NSObject
+ (void)startWithAssets:(NSString*)assets data:(NSString*)data layer:(CAMetalLayer*)layer width:(int)w height:(int)h;
+ (void)resizeWidth:(int)w height:(int)h;
+ (void)setPaused:(BOOL)paused;                          // YES returns once the engine has let go of the GPU: iOS ends apps that draw in the background
+ (void)moveX:(float)x y:(float)y;
+ (void)lookX:(float)x y:(float)y;
+ (void)zoom:(float)f;
+ (void)driveSteer:(float)s gas:(float)g brake:(float)b hand:(BOOL)h;
+ (void)jump; + (void)camera; + (void)action; + (void)lamps; + (void)manual; + (void)use;
+ (void)shift:(int)d;
+ (void)goToFloor:(int)n;
+ (void)setHour:(float)h;
+ (float)hour;
+ (void)setVolume:(float)v;
+ (void)setDetail:(int)d shadows:(BOOL)s sharpness:(float)k;
+ (float)car:(int)i;                                     // near, driving, km/h, gear (0 P, 1 R, 2 D), lights, inside, braking, number, manual
+ (float)place:(int)i;                                   // prompt, in cabin, moving, floors, level, target
+ (NSString*)dialog;                                     // "" or name, line and answers with tabs between them
+ (void)answer:(int)option;                              // -1: leave
+ (NSString*)captions;                                   // what others say: lines "x|y|size|text"
+ (NSArray<NSNumber*>*)mapState;                            // for the map: x z heading driving carX carZ night indoors, then x z kind of every dot
+ (void)setWeather:(int)kind;                            // 0 by itself, 1 clear, 2 clouds, 3 rain, 4 storm
+ (NSString*)status;                                     // "cargando", "error: ...", "ok\n..."
@end
NS_ASSUME_NONNULL_END
