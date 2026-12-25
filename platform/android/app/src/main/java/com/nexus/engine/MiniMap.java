package com.nexus.engine;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.View;

/** Minimapa redondo que gira con la cámara; al tocarlo se abre el mapa entero, que se arrastra y se agranda con dos dedos. */
final class MiniMap extends View {
    static final int SIZE = 128, LEFT = 12, TOP = 10;               // dp
    private final CityMap map;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path clip = new Path(), cone = new Path();
    private final RectF r = new RectF();
    private final float dp;
    private boolean open;
    private float zoom = 62, seen = 62, mx, mz, k, px, py, spread, turn;
    private int fingers;
    private String clock = "";
    boolean hidden;

    MiniMap(Context c, CityMap map) { super(c); this.map = map; dp = getResources().getDisplayMetrics().density; }
    boolean isOpen() { return open; }
    void toggle() { open = !open; if (open) { mx = map.now[0]; mz = map.now[1]; k = (mx < 800 ? 1.0f : .62f) * dp; } setClickable(open); invalidate(); }
    void setClock(String s) { clock = s; }
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            int n = Native.where(map.now, map.dots); if (n > map.dots.length) { map.dots = new float[n + 60]; n = Native.where(map.now, map.dots); } map.dotCount = Math.min(n, map.dots.length);
            zoom = map.now[3] > 0 ? 130 : map.now[7] > 0 ? 34 : 62; seen += (zoom - seen) * .12f;
            float d = (float) Math.toDegrees(map.now[2]) - turn; d -= 360 * Math.round(d / 360); turn += d * .55f;
            invalidate(); postDelayed(this, open ? 60 : 50);
        }
    };
    void start() { removeCallbacks(tick); post(tick); }

    @Override protected void onDraw(Canvas c) {
        if (!map.ready || hidden && !open) return;
        if (open) { big(c); return; }
        float R = SIZE * dp / 2, cx = LEFT * dp + R, cy = TOP * dp + R, in = R - 4 * dp, s = in / seen;
        paint.setStyle(Paint.Style.FILL); paint.setColor(0x66000000); c.drawCircle(cx, cy + 2 * dp, R + 1.5f * dp, paint);
        c.save(); clip.rewind(); clip.addCircle(cx, cy, in, Path.Direction.CW); c.clipPath(clip); c.drawColor(0xFF0C1C2E);
        map.draw(c, paint, cx, cy, map.now[0], map.now[1], s, -turn, seen * 1.05f, dp, false);
        cone.rewind(); cone.moveTo(cx, cy); r.set(cx - in * .62f, cy - in * .62f, cx + in * .62f, cy + in * .62f); cone.arcTo(r, -122, 64); cone.close(); paint.setStyle(Paint.Style.FILL); paint.setColor(0x33FFFFFF); c.drawPath(cone, paint);
        map.arrow(c, paint, cx, cy, 0, 7.5f * dp);
        c.restore();
        int d = CityMap.tint(map.now[0], map.now[1]), ink = d < 0 ? 0xFF4FE0C0 : CityMap.TINT[d];
        paint.setStyle(Paint.Style.STROKE); paint.setStrokeWidth(4.5f * dp); paint.setColor(0xF20B1420); c.drawCircle(cx, cy, R - 2.2f * dp, paint);
        paint.setStrokeCap(Paint.Cap.ROUND); paint.setStrokeWidth(2 * dp); paint.setColor(ink); r.set(cx - R + 2.2f * dp, cy - R + 2.2f * dp, cx + R - 2.2f * dp, cy + R - 2.2f * dp); for (int i = 0; i < 4; i++) c.drawArc(r, -turn - 90 + i * 90 + 14, 62, false, paint);
        paint.setStyle(Paint.Style.FILL); paint.setTextAlign(Paint.Align.CENTER); paint.setFakeBoldText(true);
        for (int i = 0; i < 4; i++) { double a = Math.toRadians(-turn - 90 + i * 90); float x = cx + (float) Math.cos(a) * (R - 2.2f * dp), y = cy + (float) Math.sin(a) * (R - 2.2f * dp); if (i == 0) { paint.setColor(0xFF0B1420); c.drawCircle(x, y, 7.5f * dp, paint); } paint.setTextSize((i == 0 ? 11.5f : 8.5f) * dp); paint.setColor(i == 0 ? 0xFFFFFFFF : 0xFF9FB2D0); c.drawText("NESO".substring(i, i + 1), x, y + (i == 0 ? 4.1f : 3f) * dp, paint); }
        if (!clock.isEmpty()) { paint.setTextSize(11 * dp); float w = paint.measureText(clock) / 2 + 8 * dp; r.set(cx - w, cy + R - 9 * dp, cx + w, cy + R + 9 * dp); paint.setColor(0xE60B1420); c.drawRoundRect(r, 9 * dp, 9 * dp, paint); paint.setColor(0xFFFFFFFF); c.drawText(clock, cx, cy + R + 4 * dp, paint); }
        paint.setFakeBoldText(false);
    }
    private void big(Canvas c) {
        float w = getWidth(), h = getHeight(); c.drawColor(0xFF0C1C2E); map.draw(c, paint, w / 2, h / 2, mx, mz, k, 0, (float) Math.hypot(w, h) / 2 / k, dp, true);
        map.arrow(c, paint, w / 2 + (map.now[0] - mx) * k, h / 2 + (map.now[1] - mz) * k, turn, 11 * dp);
        paint.setStyle(Paint.Style.FILL); r.set(w - 62 * dp, 14 * dp, w - 14 * dp, 62 * dp); paint.setColor(0xF20B1420); c.drawRoundRect(r, 24 * dp, 24 * dp, paint); paint.setColor(0xFFFFFFFF); paint.setStyle(Paint.Style.STROKE); paint.setStrokeCap(Paint.Cap.ROUND); paint.setStrokeWidth(3.4f * dp); float x = w - 38 * dp, y = 38 * dp, q = 7.5f * dp; c.drawLine(x - q, y - q, x + q, y + q, paint); c.drawLine(x - q, y + q, x + q, y - q, paint);
        paint.setStyle(Paint.Style.FILL); r.set(14 * dp, h - 50 * dp, Math.min(w - 14 * dp, 478 * dp), h - 14 * dp); paint.setColor(0xE60B1420); c.drawRoundRect(r, 14 * dp, 14 * dp, paint);
        paint.setTextAlign(Paint.Align.LEFT); paint.setTextSize(12 * dp); float at = 32 * dp, step = (r.width() - 24 * dp) / 5; for (int i = 0; i < 5; i++) { map.icon(c, paint, at, h - 32 * dp, i, 8 * dp); paint.setColor(0xFFFFFFFF); paint.setTextAlign(Paint.Align.LEFT); paint.setTextSize(12 * dp); c.drawText(CityMap.SHOP[i], at + 13 * dp, h - 28 * dp, paint); at += step; }
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        if (!open) return false;
        int a = e.getActionMasked(), n = e.getPointerCount() - (a == MotionEvent.ACTION_POINTER_UP ? 1 : 0); float x = 0, y = 0; int m = 0;
        for (int i = 0; i < e.getPointerCount(); i++) if (a != MotionEvent.ACTION_POINTER_UP || i != e.getActionIndex()) { x += e.getX(i); y += e.getY(i); m++; }
        x /= Math.max(1, m); y /= Math.max(1, m); float s = 0; if (e.getPointerCount() > 1 && a == MotionEvent.ACTION_MOVE) s = (float) Math.hypot(e.getX(0) - e.getX(1), e.getY(0) - e.getY(1));
        if (a == MotionEvent.ACTION_DOWN && x > getWidth() - 74 * dp && y < 74 * dp) { toggle(); return true; }
        if (a == MotionEvent.ACTION_MOVE && n == fingers) { mx -= (x - px) / k; mz -= (y - py) / k; if (s > 0 && spread > 0) { float was = k; k = Math.max(.16f * dp, Math.min(3f * dp, k * s / spread)); mx += (x - getWidth() / 2f) * (1 / was - 1 / k); mz += (y - getHeight() / 2f) * (1 / was - 1 / k); } mx = Math.max(-100, Math.min(3300, mx)); mz = Math.max(-650, Math.min(1050, mz)); invalidate(); }
        px = x; py = y; spread = s; fingers = n; return true;
    }
}
