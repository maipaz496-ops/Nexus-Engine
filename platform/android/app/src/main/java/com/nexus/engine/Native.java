package com.nexus.engine;

import android.view.Surface;

/** Puente con el motor (platform/android/jni/main.cpp). El motor corre en su propio hilo. */
final class Native {
    static { System.loadLibrary("nexus_android"); }
    static native void start(String assets, String data, long memoryBytes);
    static native void surface(Surface s, int w, int h);   // null: la ventana desaparece (espera a que el motor la suelte)
    static native void paused(boolean p);
    static native void move(float x, float y);
    static native void look(float dx, float dy);
    static native void zoom(float f);
    static native void jump();
    static native void camera();
    static native void drive(float steer, float gas, float brake, boolean hand);   // steer: derecha positivo
    static native void action();                          // subir o bajar del auto
    static native void lamps();                           // luces del auto
    static native void use();                             // puerta o ascensor: lo que haya cerca
    static native void floor(int n);                      // botón del ascensor: 0 planta baja, pisos + 1 = terraza
    static native void place(float[] out);                // aviso (1 abrir, 2 cerrar, 3 llamar, 4 viene, 5 comprar, 6 hablar), en cabina, viajando, pisos, piso actual, destino
    static native void shift(int d);                      // marcha +1 o -1 (pasa a manual)
    static native void manual();                          // automática / manual
    static native void car(float[] out);                  // cerca, manejando, km/h, marcha (0 P, 1 R, 2 D), luces, cámara interior, frenando, número de marcha, manual
    static native String dialog();                         // "" o nombre, frase y respuestas separados por tabulaciones
    static native void answer(int option);                 // -1: irse
    static native String captions();                       // lo que dicen otros: líneas "x|y|tamaño|texto"
    static native int where(float[] now, float[] dots);    // para el mapa; devuelve cuántos números hay en dots (x, z, tipo)
    static native void weather(int kind);                  // 0 solo, 1 despejado, 2 nublado, 3 lluvia, 4 tormenta
    static native void setHour(float h);                   // 0..24
    static native float hour();
    static native void volume(float v);                    // 0..1
    static native void graphics(int detail, boolean shadows, float sharpness);   // detail: 0 fluido, 1 medio, 2 nítido, 3 máximo
    static native String status();                         // "cargando" | "error: ..." | "ok\n<datos>"
    private Native() {}
}
