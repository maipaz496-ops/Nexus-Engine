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
| World, Map | `src/plan.h` (the island on paper), `land.*` (ground, roads, water), `kit.*` + `houses.*` (buildings from parts, with their light), `island.*` (where everything stands, trees), `level.*` (training yard) |
| UI | `src/ui.*`, `tools/assets.py` (letters, icons) |
| Renderer | `engine/render` |
| Gameplay, SaveSystem | `rules/` (C#) |
| Platform | `android/`; `tools/preview.cpp` is the host without a screen |
| Weapon, Inventory (rules) | `rules/Items.cs` (tables), `Fighter.cs` (hands, bag, plates, reload), `Range.cs` (tables, targets, things on the ground), `Loot.cs` (what lies where, all the odds) |
| Weapon (seen and heard) | `src/arms.*` (arms by inverse kinematics, no clip per weapon), `src/combat.*` (rays, holes, sparks, grenades), `src/sound.*` (mixer). Models and sounds are made by `tools/arms.py` |
| Match (rules) | `rules/Match.cs`: course of the plane, doors, the six rings (`Rings`: wait, close, radius, hurt). Test: `tests/match.txt` in the preview |
| Plane, parachute, ring (seen and heard) | `src/sky.*`, `src/fly.*` (the body in the air), `Player::glide` (how it flies). Models and sounds: `tools/aire.py` |
| Aim | `Game::help`: assisted (default) goes to the chest while firing, the finger on the fire button lifts it to the head; precise does nothing. Kept in `mira.txt` |
| Pictures of things | `tools/fotos.py` renders `cosas.png` from `armas.bin` (run it after `tools/arms.py`); side views of the arms go in the letters atlas (`tools/assets.py ui`) |
| AI (5), Vehicles (6) | not started: no empty files stand in for them |

## Phases
1 done: character, stances, camera, collisions, training ground, touch controls. 2 done: eight weapons, aim, damage, vest and helmet, inventory, healing, grenade, sounds, shooting range. 3 done: island of 1 x 1 km, seven regions, 31 kinds of building that can be entered, loot, minimap and map. Missing regions of the brief (Skyport, Red Canyon, Nexus Labs, Paradise Island, special places), doors that open and close, lifts and glass that breaks: when the island grows. 4 done: plane, jump, free fall, parachute, six rings, storm, victory and defeat, play again; alone she wins by outliving the last ring. 5 done: 49 bots (below). 6 vehicles, shields, clothes, weather, sound. 7 menus. 8 optimisation. 9 closed beta.

## The other people
- `rules/Bots.cs` decides, 20 times a second: where to come down, what to take, whom to look for, when to shoot, heal, run from the storm. They use the same `Fighter`, `Body` and bag as the player and know only what they see or hear. A director keeps the pace: while there are fewer alive than `Plan` says, they notice each other less. At most three go for the player at once.
- `src/nav.*`: the ground floor of the island in squares of half a metre, made at the start from the solids (knee to head height). Straight lines first; otherwise A* in a window of 192 m, a slice per picture, one search at a time. They do not climb stairs yet.
- `src/bots.*`: bodies without a physics controller (grid + a ray for the floor when near), lines of sight, shots as rays with their own error, two solids each to be hit (`userData` from 1000 + 2 * 100).
- `src/folk.*`: 8 bodies of 28 joints and 3 levels from the city (`tools/gente.py` copies them and closes their hands), clips of hers baked at the start, arms by reaching. The nearest 8 to 18 are drawn, by level of the phone.
- preview: `crowd n` (0 nobody), `men`, `meet i metres angle` (-2 the nearest with a weapon), `who i angle metres height look`, `pose ...`.

## The way in and the lobby
The game is called LOODLINE 2027. `Entrada.java` plays the film of the studio (`res/raw/apertura.mp4`) and the loading screen (pieces of the picture that move, a bar that follows the real work); the engine loads behind it. `src/front.cpp` draws the lobby and its pages; `Game::lobby` puts her on the bridge at dusk with the board of arms. While it is up the colour picture of the screen is `textures/lobby.png` (icons, a photograph per section, worn steel; `tools/arte/lobby.py`, icons from `tools/arte/iconos.py`), otherwise the chart of the island. `rules/Career.cs` keeps name, coins, level, missions and paints in `perfil.txt`: coins are only won by playing.

## Neon City
`src/street.cpp` has the things of the street (cars, bins, planters, shelter, kiosk, poles) and `dress()`, what hangs on the buildings of the city (balconies, awnings, signs, ledges, machines on the roofs); it never uses the dice of the kit, so rooms and loot do not move. `Island::dressUp()` places them. The cars are burnt-out shells: nine shapes (3 kinds x 3 states, `car()`), six skins (`tools/arte/autos.py`), without glass or doors. Signs come from one picture, `textures/carteles` (`tools/arte/carteles.py`, all names invented). `Land::shade()` darkens the ground round what stands on it, so there is contact shade on every quality level; `Land::wear()` sends the finished picture. After changing models: bake the light again (see below).

## Her
`tools/ella.py` makes `royale/assets/models/callejera.glb` out of `assets/models/callejera.glb` (never edit the result): shade by rays (blue of the skin pictures = shut, red of the dress picture = open), blood under the skin worked out in space, a normal picture for the legs, locks with round bends, loose hairs in the fringe. It also takes the arms whole from `callejera_cuerpo.glb`, stitches seams beside the open edges of the dress, paints brows, lips and lower lashes, and smooths the hair pictures along the strands. Skin, cloth, hair and eyes were tuned in `scene_lite.frag`, `nx_hair.glsl`, `nx_eye.glsl` and `MaterialKinds.cpp` against a target picture; `platform/ios/Character` holds a readable Metal copy of the same numbers. `Figure::settle` opens her empty arms so the hands stay out of the dress; `Figure::ground` draws the dark under her shoes on every quality level. `rolled()` turns every open edge of the clothes over a round border, so cloth has thickness.

## Quality levels
`apply()` in `src/game.cpp`: 0 Entrada, 1 Baja, 2 Media, 3 Alta. Automática starts from the family of the GPU (`guess()`), goes down when 50 fps are not reached with the picture already at its smallest, and remembers where it ended (`mira.txt`). Entrada: one sample, no relief nor shine (`RenderSettings::economy`), only people throw shadows (in the lobby everything does: the hill shades her face), distances at 50 %. Scene colour is RG11B10 (`compactHdr`) so that several samples fit the memory of tile GPUs. `NX_LEVEL=level,scale` holds a level in the preview; `time n name` measures it, only good for comparing.

## Picture
- `scene_lite.frag` in variants: ground (one colour picture of the map + four grains + roads as distances), baked (buildings), leaves, person.
- `tools/arte/paredes.py` paints walls, roofs, wood, rock and bark with their relief baked in (1K, and 2K for quality 3); keep the mean colours (`MEAN`), the tints and the far palette rely on them. The rock lives in the alpha of `suelo_calle` and is laid on from the side the slope faces.
- Buildings from afar are one palette picture per paint (`farN`); green of the metal slot makes panes smooth, so they mirror the sky, and UV set 1 holds metres for stains from `suelo.png`.
- Light of the buildings is worked out beforehand: `echo "bake royale/assets/models/luz.bin" | royale_preview ...` after every change in `kit.cpp` or `houses.cpp` (2 minutes). Without it they are drawn flat and a warning says so.
- 4 samples a pixel inside the lighting pass, glow on lights, ETC2 textures of 1024 made by `tools/assets.py` (needs `pip install etcpak`). `Game` goes down from C3 to C0 by itself when the phone stays under 27 fps with the picture at its smallest.
- Left out on purpose: motion blur, depth of field, screen space AO, TAA (cost, and they hide enemies).

## iPhone
`royale/ios`: `main.mm` (layer, fingers, way in, vibration), `project.yml` and `armar.sh phone|sim` (C# rules as a framework with NativeAOT, files of the game, app, unsigned IPA). It draws with `platform/ios/App/MetalDevice.mm` and the shaders that `tools/shaders/build_metal.py` makes from the GLSL. `Ui::resize(w, h, inset)` keeps buttons out of the round corners. Workflow `ios-royale.yml` on Intel Macs (15 and 26): IPA, pictures from the Mac's GPU (`tools/metal_preview.sh`, `tests/iphone.txt`) and the app on a simulated iPhone, left on the branches `royale-ios-<mac>`. Not measured on a real iPhone yet.

## Risks
- **50 animated people on a small GPU.** The present model has 126 joints and about 35 000 triangles: fine for one, not for fifty. Bots need a light body with levels of detail (the 28-joint people of the city are the base).
- **4 x 4 km** does not fit whole in a phone's memory: loading by squares; first map about 1 x 1 km.
- **.NET on Android without its framework is experimental.** The workflow runs the rules and the whole game on an Android emulator at every push.
- Nothing here has been measured on a real phone yet.

## Tests
`tests/rules_test.cpp` (C# through the bridge), `tests/course.txt`, `tests/combat.txt` and `tests/island.txt` (every place for loot is reached on foot) (played with the real controls: `tools/preview.cpp`), `tests/emulator.sh` (the APK on Android), `physics_regression_tests` (stairs, body height).

## The country (stage 1 of ETAPAS.md)

`src/country.cpp` does for the rest of the island what `src/street.cpp` does for Neon City. `homes()` dresses the houses, sheds, barracks, hangars, bunkers, containers and cabins once their walls stand; `country()` builds the loose things (bushes, hedges, barrels, pallets, pipes, sandbags, barriers, tents, logs...). `Island::wilds()` places them with dice of its own, so trees, rocks and loot stay where they were. Stencils come from `textures/marcas`, grass, flowers and ferns from `textures/hojas_*`, all painted by `tools/arte/plantas.py`. `Land::apron()` and `Land::path()` paint the concrete round the sheds and the paths to the doors into the colours of the land: they cost nothing to draw. A change in these models needs a new `bake`.

## Trees, water and weather (stage 2 of ETAPAS.md)

`Island::nature()` grows the broad-leaved trees itself (`kCrown`: height, trunk, crown, heaps of leaves, cell of `textures/hojas_copa`); `v1` of a leaf vertex holds the shade inside the crown minus 2, read by the leaves branch of `scene_lite.frag` (also the foot of the grass). Pictures: `tools/arte/arboles.py` (it also rewrites the rock channel of `suelo.png`: run it after `tools/assets.py isla`). The sea carries a map of depths (metallic slot, `royale_depth`): clear over sand, dark further out, foam at the shore. Baked walls read their own picture once more, very large, for stains; the economy level skips it. No new `bake` is needed for any of this.

## Windows, rooms and slopes (stage 3 of ETAPAS.md)

`Kit::window()` dresses every window by a hash of its place: planks (solid), curtains or a blind; `Kit::litter()` leaves papers, bottles and pictures in the rooms. Neither touches the dice of the kit, so furniture and loot do not move. `ivy()` and the domed `bush()` are in `src/country.cpp`; reeds grow in `Island::follow()`. Rooms have a colour for each paint (`kInner`, picture `pared`). The ground shader takes the slopes from two sides and bends its normal by the height of the grain (not on the economy level). Changes in the kit need a new `bake`.

## The sun over the whole island (stage 4 of ETAPAS.md)

The shadow maps end 12 to 32 m away and at Entrada only people are in them. Beyond that `Renderer::setSunMap` takes over: `Land::sunlight()` works out once, when the game starts, how high the shade reaches over every half metre of ground (`Land::shadow` = solid pieces, `Land::crown` = trees and roofs on posts, under which the light passes), and `sunFar()` in `scene_lite.frag` reads it for land, walls, trees and people with one look. It belongs to one place of the sun (`timeOfDay` 16.35): with any other, as in the lobby, the renderer leaves it out. `SkySettings::vivid` keeps the sky blue and the sun strong under broken clouds.

## The ground from close by (stage 5 of ETAPAS.md)

The colour of the land still comes from its map (1 m a pixel); what is seen at her feet comes from three repeating pictures in the free slots of the land: normal = `suelo_pasto`, roughness = `suelo_tierra`, occlusion = `suelo_calle` (r tar, g concrete, b sand), drawn by `tools/arte/suelos.py` (9 minutes). Their colour is even (mean .25 linear), so the shader takes them four times over the colour of the map; alpha is height and decides, blade by blade and stone by stone, where lawn gives way to earth. `Land::show(..., fine)` takes the `_2k` pictures at quality Alta.
