#pragma once
// What the player wants, whatever the device: filled by the touch controls (ui) or by a keyboard and mouse.
#include "rules.h"
namespace royale {
struct Input { float moveX=0, moveY=0; float lookX=0, lookY=0; /* radians: right, up */ bool sprint=false, jump=false, restart=false; int stance=-1; /* 0 stand, 1 crouch, 2 prone: asked for now; -1 nothing */ };
}
