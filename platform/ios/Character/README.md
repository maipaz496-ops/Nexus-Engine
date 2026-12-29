# El personaje en Metal (iPhone 12, 60 fps)

Shaders y módulo de C++ calibrados para la tarde despejada de LOODLINE 2027.

| Archivo | Qué trae |
|---|---|
| `NXCharacterShared.h` | Los bloques de números que comparten C++ y Metal, y los números de cada ranura |
| `NXCharacter.metal` | `nx_character_vs` (huesos) y `nx_skin_fs`, `nx_cloth_fs`, `nx_accessory_fs`, `nx_hair_fs`, `nx_eye_fs` |
| `NXTone.metal` | `nx_tone_vs` y `nx_tone_fs`: exposición, micro contraste, curva ACES y color |
| `NXCharacterLook.h` | `material(Part)`, `dayFrame()` y `dayTone()`: los valores ya calibrados |
| `NXHairSprings.h/.cpp` | Huesos con resorte: inercia, amortiguación, gravedad, viento y esferas que el pelo no atraviesa |
| `test_hair.cpp` | Prueba de los resortes y del tamaño de los bloques |

## Cómo se conecta
1. Escena en `RGBA16Float` o `RG11B10Float`, profundidad `Depth32Float`, 4 muestras. Los materiales no aplican exposición: eso es de `nx_tone_fs`.
2. Un pipeline por fragment shader. El de pelo con `alphaToCoverageEnabled = YES` y sin descarte de caras.
3. Mapa de sombra del sol de 1024 ajustado a ella. `sunViewProj` lleva del mundo a 0..1 (la Y ya dada vuelta).
4. `nx_tone_fs` usa la constante de función 0: `true` si la pantalla es `*_sRGB`.
5. En cada cuadro: animación, `HairSprings::update()`, matrices de los huesos, dibujo.

La textura ORM de `royale/tools/ella.py` ya trae 0.85 y 0.65 en el verde. Con esa textura, `surface.x` de la tela va en 1.

## En el juego
LOODLINE no usa estos archivos. Usa los mismos números desde `shaders/glsl`, que `tools/shaders/build_metal.py` convierte a Metal en `platform/ios/Shaders`, y para el pelo `engine/animation/SpringBones`, que además choca con brazos y espalda. Si cambia un valor allá, hay que cambiarlo acá.

## Sin comprobar
No se midió el costo ni la imagen de este paquete en un iPhone. El flujo `character-metal.yml` solo comprueba que compile.
