#pragma once
// Flat interface drawn over the finished picture: a list of quads in pixels (y down). Boxes with round corners, letters / icons from one atlas, parts of rings.
// Renderer::setUi keeps the pointer; the owner fills the list before every render(). Colours are linear, not premultiplied.
#include "TextureManager.h"
#include <cstdint>
#include <vector>
namespace nx {
struct UiQuad { float rect[4]; float uv[4]; float color[4]; float shape[4]; };      // shape: see shaders/glsl/ui.frag
static_assert(sizeof(UiQuad)==64,"layout shared with ui.vert");
struct UiLayer { static constexpr size_t kMaxQuads=4096; std::vector<UiQuad> quads; TextureId atlas, picture; };      // picture: a second one, in colour (a map), for shape.x = 3
}
