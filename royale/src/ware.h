#pragma once
// Something that can be held, worn or lie on the ground, ready to be drawn: its shape (a light one from afar) and its skin.
#include "render/Renderer.h"
namespace royale {
struct Ware { nx::GpuMesh mesh; nx::MaterialHandle skin; uint32_t levels=0xFFFFFFFFu, when=0xFFFFFFFFu; void dress(nx::Drawable& d)const{ d.mesh=mesh; d.material=skin; d.lodGroup=levels; d.lodOverride=when; } };
}
