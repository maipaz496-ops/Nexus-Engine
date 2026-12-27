package com.aether.royale;

import android.app.Activity;
import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.SurfaceTexture;
import android.graphics.Typeface;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.view.MotionEvent;
import android.view.Surface;
import android.view.TextureView;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import java.util.Random;

/** The way in: the mark of the studio, then the picture of the game with a bar that tells the truth. The engine loads underneath from the first moment.
 *  A touch skips the mark. When all is ready the lobby appears behind and this goes away. A phone that cannot play the film goes straight to the picture. */
final class Entrada extends FrameLayout {
    private static final int VW = 1600, VH = 720, SAFE = 1280;       // of the film: the mark lives in the middle
    private final Runnable enter;
    private final Film film;
    private final Carga carga;
    private boolean filmOver, paused, gone;
    private final long born = System.nanoTime();

    Entrada(Activity a, Runnable enter) {
        super(a);
        this.enter = enter;
        setBackgroundColor(0xFF000000);
        carga = new Carga(a); addView(carga);
        film = new Film(a); addView(film);
        post(watch);
    }

    /** 0..100, never backwards; 100: the game is there. */
    void progress(float p) { carga.goal = Math.max(carga.goal, Math.min(100, p)); }
    void pause() { paused = true; film.pause(); }
    void resume() { paused = false; film.resume(); }
    void destroy() { gone = true; film.release(); removeCallbacks(watch); if (getParent() != null) ((ViewGroup) getParent()).removeView(this); }

    private final Runnable watch = new Runnable() {
        @Override public void run() {
            if (gone) return;
            if (!filmOver && !paused && (film.failed || film.ended || System.nanoTime() - film.since > 9_000_000_000L && film.begun || !film.begun && System.nanoTime() - born > 6_000_000_000L)) endFilm();
            if (filmOver && carga.full() && !paused) { leave(); return; }
            postDelayed(this, 30);
        }
    };
    private void endFilm() { filmOver = true; carga.since = System.nanoTime(); film.animate().alpha(0f).setDuration(350).withEndAction(() -> { film.release(); film.setVisibility(GONE); }); carga.invalidate(); }
    private void leave() {
        gone = true; enter.run();                                    // the lobby moves while the picture fades
        animate().alpha(0f).setStartDelay(180).setDuration(650).withEndAction(this::destroy);
    }
    @Override public boolean onTouchEvent(MotionEvent e) { if (e.getActionMasked() == MotionEvent.ACTION_DOWN && !filmOver && film.begun) endFilm(); return true; }      // nothing reaches the game while this is up

    // ---- the mark
    private final class Film extends TextureView implements TextureView.SurfaceTextureListener {
        private MediaPlayer mp; private Surface out; private boolean prepared; boolean begun, ended, failed; long since;
        Film(Context c) { super(c); setOpaque(false); setSurfaceTextureListener(this); }
        @Override public void onSurfaceTextureAvailable(SurfaceTexture s, int w, int h) {
            fit(w, h); if (failed || filmOver) return;
            if (mp != null) { out = new Surface(s); mp.setSurface(out); return; }
            try (AssetFileDescriptor f = getResources().openRawResourceFd(R.raw.apertura)) {
                mp = new MediaPlayer(); out = new Surface(s);
                mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build());
                mp.setDataSource(f.getFileDescriptor(), f.getStartOffset(), f.getLength()); mp.setSurface(out);
                mp.setOnPreparedListener(p -> { prepared = true; if (!paused) resume(); });
                mp.setOnCompletionListener(p -> ended = true);
                mp.setOnErrorListener((p, a, b) -> { failed = true; return true; });
                mp.prepareAsync();
            } catch (Exception e) { failed = true; release(); }
        }
        @Override public void onSurfaceTextureSizeChanged(SurfaceTexture s, int w, int h) { fit(w, h); }
        @Override public boolean onSurfaceTextureDestroyed(SurfaceTexture s) { if (mp != null) mp.setSurface(null); if (out != null) { out.release(); out = null; } return true; }
        @Override public void onSurfaceTextureUpdated(SurfaceTexture s) {}
        private void fit(int w, int h) { float k = Math.min(w / (float) SAFE, h / (float) VH); Matrix m = new Matrix(); m.setScale(k * VW / w, k * VH / h, w / 2f, h / 2f); setTransform(m); }
        void resume() { if (mp != null && prepared && !ended) try { mp.start(); begun = true; since = System.nanoTime();      /* a film that hangs never keeps her out */ } catch (IllegalStateException e) { failed = true; } }
        void pause() { if (mp != null && begun && !ended) try { mp.pause(); } catch (IllegalStateException ignored) {} }
        void release() { if (mp != null) { mp.release(); mp = null; } if (out != null) { out.release(); out = null; } }
    }

    // ---- the picture: 1920 x 1080, the pieces at the places they were taken from (tools/arte/carga.py, in its 1600 x 900)
    private final class Carga extends View {
        private static final int RED = 0xFFE8141C;
        private final String[] tips = {
            "Con la mira asistida, deslizá el botón de disparo hacia arriba para pegar en la cabeza.",
            "En Precisa apuntás donde quieras, sin ayuda. La cambiás desde el lobby.",
            "Las balas de tu arma se juntan solas cuando pasás por encima.",
            "Si el arco rojo aparece abajo, te disparan de atrás.",
            "Fuera de la zona perdés vida: mirá el mapa antes de que se cierre.",
            "La AWM rinde de lejos. De cerca, sacá la M870.",
            "Para curarte tenés que quedarte quieta." };
        private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG), t = new Paint(Paint.ANTI_ALIAS_FLAG), in = new Paint(Paint.FILTER_BITMAP_FLAG), add = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Bitmap art, plane, shine; private final Bitmap[] men = new Bitmap[3];
        private final float[][] at = {{522, 376}, {740, 304}, {1156, 256}}; private final float[] dust = new float[30 * 4];
        private final Path bar = new Path(), done = new Path(); private final RectF r = new RectF(); private final Matrix m = new Matrix();
        private int first = new Random().nextInt(tips.length); private long last; float goal, now; long since;

        Carga(Context c) {
            super(c); BitmapFactory.Options o = new BitmapFactory.Options(); o.inScaled = false;
            art = BitmapFactory.decodeResource(getResources(), R.drawable.carga, o); plane = BitmapFactory.decodeResource(getResources(), R.drawable.avion, o); shine = BitmapFactory.decodeResource(getResources(), R.drawable.brillo, o);
            int[] id = {R.drawable.para1, R.drawable.para2, R.drawable.para3}; for (int i = 0; i < 3; i++) men[i] = BitmapFactory.decodeResource(getResources(), id[i], o);
            Typeface f; try { f = getResources().getFont(R.font.rajdhani_bold); } catch (Exception e) { f = Typeface.DEFAULT_BOLD; } t.setTypeface(f);
            in.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.DST_IN)); add.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.ADD));
            Random q = new Random(4); for (int i = 0; i < dust.length; i++) dust[i] = q.nextFloat();
        }
        boolean full() { return now > 99.6f && (System.nanoTime() - since) > 1_300_000_000L; }

        /** A bar with pointed ends, as in the drawing. */
        private void shape(Path q, float x0, float x1, float y, float h) { float e = h * .5f; q.rewind(); q.moveTo(x0, y); q.lineTo(x0 + e, y - e); q.lineTo(Math.max(x0 + e, x1 - e), y - e); q.lineTo(x1, y); q.lineTo(Math.max(x0 + e, x1 - e), y + e); q.lineTo(x0 + e, y + e); q.close(); }

        @Override protected void onDraw(Canvas c) {
            if (!filmOver) { postInvalidateDelayed(60); tick(); return; }
            tick(); float W = getWidth(), H = getHeight(), s = (System.nanoTime() - since) / 1e9f, k = Math.max(W / 1920f, H / 1080f) * (1.012f + .012f * (float) Math.sin(s * .22f)), ox = (W - 1920 * k) / 2, oy = -Math.max(0, 1080 * k - H) * .10f, u = k * 1.2f;      // u: one pixel of the drawing
            c.drawColor(0xFF000000); m.setScale(k, k); m.postTranslate(ox, oy); p.setShader(null); p.setAlpha(255); c.drawBitmap(art, m, p);
            // the plane goes on, they come down
            float a = Math.min(26, s); m.setScale(u * (1 + a * .004f), u * (1 + a * .004f)); m.postTranslate(ox + (905 - a * 9.5f) * u, oy + (145 + a * 1.5f) * u); c.drawBitmap(plane, m, p);
            for (int i = 0; i < 3; i++) { float x = at[i][0] + (float) Math.sin(s * .5f + i * 2) * 5, y = at[i][1] + Math.min(26, s) * (3.1f + i * .5f), w = men[i].getWidth(); m.setScale(u, u); m.postRotate((float) Math.sin(s * .9f + i * 1.7f) * 4, w * u / 2, 0); m.postTranslate(ox + x * u, oy + y * u); c.drawBitmap(men[i], m, p); }
            // the sun breathes; seeds float in its light
            float sx = ox + 142 * u, sy = oy + 335 * u, sr = 430 * u; int sa = (int) (46 + 20 * Math.sin(s * 1.1)); add.setShader(new RadialGradient(sx, sy, sr, new int[]{sa << 24 | 0xFFD9A0, sa / 3 << 24 | 0xFF9A50, 0}, new float[]{0, .4f, 1}, Shader.TileMode.CLAMP)); c.drawCircle(sx, sy, sr, add); add.setShader(null);
            for (int i = 0; i < dust.length; i += 4) { float x = (dust[i] + s * (.006f + .012f * dust[i + 2])) % 1, y = (dust[i + 1] - s * .008f * dust[i + 3] + 1) % 1; add.setColor((int) (110 * Math.max(0, Math.sin(s * (.6 + dust[i + 2]) + dust[i + 3] * 6))) << 24 | 0xFFE9B8); c.drawCircle(x * W, H * (.35f + .6f * y), (1.2f + 2.2f * dust[i + 3]) * u, add); }
            // a light crosses the letters
            float w = s % 5 / 1.4f; if (w < 1) { r.set(ox + 60 * u, oy + 20 * u, ox + 856 * u, oy + 334 * u); int l = c.saveLayer(r, null); float x = r.left + (r.width() + 300 * u) * w - 150 * u; p.setShader(new LinearGradient(x - 60 * u, 0, x + 60 * u, 40 * u, new int[]{0x00FFFFFF, 0xC8FFFFFF, 0x00FFFFFF}, null, Shader.TileMode.CLAMP)); c.drawRect(r, p); p.setShader(null); m.setScale(u, u); m.postTranslate(r.left, r.top); c.drawBitmap(shine, m, in); c.restoreToCount(l); }
            // ---- how much is left
            float v = H / 720f, x0 = Math.max(56 * v, (W - 1480 * v) / 2), x1 = W - x0, y = H - 78 * v, h = 24 * v; p.setShader(new LinearGradient(0, H - 230 * v, 0, H, 0x00000000, 0xD8000000, Shader.TileMode.CLAMP)); c.drawRect(0, H - 230 * v, W, H, p); p.setShader(null);
            shape(bar, x0, x1, y, h); p.setStyle(Paint.Style.FILL); p.setColor(0xB0080A10); c.drawPath(bar, p); float g = x0 + (x1 - x0) * Math.max(.02f, now / 100);
            c.save(); c.clipPath(bar); shape(done, x0 - h, g, y, h); p.setShader(new LinearGradient(0, y - h / 2, 0, y + h / 2, 0xFFFF3A34, 0xFFB40A12, Shader.TileMode.CLAMP)); c.drawPath(done, p); p.setShader(null); c.clipPath(done); float q = x0 + (g - x0 + 240 * v) * (s * .55f % 1) - 120 * v; p.setShader(new LinearGradient(q - 90 * v, 0, q + 90 * v, 0, new int[]{0x00FFFFFF, 0x78FFFFFF, 0x00FFFFFF}, null, Shader.TileMode.CLAMP)); c.drawRect(x0, y - h, g, y + h, p); p.setShader(null); c.restore();
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(2.4f * v); p.setColor(0xF0FFFFFF); c.drawPath(bar, p); p.setStyle(Paint.Style.FILL);
            t.setTextSkewX(-.20f); t.setTextAlign(Paint.Align.LEFT); t.setTextSize(46 * v); t.setShadowLayer(5 * v, 2 * v, 3 * v, 0xE0000000); t.setColor(0xFFFFFFFF); c.drawText(now > 99.5f ? "¡LISTO!" : "CARGANDO" + "...".substring(0, 1 + (int) (s * 2.2f) % 3), x0 + 4 * v, y - 26 * v, t);
            t.setTextAlign(Paint.Align.RIGHT); String n = (int) now + "%"; float nw = t.measureText(n); p.setColor(RED); done.rewind(); done.moveTo(x1 - nw - 26 * v, y - 32 * v); done.lineTo(x1 + 10 * v, y - 44 * v); done.lineTo(x1 - 4 * v, y - 22 * v); done.close(); c.drawPath(done, p); c.drawText(n, x1 - 6 * v, y - 26 * v, t);
            float d = s % 5.5f, f = Math.min(1, Math.min(d * 3, (5.5f - d) * 3)); t.setTextSkewX(0); t.setTextAlign(Paint.Align.CENTER); t.setTextSize(25 * v); t.setColor(Math.round(225 * f) << 24 | 0xFFFFFF); c.drawText(tips[(first + (int) (s / 5.5f)) % tips.length], W / 2, y + 46 * v, t);
            if (isShown()) postInvalidateOnAnimation();
        }
        /** The number follows what is really done, without jumps, and creeps a little so that it never looks dead. */
        private void tick() { long q = System.nanoTime(); float dt = last == 0 ? 0 : Math.min(.1f, (q - last) / 1e9f); last = q; float to = goal >= 100 ? 100.4f : Math.min(96, goal + 5); now = Math.min(100, now + Math.max(0, to - now) * (1 - (float) Math.exp(-dt / (goal >= 100 ? .22f : now < goal ? .5f : 6f)))); }
    }
}
