package com.nexus.engine;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.MotionEvent;
import android.view.View;

/** Joystick a la izquierda (aparece donde apoyás), arrastrar a la derecha gira la cámara, dos dedos a la derecha acercan o alejan. */
final class Controls extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float dp;
    private final String[] label = {"Saltar", "", "Cámara"};
    private int stick = -1, look = -1, look2 = -1;
    private float sx, sy, kx, ky, lx, ly, spread;
    private String info = "";
    boolean showInfo = true;
    float lookSpeed = 1, stickScale = 1;                   // ajustes del panel
    Runnable onSettings;
    private final Path hex = new Path(), letter = new Path();

    Controls(Context c) { super(c); dp = getResources().getDisplayMetrics().density; paint.setTextAlign(Paint.Align.CENTER); }

    void setInfo(String s) { if (!s.equals(info)) { info = s; invalidate(); } }
    void reset() { stick = look = look2 = -1; Native_move(0, 0); invalidate(); }
    private static void Native_move(float x, float y) { try { Native.move(x, y); } catch (UnsatisfiedLinkError e) { /* todavía no cargó */ } }

    private float bx(int i) { return i == 0 ? getWidth() - 72 * dp : getWidth() - 44 * dp; }
    private float by(int i) { return i == 0 ? getHeight() - 96 * dp : 70 * dp + (i - 1) * 70 * dp; }
    private float br(int i) { return (i == 0 ? 42 : 28) * dp; }
    private int button(float x, float y) { for (int i = 0; i < label.length; i++) if (Math.hypot(x - bx(i), y - by(i)) < br(i) + 8 * dp) return i; return -1; }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int i = e.getActionIndex(), id = e.getPointerId(i);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: case MotionEvent.ACTION_POINTER_DOWN: {
                float x = e.getX(i), y = e.getY(i);
                int b = button(x, y);
                if (b == 0) Native.jump(); else if (b == 1) { if (onSettings != null) onSettings.run(); } else if (b == 2) Native.camera();
                else if (x < getWidth() * .45f && stick < 0) { stick = id; sx = kx = x; sy = ky = y; }
                else if (look < 0) { look = id; lx = x; ly = y; }
                else if (look2 < 0) { look2 = id; spread = 0; }
                break; }
            case MotionEvent.ACTION_MOVE: {
                int s = stick < 0 ? -1 : e.findPointerIndex(stick), a = look < 0 ? -1 : e.findPointerIndex(look), c = look2 < 0 ? -1 : e.findPointerIndex(look2);
                if (s >= 0) {
                    float r = 56 * dp * stickScale, dx = e.getX(s) - sx, dy = e.getY(s) - sy, l = (float) Math.hypot(dx, dy);
                    if (l > r) { dx *= r / l; dy *= r / l; }
                    kx = sx + dx; ky = sy + dy; Native.move(dx / r, -dy / r);
                }
                if (a >= 0 && c >= 0) {
                    float d = (float) Math.hypot(e.getX(a) - e.getX(c), e.getY(a) - e.getY(c));
                    if (spread > 0 && d > 0) Native.zoom(d / spread);
                    spread = d; lx = e.getX(a); ly = e.getY(a);
                } else if (a >= 0) { Native.look((e.getX(a) - lx) / dp * lookSpeed, (e.getY(a) - ly) / dp * lookSpeed); lx = e.getX(a); ly = e.getY(a); }
                break; }
            case MotionEvent.ACTION_UP: case MotionEvent.ACTION_CANCEL: reset(); return true;
            case MotionEvent.ACTION_POINTER_UP:
                if (id == stick) { stick = -1; Native.move(0, 0); }
                if (id == look || id == look2) { int keep = id == look ? look2 : look; look = keep; look2 = -1; int k = keep < 0 ? -1 : e.findPointerIndex(keep); if (k >= 0) { lx = e.getX(k); ly = e.getY(k); } }
                break;
            default: break;
        }
        invalidate();
        return true;
    }

    /** Ícono de configuración: hexágono con la N de Nexus. */
    private void icon(Canvas c) {
        float x = bx(1), y = by(1), r = 27 * dp;
        hex.rewind();
        for (int k = 0; k < 6; k++) {
            double a = Math.PI / 3 * k - Math.PI / 2;
            float px = x + r * (float) Math.cos(a), py = y + r * (float) Math.sin(a);
            if (k == 0) hex.moveTo(px, py); else hex.lineTo(px, py);
        }
        hex.close();
        paint.setColor(0xCC062024); c.drawPath(hex, paint);
        paint.setStyle(Paint.Style.STROKE); paint.setStrokeJoin(Paint.Join.ROUND); paint.setStrokeCap(Paint.Cap.ROUND);
        paint.setColor(0xFF4FE0C0); paint.setStrokeWidth(3 * dp); c.drawPath(hex, paint);
        letter.rewind(); float u = 7.5f * dp, v = 9.5f * dp;
        letter.moveTo(x - u, y + v); letter.lineTo(x - u, y - v); letter.lineTo(x + u, y + v); letter.lineTo(x + u, y - v);
        paint.setColor(0xFFFFFFFF); paint.setStrokeWidth(4 * dp); c.drawPath(letter, paint);
        paint.setStyle(Paint.Style.FILL);
    }

    @Override protected void onDraw(Canvas c) {
        float cx = stick >= 0 ? sx : 96 * dp, cy = stick >= 0 ? sy : getHeight() - 120 * dp;
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(0x33FFFFFF); c.drawCircle(cx, cy, 56 * dp * stickScale, paint);
        paint.setColor(0x99FFFFFF); c.drawCircle(stick >= 0 ? kx : cx, stick >= 0 ? ky : cy, 24 * dp * stickScale, paint);
        paint.setTextSize(13 * dp); paint.setTextAlign(Paint.Align.CENTER);
        for (int i = 0; i < label.length; i++) {
            if (i == 1) { icon(c); continue; }
            paint.setColor(0x66000000); c.drawCircle(bx(i), by(i), br(i), paint);
            paint.setColor(0xFFFFFFFF); if (i > 0) paint.setTextSize(11 * dp);
            c.drawText(label[i], bx(i), by(i) + 4 * dp, paint);
        }
        if (showInfo && !info.isEmpty()) {
            paint.setTextAlign(Paint.Align.LEFT); paint.setTextSize(11 * dp); float y = 42 * dp;
            float room = getWidth() - 110 * dp;           // sin meterse debajo de los botones de la derecha
            for (String l : info.split("\n")) while (!l.isEmpty()) {
                int n = paint.breakText(l, true, room, null);
                if (n < l.length()) { int s = l.lastIndexOf(' ', n); if (s > 0) n = s; }
                String part = l.substring(0, Math.max(1, n)); l = l.substring(part.length()).trim();
                paint.setColor(0x99000000); c.drawText(part, 17 * dp, y + dp, paint); paint.setColor(0xFFFFFFFF); c.drawText(part, 16 * dp, y, paint); y += 15 * dp;
            }
        }
    }
}
