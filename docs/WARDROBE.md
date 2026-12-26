# Vestidor and wardrobe
- `engine/assets/Look.*`: a `.nxlook` file (body + garments) loads like any model. Garments are joined by bone name; skin under opaque cloth is left out.
- `editor/EditorWardrobe.cpp`: panel `wardrobe`, commands `wardrobe.wear {id, garment, off}` and `wardrobe.picture`. Garments: `assets/wardrobe` (app) and `Assets/Wardrobe` (project).
- `platform/ios/Editor/WardrobeSheet.swift`: the sheet on the iPhone.
- `tools/look/prenda.py`: cuts a garment out of a character it is already fitted to. A raw model from a web site has to be fitted first (reduce, close holes, weights): that step is still done with Blender scripts.
- Tests: `look_tests`, `wardrobe_tests` (needs assets/models/callejera_cuerpo.glb and assets/wardrobe).
