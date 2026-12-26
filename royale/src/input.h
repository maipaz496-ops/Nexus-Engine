#pragma once
// What the player wants, whatever the device: filled by the touch controls (ui) or by a keyboard and mouse.
#include "rules.h"
namespace royale {
struct Input { float moveX=0, moveY=0; float lookX=0, lookY=0; /* radians: right, up */ float lift=0; /* how far the finger on the fire button went up since the last picture, in parts of its travel */ bool precise=false; /* no help with the aim */ bool sprint=false, jump=false, restart=false, fire=false, aim=false, reload=false, heal=false, throwIt=false; int slot=-1, action=0, arg=0;      /* fire, aim: held; action, arg: RulesIn */ int stance=-1; /* 0 stand, 1 crouch, 2 prone: asked for now; -1 nothing */ };
}
