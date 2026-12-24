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
    static native void night();
    static native void sound(boolean on);
    static native String status();                         // "cargando" | "error: ..." | "ok\n<datos>"
    private Native() {}
}
