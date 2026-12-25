package com.nexus.engine;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.AssetFileDescriptor;
import android.graphics.Canvas;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.SurfaceTexture;
import android.graphics.Typeface;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import android.media.MediaPlayer;
import android.view.MotionEvent;
import android.view.Surface;
import android.view.TextureView;
import android.view.View;
import android.widget.FrameLayout;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;

/** The way into the game: the film, then a scene that loops until the city is loaded and the player touches the circle. The engine loads underneath meanwhile.
 *  The first time it runs whole; afterwards a touch offers to skip it. If a phone cannot play the film, the prompt still works over black. */
final class Intro extends FrameLayout {
    private static final int VW = 1600, VH = 720, SAFE = 1280;   // the texts live in the middle 1280 of the picture
    private static final long JOIN = 600;                        // ms: the sound of the scene comes in under the last of the film
    private final SharedPreferences prefs;
    private final Runnable enter;
    private final float volume;
    private final Film film, scene;
    private final Prompt prompt;
    private AudioTrack air, start;
    private boolean ready, waiting, gone, paused, skippable;
    private final long born = System.nanoTime();
    private long hint = -1;

    Intro(Activity a, float volume, Runnable enter) {
        super(a);
        this.enter = enter;
        this.volume = Math.min(1f, volume * 1.25f);
        prefs = a.getSharedPreferences("ajustes", Context.MODE_PRIVATE);
        skippable = prefs.getBoolean("entrada", false);
        setBackgroundColor(0xFF000000);
        scene = new Film(a, R.raw.escena, true);
        film = new Film(a, R.raw.entrada, false);
        addView(scene);
        addView(film);
        prompt = new Prompt(a);
        addView(prompt);
        new Thread(() -> {                                       // decoded ahead: these two have to answer at once
            final AudioTrack x = track(R.raw.escena_aire, true), y = track(R.raw.arranque, false);
            post(() -> { if (gone) { free(x); free(y); } else { air = x; start = y; if (waiting && !paused) play(air); } });
        }, "intro-sound").start();
        post(watch);
    }

    /** The city is loaded: the circle can appear. */
    void cityReady() { ready = true; prompt.invalidate(); }

    void pause() { paused = true; film.pause(); scene.pause(); if (air != null && waiting) try { air.pause(); } catch (IllegalStateException ignored) {} }
    void resume() { paused = false; film.resume(); scene.resume(); if (waiting) play(air); }

    private final Runnable watch = new Runnable() {
        @Override public void run() {
            if (gone) return;
            if (!waiting && !paused) {
                if (film.failed || !film.begun && System.nanoTime() - born > 8_000_000_000L) toScene();
                else { int left = film.left(); if (left >= 0 && left <= JOIN) toScene(); }
            }
            postDelayed(this, 30);
        }
    };

    private void toScene() {
        if (waiting) return;
        waiting = true;
        prefs.edit().putBoolean("entrada", true).apply();
        play(air);
        if (film.failed || !film.begun || film.left() > JOIN) {   // skipped, or a phone that cannot play it
            film.release(); film.setVisibility(GONE);
            scene.setAlpha(0f); scene.resume(); scene.animate().alpha(1f).setDuration(900);
        } else film.onEnd = () -> { scene.resume(); postDelayed(() -> { film.setVisibility(GONE); film.release(); }, 120); };   // the last picture stays until the loop is drawing
        prompt.since = System.nanoTime();
        prompt.invalidate();
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        if (e.getActionMasked() != MotionEvent.ACTION_DOWN) return true;
        if (waiting) { if (ready && !gone) leave(); }
        else if (skippable) {
            long now = System.nanoTime();
            if (hint > 0 && now - hint < 3_000_000_000L) toScene(); else { hint = now; prompt.invalidate(); }
        }
        return true;                                             // nothing reaches the game while this is up
    }

    private void leave() {
        gone = true;
        play(start);
        prompt.pressed = System.nanoTime(); prompt.invalidate();
        final AudioTrack a = air;
        if (a != null) for (int i = 1; i <= 10; i++) { final float v = volume * (1 - i / 10f); postDelayed(() -> { try { a.setVolume(v); } catch (IllegalStateException ignored) {} }, i * 60); }
        postDelayed(enter, 250);                                 // the engine wakes while the scene is still up
        animate().alpha(0f).setStartDelay(650).setDuration(700).withEndAction(() -> { film.release(); scene.release(); setVisibility(GONE); });
        postDelayed(this::destroy, 4200);
    }

    void destroy() {
        gone = true;
        film.release(); scene.release(); free(air); free(start); air = start = null;
        removeCallbacks(watch);
        if (getParent() != null) ((android.view.ViewGroup) getParent()).removeView(this);
    }

    // ---- sound
    private AudioTrack track(int res, boolean loop) {
        try (InputStream in = getResources().openRawResource(res)) {
            ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[1 << 16]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n);
            byte[] w = o.toByteArray(); int len = w.length - 44;                                  // our own files: 44 bytes of header, 16 bit stereo at 48 kHz
            AudioTrack t = new AudioTrack.Builder().setAudioAttributes(attributes()).setTransferMode(AudioTrack.MODE_STATIC).setBufferSizeInBytes(len)
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(48000).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_STEREO).build()).build();
            t.write(w, 44, len);
            if (loop) t.setLoopPoints(0, len / 4, -1);
            t.setVolume(volume);
            return t;
        } catch (Exception e) { return null; }                   // without it the intro is only silent
    }
    private static AudioAttributes attributes() { return new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build(); }
    private static void play(AudioTrack t) { if (t != null) try { t.play(); } catch (IllegalStateException ignored) {} }
    private static void free(AudioTrack t) { if (t != null) try { t.release(); } catch (IllegalStateException ignored) {} }

    // ---- picture
    private final class Film extends TextureView implements TextureView.SurfaceTextureListener {
        private final int res; private final boolean loop;
        private MediaPlayer mp; private Surface out; private boolean prepared, begun, ended;
        boolean failed; Runnable onEnd;
        Film(Context c, int res, boolean loop) { super(c); this.res = res; this.loop = loop; setOpaque(false); setSurfaceTextureListener(this); }

        @Override public void onSurfaceTextureAvailable(SurfaceTexture s, int w, int h) {
            fit(w, h);
            if (failed || gone) return;
            if (mp != null) { out = new Surface(s); mp.setSurface(out); return; }
            try (AssetFileDescriptor f = getResources().openRawResourceFd(res)) {
                mp = new MediaPlayer(); out = new Surface(s);
                mp.setAudioAttributes(attributes());
                mp.setDataSource(f.getFileDescriptor(), f.getStartOffset(), f.getLength());
                mp.setSurface(out); mp.setLooping(loop); mp.setVolume(loop ? 0 : volume, loop ? 0 : volume);
                mp.setOnPreparedListener(p -> { prepared = true; if (!paused && (!loop || waiting)) resume(); });
                mp.setOnCompletionListener(p -> { ended = true; if (onEnd != null) onEnd.run(); });
                mp.setOnErrorListener((p, a, b) -> { failed = true; if (onEnd != null) onEnd.run(); return true; });
                mp.prepareAsync();
            } catch (Exception e) { failed = true; release(); }
        }
        @Override public void onSurfaceTextureSizeChanged(SurfaceTexture s, int w, int h) { fit(w, h); }
        @Override public boolean onSurfaceTextureDestroyed(SurfaceTexture s) { if (mp != null) mp.setSurface(null); if (out != null) { out.release(); out = null; } return true; }
        @Override public void onSurfaceTextureUpdated(SurfaceTexture s) {}

        /** As large as possible with the middle 1280 x 720 whole: wide phones see more at the sides. */
        private void fit(int w, int h) {
            float k = Math.min(w / (float) SAFE, h / (float) VH); Matrix m = new Matrix();
            m.setScale(k * VW / w, k * VH / h, w / 2f, h / 2f); setTransform(m);
        }
        int left() { if (failed) return 0; if (ended) return 0; if (!prepared || !begun || mp == null) return -1; try { return mp.getDuration() - mp.getCurrentPosition(); } catch (IllegalStateException e) { return 0; } }
        void resume() { if (mp != null && prepared && !ended && (!loop || waiting)) try { mp.start(); begun = true; } catch (IllegalStateException e) { failed = true; } }
        void pause() { if (mp != null && begun && !ended) try { mp.pause(); } catch (IllegalStateException ignored) {} }
        void release() { if (mp != null) { mp.release(); mp = null; } if (out != null) { out.release(); out = null; } }
    }

    private final class Prompt extends View {
        private static final int RED = 0xFFFF1224;
        private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG), t = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final float dp = getResources().getDisplayMetrics().density;
        long since, pressed;
        Prompt(Context c) {
            super(c);
            Typeface f; try { f = getResources().getFont(R.font.rajdhani_bold); } catch (Exception e) { f = Typeface.DEFAULT_BOLD; }
            t.setTypeface(f); t.setShadowLayer(4 * dp, 0, 0, 0xC0000000);
        }
        private int alpha(int c, float a) { return (c & 0xFFFFFF) | Math.round(Math.max(0, Math.min(1, a)) * (c >>> 24)) << 24; }

        @Override protected void onDraw(Canvas c) {
            long now = System.nanoTime(); float s = now / 1e9f % 3600, W = getWidth(), H = getHeight();
            t.setTextSize(Math.min(22 * dp, H * .062f));
            float size = t.getTextSize(), y = H - size * 1.7f, right = W - Math.max(size * 1.6f, 34 * dp);
            if (!waiting) {
                float u = (now - hint) / 1e9f;
                if (hint > 0 && u < 3) { t.setColor(alpha(0xFFE0DEDF, Math.min(1, Math.min(u * 5, (3 - u) * 3)))); t.setTextAlign(Paint.Align.RIGHT); c.drawText("Tocá otra vez para saltar", right, y, t); postInvalidateOnAnimation(); }
                return;
            }
            float k = Math.min(1, Math.max(0, (now - since) / 1e9f - .7f) * 1.6f), r = size * .62f, gap = size * .5f, cy = y - size * .32f;
            if (pressed != 0) k *= Math.max(0, 1 - (now - pressed) / 5e8f);
            t.setTextAlign(Paint.Align.LEFT);
            if (!ready) {                                        // still loading: an arc that turns
                String a = "Cargando la ciudad"; float x = right - t.measureText(a) - gap - 2 * r;
                p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(size * .1f); p.setColor(alpha(0x50FF1224, k)); c.drawCircle(x + r, cy, r * .8f, p);
                p.setColor(alpha(RED, k)); c.drawArc(x + r * .2f, cy - r * .8f, x + r * 1.8f, cy + r * .8f, s * 300 % 360, 90, false, p);
                t.setColor(alpha(0xFFE0DEDF, k)); c.drawText(a, x + 2 * r + gap, y, t);
            } else {
                String a = "Tocá", b = "para continuar"; float wa = t.measureText(a), x = right - wa - t.measureText(b) - 2 * gap - 2 * r, cx = x + wa + gap + r;
                float f = s * .6f % 1, br = .88f + .12f * (float) Math.sin(s * 3.2f); boolean on = pressed != 0;
                t.setColor(alpha(0xFFFFFFFF, k * br)); c.drawText(a, x, y, t); c.drawText(b, cx + r + gap, y, t);
                p.setStyle(Paint.Style.FILL); p.setColor(alpha(RED, k * (on ? 1f : .22f))); c.drawCircle(cx, cy, r, p);
                p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(size * .1f); p.setColor(alpha(RED, k)); c.drawCircle(cx, cy, r, p);
                p.setStrokeWidth(size * .05f); p.setColor(alpha(RED, k * (1 - f) * .8f)); c.drawCircle(cx, cy, r * (1 + .9f * f), p);
                p.setStyle(Paint.Style.FILL); p.setColor(alpha(0xFFFFFFFF, k)); c.drawCircle(cx, cy, r * .32f, p);
            }
            if (isShown() && (pressed == 0 || k > 0)) postInvalidateOnAnimation();
        }
    }
}
