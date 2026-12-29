// NEXUS ENGINE - numbers of the character for a clear afternoon (sun 33 degrees high, clouds 0.42). They come from the scene of LOODLINE 2027 and were tuned against the target picture:
// dress in the sun 217 216 211 (target 218 217 212), dress in the shade 184 188 189 (target 180 183 187), sRGB.
#pragma once
#include "NXCharacterShared.h"
namespace nx::character {

enum class Part { Skin, WhiteDress, BlackElastic, Watch, Trainers, Hair, Eyes };      // Skin, dress, elastic, trainers -> their pipeline: nx_skin_fs, nx_cloth_fs; Watch -> nx_accessory_fs; Hair -> nx_hair_fs; Eyes -> nx_eye_fs

inline NXMaterial material(Part p, const nx_mat4& model) {
  NXMaterial m; m.model = model;
  switch (p) {
    //                              tint, w = cut-out              tint2, w = line of sun          rough metal spec normal      grain repeats shade sheen
    case Part::Skin:         m.tint = {1, 1, 1, 0};         m.tint2 = {.24f, .10f, .06f, .085f}; m.surface = {1.f, 0, .5f, 1.f};    m.detail = {.20f, 136.f, 1.f, .50f};  break;      // roughness of the picture is about 0.50-0.65; tint2: how far each colour spreads under the skin
    case Part::WhiteDress:   m.tint = {1, 1, 1, 0};         m.tint2 = {0, 0, 0, .085f};          m.surface = {.85f, 0, .30f, 1.f};  m.detail = {.80f, 118.f, 1.f, .14f};  break;
    case Part::BlackElastic: m.tint = {1.6f, 1.6f, 1.7f, 0}; m.tint2 = {0, 0, 0, .110f};         m.surface = {.65f, 0, .45f, 1.f};  m.detail = {.45f, 118.f, 1.f, .30f};  break;      // black cloth is never black: 2-3 % of the light comes back
    case Part::Watch:        m.tint = {1, 1, 1, 0};         m.tint2 = {0, 0, 0, 0};              m.surface = {.18f, 1.f, .5f, 1.f}; m.detail = {0, 1, 0, 0};              break;
    case Part::Trainers:     m.tint = {1, 1, 1, 0};         m.tint2 = {0, 0, 0, .085f};          m.surface = {.61f, 0, .45f, 1.f};  m.detail = {.40f, 118.f, 1.f, .08f};  break;
    case Part::Hair:         m.tint = {1.85f, 1.94f, 2.02f, .42f}; m.tint2 = {.254f, .188f, .243f, .30f}; m.surface = {1.f, 0, .5f, .8f}; m.detail = {.72f, 1, .80f, .55f}; break;      // tint: tips, tint2: roots
    case Part::Eyes:         m.tint = {1, 1, 1, 0};         m.tint2 = {0, 0, 0, 0};              m.surface = {.10f, 0, .5f, 0};     m.detail = {.80f, 1, .82f, .80f};     break;      // depth of the iris, -, shade of the lid, moisture
  }
  return m;
}
// The ORM pictures of `tools/ella.py` already hold 0.85 / 0.65 per texel. With those, set surface.x = 1 for the cloth.

inline NXFrame dayFrame(const nx_mat4& viewProj, const nx_mat4& sunViewProj, nx_vec4 eye, float seconds) {
  NXFrame f; f.viewProj = viewProj; f.sunViewProj = sunViewProj; f.eye = {eye.x, eye.y, eye.z, seconds};
  f.toSun = {-.8332f, .5386f, .1254f, .0015f}; f.sun = {6.265f, 5.785f, 4.529f, 0}; f.sky = {.532f, .762f, 1.036f, 0}; f.zenith = {.0817f, .2575f, .7508f, 0}; f.ground = {.224f, .207f, .151f, 0};
  return f;
}
inline NXToneParams dayTone(float width, float height, bool bloom) {
  NXToneParams p; p.grade = {.80f, 1.09f, 1.15f, .16f}; p.filter = {1.065f, 1.f, .925f, bloom ? .055f : 0.f}; p.clarity = {.35f, 1.f / width, 1.f / height, 0};
  return p;
}
}
