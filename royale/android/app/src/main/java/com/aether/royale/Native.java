package com.aether.royale;

import android.view.Surface;

final class Native {
    static { System.loadLibrary("royale"); }
    private Native() {}
    static native void start(String assets, String save, long memory);
    static native void surface(Surface s, int w, int h);   // null: waits until the engine has let go of the window
    static native void paused(boolean p);
    static native void touch(int finger, int phase, float x, float y);   // 0 down, 1 move, 2 up
    static native String status();
    static native int buzz();                             // milliseconds the phone should shake for, once
    static native boolean asks();                         // true once when she touched her name
    static native void named(String name);
}
