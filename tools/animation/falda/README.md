# The skirt of the dress
1. `tela.py` cloth simulation in Blender for walk, run, sprint, idle, air and free leg poses (`pose.py`: poses of the game in numpy).
2. `falda.py` sums the cloth up in 32 bones `skirt_00..31` that follow the two thighs; writes `engine/animation/Skirt.inc`. `vestir.py` puts dress, legs and trainers into `callejera.glb`. `encoge.py` (once, after `vestir.py`) draws the hidden hips 6 mm in.
3. `abrir.py` opens the cage wherever a leg still comes through in the real clips, the driver's seat and crouching (reads the previous `Skirt.inc` as `Skirt_antes.inc`, writes `Skirt_nuevo.inc`).
4. `medir.py model.glb [clips]` measures: legs through the cloth, stretch, turned faces. Needs `poses` (compile `poses.cpp` against libnexus_play, _editor, _core, _rhi_vulkan).
5. `combinar.py body.glb head.glb out.glb` joins this body with a newer head, eyes and hair.
Working files (cloth caches, .blend) live outside the repository; the paths in the scripts point to that folder.
