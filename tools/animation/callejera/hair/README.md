Hair of the character for the shader of docs/HAIR.md. In an empty folder with the model as base.glb:
  python3 ver.py            pictures of the hair out of base.glb, list of locks
  python3 textura.py        strands: s_base (no painted light), s_orm (strand number, roughness, gaps), n_normal
  python3 arma.py out.glb s crown, cards, loose hairs, softer bends; same bones
  python3 ligero.py out.glb callejera.glb    light far version (pelo_lejos), smaller pictures
