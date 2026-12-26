# Inputs of the hair shader (fs_lite_hair, fs_lite_hair_masked)

Base model: assets/models/callejera.glb of commit 6184948 (branch shaders-1). Everything new is optional: a model without it still draws.

## Mesh
- Strands run along **+V** of TEXCOORD_0 (root at low v, tip at high v). The highlight follows dP/dv, so the UV of every ribbon must be straight along its length; do not rotate islands. Mirrored islands (u flipped) are fine, v flipped is not.
- **TEXCOORD_1** (float, new):
  - x = root to tip, 0.02 at the root .. 1 at the tip, by real length of that lock (not by atlas position).
  - y = depth of the layer, 0 = outermost, 1 = against the scalp / fully under other hair.
  - (0,0) means "no data": the shader then uses x = 0.5, y = 0. So never write exactly 0,0: roots start at 0.02.
- NORMAL: smooth and blended towards a rounded head / lock shape (not the flat ribbon normal) gives the best highlight.
- Materials keep their names: pelo (opaque), pelo_alfa and pelo_flequillo (alpha masked). Double sided.

## Textures
- base colour RGB = strand colour in sRGB **without painted highlights and without a painted root-to-tip gradient** (the shader does both). Keep the mixed pinks here. Leave the same colour under transparent texels (no black or white bleeding).
- base colour A = cut-out. Soft edges: about 1.5-2 texels of ramp across a strand, strands never thinner than 2 texels, continuous along v (no gaps of 1-2 texels). Threshold 0.5.
- metal-rough picture (linear, same UV0), **metallicFactor 0, roughnessFactor 1**:
  - R = strand id: one random value 0..1 per strand, constant along it. Drives the shift of the highlight and the change of tone per strand.
  - G = roughness, about 0.45-0.7 (as in glTF).
  - B = shade between strands, 0 = open .. 1 = deep gap.
- normal map: strand relief, +Y up, scale 1 or lower. Keep it mild (slope up to about 0.35): R already breaks up the highlight.

## Knobs (MaterialKinds, kind "hair")
Brillo = Sheen, Aspereza = Roughness (multiplies G), Color raiz = EmissiveColor (a tint, EmissiveIntensity stays 0), Color puntas = BaseColor (a tint), Variacion = Detail, Luz en las puntas = Aniso, Profundidad = Soft (strength of B and of TEXCOORD_1.y).
applyCharacterMaterial() sets them for every material whose name starts with "pelo".

## Distance
Beyond about 5 m the shader does not read the metal-rough or the normal picture and draws one highlight.
