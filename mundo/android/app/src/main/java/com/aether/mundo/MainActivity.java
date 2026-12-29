package com.aether.mundo;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.ActivityManager;
import android.content.res.AssetManager;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/** A full screen surface and the fingers on it. Everything that is seen, buttons included, is drawn by the engine. */
public class MainActivity extends Activity implements SurfaceHolder.Callback {
    private final Handler ui = new Handler(Looper.getMainLooper());
    private static final Object COPY = new Object();
    private TextView message;
    private boolean started;
    private ImageView art;
    private volatile float copied;
    private SurfaceHolder waiting;
    private int w, h;

    @SuppressLint("ClickableViewAccessibility")
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) getWindow().getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        FrameLayout root = new FrameLayout(this);
        SurfaceView view = new SurfaceView(this);
        view.getHolder().addCallback(this);
        view.setOnTouchListener((v, e) -> { fingers(e); return true; });
        root.addView(view);
        message = new TextView(this);
        message.setTextColor(Color.WHITE); message.setTextSize(17); message.setGravity(Gravity.CENTER); message.setShadowLayer(4, 1, 1, 0xB0000000); if (Build.VERSION.SDK_INT >= 26) message.setTypeface(getResources().getFont(R.font.rajdhani_bold)); message.setText("Entrando al mundo…");
        int p = (int) (24 * getResources().getDisplayMetrics().density); message.setPadding(p, p, p, p);
        art = new ImageView(this); art.setImageResource(R.drawable.carga); art.setScaleType(ImageView.ScaleType.CENTER_CROP);
        root.addView(art); root.addView(message);
        setContentView(root);
        new Thread(this::prepare, "assets").start();
        ui.post(poll);
    }

    private static void fingers(MotionEvent e) {
        int k = e.getActionMasked(), i = e.getActionIndex();
        if (k == MotionEvent.ACTION_DOWN || k == MotionEvent.ACTION_POINTER_DOWN) Native.touch(e.getPointerId(i), 0, e.getX(i), e.getY(i));
        else if (k == MotionEvent.ACTION_MOVE) for (int n = 0; n < e.getPointerCount(); n++) Native.touch(e.getPointerId(n), 1, e.getX(n), e.getY(n));
        else if (k == MotionEvent.ACTION_UP || k == MotionEvent.ACTION_POINTER_UP) Native.touch(e.getPointerId(i), 2, e.getX(i), e.getY(i));
        else if (k == MotionEvent.ACTION_CANCEL) for (int n = 0; n < e.getPointerCount(); n++) Native.touch(e.getPointerId(n), 2, e.getX(n), e.getY(n));
    }

    /** Copies the files of the game once per version: the engine reads them as ordinary files. */
    private void prepare() {
        try {
            long v = getPackageManager().getPackageInfo(getPackageName(), 0).lastUpdateTime;
            File base = new File(getFilesDir(), "game"), done = new File(base, "ready-" + v), save = new File(getFilesDir(), "save");
            synchronized (COPY) {                          // Android may create the screen twice while the first copy is still going on
                if (!done.exists()) {
                    delete(base);
                    files = Math.max(1, count(getAssets(), "mundo")); copy(getAssets(), "mundo", new File(base, "data"));
                    if (!done.createNewFile() && !done.exists()) throw new IOException("no se pudo terminar la copia");
                }
            }
            if (!save.isDirectory() && !save.mkdirs()) throw new IOException("sin espacio");
            ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo();
            ((ActivityManager) getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(mi);
            ui.post(() -> {
                Native.start(new File(base, "data").getPath(), save.getPath(), mi.totalMem);
                started = true;
                if (waiting != null) Native.surface(waiting.getSurface(), w, h);
            });
        } catch (Exception e) { ui.post(() -> fail("No se pudieron copiar los archivos del juego.\n" + e.getMessage())); }
    }

    private int files, written;
    private static int count(AssetManager am, String path) throws IOException { String[] l = am.list(path); if (l == null || l.length == 0) return 1; int n = 0; for (String s : l) n += count(am, path + "/" + s); return n; }
    private void copy(AssetManager am, String path, File to) throws IOException {
        String[] list = am.list(path);
        if (list != null && list.length > 0) {
            if (!to.isDirectory() && !to.mkdirs()) throw new IOException("sin espacio");
            for (String n : list) copy(am, path + "/" + n, new File(to, n));
            return;
        }
        byte[] buf = new byte[1 << 16];
        try (InputStream in = am.open(path); OutputStream out = new FileOutputStream(to)) { for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n); }
        copied = ++written / (float) files;
    }

    private static void delete(File f) { File[] l = f.listFiles(); if (l != null) for (File c : l) delete(c); f.delete(); }

    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (started) {
                String s = Native.status();
                if (s.startsWith("error")) { fail(s.substring(6)); return; }
                if (s.startsWith("ok")) { art.animate().alpha(0).setStartDelay(500).setDuration(600).withEndAction(() -> art.setVisibility(View.GONE)); message.animate().alpha(0).setStartDelay(500).setDuration(600).withEndAction(() -> message.setVisibility(View.GONE)); return; }
                message.setText("Entrando al mundo…");
            } else if (files > 0) message.setText("Preparando los archivos… " + (int) (copied * 100) + " %");
            ui.postDelayed(this, 80);
        }
    };

    private void fail(String s) { art.setAlpha(.35f); message.setVisibility(View.VISIBLE); message.setText("No se pudo abrir el juego\n\n" + s + "\n\n" + Build.MODEL + ", Android " + Build.VERSION.RELEASE + ", " + Build.SUPPORTED_ABIS[0]); }

    @Override public void surfaceCreated(SurfaceHolder s) {}
    @Override public void surfaceChanged(SurfaceHolder s, int f, int width, int height) { waiting = s; w = width; h = height; if (started) Native.surface(s.getSurface(), w, h); }
    @Override public void surfaceDestroyed(SurfaceHolder s) { waiting = null; if (started) Native.surface(null, 0, 0); }
    @Override protected void onResume() { super.onResume(); Native.paused(false); }
    @Override protected void onPause() { Native.paused(true); super.onPause(); }

    @Override public void onWindowFocusChanged(boolean on) {
        super.onWindowFocusChanged(on);
        if (on) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
}
