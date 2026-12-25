package com.nexus.engine;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.res.AssetManager;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.TextView;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends Activity implements SurfaceHolder.Callback {
    private final Handler ui = new Handler(Looper.getMainLooper());
    private TextView message, place;
    private String district = "";
    private Controls controls;
    private final CityMap city = new CityMap();
    private MiniMap map;
    private SettingsPanel panel;
    private boolean started;
    private SurfaceHolder waiting;
    private int w, h;
    private Intro intro;                                     // null once the player is in the city
    private boolean asleep, front; private long readyAt;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
        FrameLayout root = new FrameLayout(this);
        SurfaceView view = new SurfaceView(this);
        view.getHolder().addCallback(this);
        root.addView(view);
        controls = new Controls(this);
        controls.setVisibility(View.INVISIBLE);
        root.addView(controls);
        map = new MiniMap(this, city); map.setVisibility(View.INVISIBLE); root.addView(map); controls.onMap = map::toggle;
        panel = new SettingsPanel(this, controls);
        controls.onSettings = panel::toggle;
        root.addView(panel, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL));
        message = new TextView(this);
        message.setTextColor(Color.WHITE);
        message.setTextSize(17);
        message.setGravity(Gravity.CENTER);
        int p = (int) (24 * getResources().getDisplayMetrics().density);
        message.setPadding(p, p, p, p);
        message.setText("BLOODLINE 2099\n\nPreparando…");
        root.addView(message);
        place = new TextView(this);                          // nombre del distrito al entrar
        place.setTextColor(Color.WHITE); place.setTextSize(30); place.setLetterSpacing(.14f); place.setAllCaps(true); place.setGravity(Gravity.CENTER); place.setAlpha(0f);
        place.setTypeface(android.graphics.Typeface.create("sans-serif-condensed", android.graphics.Typeface.BOLD)); place.setShadowLayer(14, 0, 2, 0xE0000000);
        FrameLayout.LayoutParams at = new FrameLayout.LayoutParams(FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT, Gravity.TOP | Gravity.CENTER_HORIZONTAL);
        at.topMargin = (int) (96 * getResources().getDisplayMetrics().density); root.addView(place, at);
        setRequestedOrientation(android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);   // the intro is a wide picture
        intro = new Intro(this, getSharedPreferences("ajustes", MODE_PRIVATE).getFloat("volumen", .8f), this::enter);
        root.addView(intro);
        setContentView(root);
        new Thread(this::prepare, "assets").start();
        ui.post(poll);
    }

    /** The circle was touched: the city wakes up and the controls appear. */
    private void enter() {
        intro = null; asleep = false;
        panel.apply();
        if (front) Native.paused(false);
        setRequestedOrientation(android.content.pm.ActivityInfo.SCREEN_ORIENTATION_FULL_USER);
    }

    /** Copia los modelos y texturas una sola vez por versión: el motor los lee como archivos comunes. */
    private void prepare() {
        try {
            long v = getPackageManager().getPackageInfo(getPackageName(), 0).lastUpdateTime;
            File base = new File(getFilesDir(), "game"), done = new File(base, "listo-" + v);
            if (!done.exists()) {
                delete(base);
                copy(getAssets(), "nexus", new File(base, "nexus"));
                if (!done.createNewFile()) throw new IOException("no se pudo terminar la copia");
            }
            ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo();
            ((ActivityManager) getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(mi);
            ui.post(() -> {
                city.load(new File(base, "nexus/models/park/mapa.txt"));
                Native.start(new File(base, "nexus").getPath(), new File(getFilesDir(), "project").getPath(), mi.totalMem);
                panel.apply();
                if (intro != null) Native.volume(0);              // the city keeps quiet under the intro
                started = true;
                if (front) Native.paused(false);                  // reopened after going back: the engine was left asleep
                if (waiting != null) Native.surface(waiting.getSurface(), w, h);
            });
        } catch (Exception e) {
            ui.post(() -> fail("No se pudieron copiar los archivos del juego.\n" + e.getMessage()));
        }
    }

    private static void copy(AssetManager am, String path, File to) throws IOException {
        String[] list = am.list(path);
        if (list != null && list.length > 0) {
            if (!to.isDirectory() && !to.mkdirs()) throw new IOException("sin espacio");
            for (String n : list) copy(am, path + "/" + n, new File(to, n));
            return;
        }
        byte[] buf = new byte[1 << 16];
        try (InputStream in = am.open(path); OutputStream out = new FileOutputStream(to)) {
            for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
        }
    }

    private static void delete(File f) {
        File[] list = f.listFiles();
        if (list != null) for (File c : list) delete(c);
        f.delete();
    }

    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (started) {
                String s = Native.status();
                if (s.startsWith("error")) { fail(s.substring(6).trim()); return; }
                if (s.startsWith("ok") && intro != null) {         // a couple of seconds of city to warm up, then it sleeps until the touch
                    if (readyAt == 0) readyAt = android.os.SystemClock.uptimeMillis();
                    else if (!asleep && android.os.SystemClock.uptimeMillis() - readyAt > 2000) { asleep = true; Native.paused(true); intro.cityReady(); }
                } else if (s.startsWith("ok")) {
                    if (message.getVisibility() == View.VISIBLE) { message.setVisibility(View.GONE); controls.setVisibility(View.VISIBLE); controls.start(); map.setVisibility(View.VISIBLE); map.start(); }
                    int line = s.indexOf('\n'); String[] f = (line > 3 ? s.substring(3, line) : "").split("\\|", -1); String d = f[0];
                    if (f.length > 2) controls.setMoney(f[1], f[2]);
                    { int m = Math.round(Native.hour() * 60) % 1440; map.setClock(String.format(java.util.Locale.ROOT, "%02d:%02d", m / 60, m % 60)); }
                    if (!d.equals(district)) {
                        district = d;
                        if (!d.isEmpty()) { place.animate().cancel(); place.setText(d); place.setAlpha(0f); place.animate().alpha(1f).setStartDelay(0).setDuration(500).withEndAction(() -> place.animate().alpha(0f).setStartDelay(2600).setDuration(900)); }
                    }
                    controls.setInfo(line < 0 ? "" : s.substring(line).trim());
                } else message.setText("BLOODLINE 2099\n\nCargando la ciudad…");
            }
            ui.postDelayed(this, started ? 200 : 400);
        }
    };

    private void fail(String why) {
        if (intro != null) { intro.destroy(); intro = null; }
        controls.setVisibility(View.GONE);
        map.setVisibility(View.GONE);
        panel.setVisibility(View.GONE);
        message.setVisibility(View.VISIBLE);
        message.setBackgroundColor(0xE0000000);
        message.setText("No se pudo abrir el juego\n\n" + why + "\n\n" + Build.MANUFACTURER + " " + Build.MODEL + " · Android " + Build.VERSION.RELEASE + "\nMandame una captura de esta pantalla.");
    }

    @Override public void surfaceCreated(SurfaceHolder s) {}
    @Override public void surfaceChanged(SurfaceHolder s, int format, int width, int height) {
        waiting = s; w = width; h = height;
        if (started) Native.surface(s.getSurface(), width, height);
    }
    @Override public void surfaceDestroyed(SurfaceHolder s) { waiting = null; if (started) Native.surface(null, 0, 0); }
    @Override protected void onPause() { super.onPause(); front = false; if (intro != null) intro.pause(); if (started) Native.paused(true); controls.reset(); }
    @Override protected void onResume() { super.onResume(); front = true; if (intro != null) intro.resume(); if (started && !asleep) Native.paused(false); }

    @SuppressWarnings("deprecation") @Override public void onBackPressed() { if (map.isOpen()) map.toggle(); else if (controls.talking()) Native.answer(-1); else if (panel.isOpen()) panel.toggle(); else super.onBackPressed(); }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
}
