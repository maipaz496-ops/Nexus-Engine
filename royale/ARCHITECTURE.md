# Battle royale of Aether Interactive (working name: Aether Royale)
Offline: one player and, at the end of the plan, 49 bots. Android first (reference: moto g04), then Windows and iOS from the same code. Everything in it is ours or freely licensed.

## What the engine really gives (inspected, not assumed)
| Needed | State |
|---|---|
| Vulkan renderer for phones and PC, shadows, sky, LOD, instancing, skinning, dynamic resolution | works (`engine/render`, `engine/rhi/vulkan`) |
| Physics, character controller, ray and shape queries | works (`engine/physics`); here: stairs fix, body height |
| Animation: rigs, clips, blend trees, layers, procedural locomotion | works (`engine/animation`) |
| Navigation mesh, terrain, vegetation, water, particles, audio mixer | exist and have tests; not used here yet |
| Rules of an older royale (plane, zone, weapons, loot, inventory) | exist in `editor/EditorRoyale*`, tied to the editor. Tables and tests are reference; bots, skins and effects there are empty |
| Interface on the screen | was missing: added (`engine/render/Ui.h`, `shaders/glsl/ui.*`) |
| Ray tracing, DLSS | not in this renderer (only in the separate PC trial, `pc/`) |

## Layers
C++20 moves bodies and draws; C# 14 decides. The bridge is two plain structs per picture (`src/rules.h` = `rules/Bridge.cs`), compiled ahead of time: no .NET to install.

| Module of the brief | Where |
|---|---|
| Core | `src/game.*`: order of a frame |
| Input | `src/input.h` |
| Player, Physics | `src/player.*` over `engine/physics` |
| Animation | `src/figure.*`, clips in `assets/animations/NX_{Callejera,Royale,Pack1}` |
| World, Map | `src/level.*` |
| UI | `src/ui.*`, `tools/assets.py` (letters, icons) |
| Renderer | `engine/render` |
| Gameplay, SaveSystem | `rules/` (C#) |
| Platform | `android/`; `tools/preview.cpp` is the host without a screen |
| Weapon, Inventory (rules) | `rules/Items.cs` (tables), `Fighter.cs` (hands, bag, plates, reload), `Range.cs` (tables and targets) |
| Weapon (seen and heard) | `src/arms.*` (arms by inverse kinematics, no clip per weapon), `src/combat.*` (rays, holes, sparks, grenades), `src/sound.*` (mixer). Models and sounds are made by `tools/arms.py` |
| AI (5), Vehicles (6) | not started: no empty files stand in for them |

## Phases
1 done: character, stances, camera, collisions, training ground, touch controls. 2 done: eight weapons, aim, damage, vest and helmet, inventory, healing, grenade, sounds, shooting range. 3 map. 4 plane, parachute, zone, win / lose. 5 bots, in steps 5, 10, 20, 35, 49, measuring each. 6 vehicles, shields, clothes, weather, sound. 7 menus. 8 optimisation. 9 closed beta.

## Risks
- **50 animated people on a small GPU.** The present model has 126 joints and about 35 000 triangles: fine for one, not for fifty. Bots need a light body with levels of detail (the 28-joint people of the city are the base).
- **4 x 4 km** does not fit whole in a phone's memory: loading by squares; first map about 1 x 1 km.
- **.NET on Android without its framework is experimental.** The workflow runs the rules and the whole game on an Android emulator at every push.
- Nothing here has been measured on a real phone yet.

## Tests
`tests/rules_test.cpp` (C# through the bridge), `tests/course.txt` and `tests/combat.txt` (played with the real controls: `tools/preview.cpp`), `tests/emulator.sh` (the APK on Android), `physics_regression_tests` (stairs, body height).
