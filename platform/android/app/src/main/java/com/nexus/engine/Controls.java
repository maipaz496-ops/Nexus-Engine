package com.nexus.engine;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.MotionEvent;
import android.graphics.RectF;
import android.view.View;

/** Joystick a la izquierda (aparece donde apoyás), arrastrar a la derecha gira la cámara, dos dedos a la derecha acercan o alejan. */
final class Controls extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float dp;
    private final String[] label = {"Saltar", "", "Cámara"};
    private int stick = -1, look = -1, look2 = -1;
    private float sx, sy, kx, ky, lx, ly, spread;
    private String info = "";
    private String money = "", event = "", note = "";      // saldo, último movimiento y lo que se está mostrando
    boolean showInfo = true;
    float lookSpeed = 1, stickScale = 1;                   // ajustes del panel
    Runnable onSettings;
    // ---- auto ----
    private static final int TEAL = 0xFF4FE0C0, ROSE = 0xFFFF7FA8;
    private final float[] car = new float[9];
    private final float[] place = new float[6];            // aviso, en cabina, viajando, pisos, piso, destino
    private float p0, p1, p2, p3, p4;
    private final RectF box = new RectF();
    private boolean near, driving;
    private int wheel = -1, gas = -1, brake = -1, hand = -1;
    private float wx, steer;                               // dónde apoyó el dedo, giro -1..1
    private boolean up, down;                              // botones de marcha apretados
    private float g0, g1, g2, g3;                          // lo último dibujado: marcha, número, manual, luces
    private final Path hex = new Path(), letter = new Path();

    Controls(Context c) { super(c); dp = getResources().getDisplayMetrics().density; paint.setTextAlign(Paint.Align.CENTER); }

    void setInfo(String s) { if (!s.equals(info)) { info = s; invalidate(); } }
    /** Cyberbits: saldo y último movimiento ("número:texto"); el texto se ve unos segundos debajo del saldo. */
    void setMoney(String m, String e) {
        if (m.equals(money) && e.equals(event)) return;
        money = m;
        if (!e.equals(event)) { event = e; int k = e.indexOf(':'); note = k < 0 ? "" : e.substring(k + 1); removeCallbacks(hush); postDelayed(hush, 2600); }
        invalidate();
    }
    private final Runnable hush = new Runnable() { @Override public void run() { note = ""; invalidate(); } };
    /** El signo Ƀ no está en todas las fuentes de los teléfonos: se escribe una B y se le dibuja la barra. */
    private void drawBits(Canvas c, String s, float x, float y) {
        String b = s.replace('\u0243', 'B'); float h = paint.getTextSize(); c.drawText(b, x, y, paint);
        for (int k = s.indexOf('\u0243'); k >= 0; k = s.indexOf('\u0243', k + 1)) { float at = x + paint.measureText(b, 0, k); c.drawRect(at - .10f * h, y - .27f * h, at + .32f * h, y - .18f * h, paint); }
    }
    private void drawMoney(Canvas c) {
        if (money.isEmpty()) return;
        paint.setStyle(Paint.Style.FILL); paint.setTextAlign(Paint.Align.LEFT); paint.setTextSize(17 * dp); paint.setFakeBoldText(true);
        float x = 16 * dp, w = paint.measureText(money.replace('\u0243', 'B')); box.set(x, 12 * dp, x + w + 24 * dp, 40 * dp);
        paint.setColor(0xB3081013); c.drawRoundRect(box, 14 * dp, 14 * dp, paint); paint.setColor(0xFF2FE3FF); drawBits(c, money, x + 12 * dp, 32 * dp, paint);
        if (!note.isEmpty()) {
            boolean bad = note.startsWith("No"); paint.setTextSize(15 * dp); w = paint.measureText(note.replace('\u0243', 'B')); box.set(x, 46 * dp, x + w + 24 * dp, 72 * dp);
            paint.setColor(0xCC081013); c.drawRoundRect(box, 13 * dp, 13 * dp, paint); paint.setColor(bad ? ROSE : note.startsWith("+") ? TEAL : 0xFFFFFFFF); drawBits(c, note, x + 12 * dp, 64 * dp, paint);
        }
        paint.setFakeBoldText(false);
    }
    void reset() { stick = look = look2 = wheel = gas = brake = hand = -1; steer = 0; up = down = false; Native_move(0, 0); send(); invalidate(); }
    void start() { removeCallbacks(tick); post(tick); }
    /** Pregunta al motor si está cerca del auto o manejando; mientras maneja redibuja si cambió la marcha. */
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            Native.car(car); Native.place(place);
            if (!driving && (place[0] != p0 || place[1] != p1 || place[2] != p2 || place[3] != p3 || place[4] != p4)) { p0 = place[0]; p1 = place[1]; p2 = place[2]; p3 = place[3]; p4 = place[4]; invalidate(); }
            boolean n = car[0] > 0, d = car[1] > 0;
            if (d != driving) { driving = d; near = n; reset(); }
            if (n != near) { near = n; invalidate(); }
            if (driving && (car[3] != g0 || car[7] != g1 || car[8] != g2 || car[4] != g3)) { g0 = car[3]; g1 = car[7]; g2 = car[8]; g3 = car[4]; invalidate(); }
            postDelayed(this, driving ? 50 : 120);
        }
    };
    private void send() { try { Native.drive(steer, gas >= 0 ? 1 : 0, brake >= 0 ? 1 : 0, hand >= 0); } catch (UnsatisfiedLinkError e) { /* todavía no cargó */ } }
    private static void Native_move(float x, float y) { try { Native.move(x, y); } catch (UnsatisfiedLinkError e) { /* todavía no cargó */ } }

    private float bx(int i) { return i == 0 ? getWidth() - 72 * dp : getWidth() - 44 * dp; }
    private float by(int i) { return i == 0 ? getHeight() - 96 * dp : 70 * dp + (i - 1) * 70 * dp; }
    private float br(int i) { return (i == 0 ? 42 : 28) * dp; }
    private int button(float x, float y) { for (int i = 0; i < label.length; i++) if (Math.hypot(x - bx(i), y - by(i)) < br(i) + 8 * dp) return i; return -1; }

    // Lugares del modo auto. Sirven parado o acostado: todo se mide desde los bordes de abajo.
    private boolean wide() { return getWidth() > getHeight(); }
    private float wheelX() { return 92 * dp; }
    private float wheelY() { return getHeight() - 112 * dp; }
    private RectF pedal(boolean g) { float r = getWidth() - (g ? 18 : 92) * dp, b = getHeight() - 34 * dp; box.set(r - 62 * dp, b - (g ? 138 : 104) * dp, r, b); return box; }
    private float sideX(int i) { return i == 0 ? getWidth() - 123 * dp : wide() ? (i == 1 ? getWidth() - 108 * dp : (i == 2 ? 154 : 92) * dp) : getWidth() - 44 * dp; }   // 0 derrape, 1 cámara, 2 luces, 3 bajar; acostado, luces y bajar van a la izquierda para no tapar el retrovisor
    private float sideY(int i) { return i == 0 ? getHeight() - 172 * dp : wide() ? 70 * dp : 140 * dp + (i - 1) * 64 * dp; }

    private boolean carTouch(MotionEvent e, int i, int id) {
        int a = e.getActionMasked();
        if (a == MotionEvent.ACTION_DOWN || a == MotionEvent.ACTION_POINTER_DOWN) {
            float x = e.getX(i), y = e.getY(i), s = 26 * dp;
            if (Math.hypot(x - bx(1), y - by(1)) < br(1) + 8 * dp) { if (onSettings != null) onSettings.run(); }
            else if (Math.hypot(x - sideX(0), y - sideY(0)) < s + 6 * dp && hand < 0) hand = id;
            else if (Math.hypot(x - sideX(1), y - sideY(1)) < s + 6 * dp) Native.camera();
            else if (Math.hypot(x - sideX(2), y - sideY(2)) < s + 6 * dp) Native.lamps();
            else if (Math.hypot(x - sideX(3), y - sideY(3)) < s + 6 * dp) Native.action();
            else if (Math.hypot(x - shiftX(1), y - shiftY()) < s + 4 * dp) { up = true; Native.shift(1); }
            else if (Math.hypot(x - shiftX(-1), y - shiftY()) < s + 4 * dp) { down = true; Native.shift(-1); }
            else if (Math.hypot(x - shiftX(0), y - shiftY()) < s + 2 * dp) Native.manual();
            else if (grown(pedal(true), x, y) && gas < 0) gas = id;
            else if (grown(pedal(false), x, y) && brake < 0) brake = id;
            else if (x < getWidth() * .5f && y > getHeight() - 230 * dp && wheel < 0) { wheel = id; wx = x; }
            else if (look < 0) { look = id; lx = x; ly = y; }
            else if (look2 < 0) { look2 = id; spread = 0; }
        } else if (a == MotionEvent.ACTION_MOVE) {
            int w = wheel < 0 ? -1 : e.findPointerIndex(wheel), l = look < 0 ? -1 : e.findPointerIndex(look), m = look2 < 0 ? -1 : e.findPointerIndex(look2);
            if (w >= 0) { float v = (e.getX(w) - wx) / (64 * dp * stickScale); v = Math.max(-1, Math.min(1, v)); steer = Math.signum(v) * (float) Math.pow(Math.abs(v), 1.35); }
            // el dedo del acelerador puede deslizarse al freno y volver, sin levantarlo
            if (gas >= 0 && brake < 0) { int k = e.findPointerIndex(gas); if (k >= 0 && pedal(false).contains(e.getX(k), e.getY(k))) { brake = gas; gas = -1; } }
            else if (brake >= 0 && gas < 0) { int k = e.findPointerIndex(brake); if (k >= 0 && pedal(true).contains(e.getX(k), e.getY(k))) { gas = brake; brake = -1; } }
            if (l >= 0 && m >= 0) { float d = (float) Math.hypot(e.getX(l) - e.getX(m), e.getY(l) - e.getY(m)); if (spread > 0 && d > 0) Native.zoom(d / spread); spread = d; lx = e.getX(l); ly = e.getY(l); }
            else if (l >= 0) { Native.look((e.getX(l) - lx) / dp * lookSpeed, (e.getY(l) - ly) / dp * lookSpeed); lx = e.getX(l); ly = e.getY(l); }
        } else if (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_CANCEL) { reset(); return true; }
        else if (a == MotionEvent.ACTION_POINTER_UP) {
            up = down = false;
            if (id == wheel) { wheel = -1; steer = 0; }
            if (id == gas) gas = -1;
            if (id == brake) brake = -1;
            if (id == hand) hand = -1;
            if (id == look || id == look2) { int keep = id == look ? look2 : look; look = keep; look2 = -1; int k = keep < 0 ? -1 : e.findPointerIndex(keep); if (k >= 0) { lx = e.getX(k); ly = e.getY(k); } }
        }
        send(); invalidate();
        return true;
    }
    private boolean grown(RectF r, float x, float y) { float m = 6 * dp; return x > r.left - m && x < r.right + m && y > r.top - m && y < r.bottom + 30 * dp; }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int i = e.getActionIndex(), id = e.getPointerId(i);
        if (driving) return carTouch(e, i, id);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: case MotionEvent.ACTION_POINTER_DOWN: {
                float x = e.getX(i), y = e.getY(i);
                int b = button(x, y);
                if (floorTouch(x, y)) break;
                if (near && Math.hypot(x - bx(0), y - (by(0) - 104 * dp)) < 50 * dp) Native.action();
                else if (!near && (place[0] >= 1 && place[0] <= 3 || place[0] == 5) && Math.hypot(x - bx(0), y - (by(0) - 104 * dp)) < 50 * dp) Native.use();
                else if (b == 0) Native.jump(); else if (b == 1) { if (onSettings != null) onSettings.run(); } else if (b == 2) Native.camera();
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

    // Ascensor: un botón por piso, de abajo hacia arriba; la terraza es la última.
    private boolean panel() { return place[1] > 0 && place[3] > 0; }
    private int cols() { return wide() ? 6 : 4; }
    private float cell() { return 58 * dp; }
    private float panelW() { return cols() * cell() + 20 * dp; }
    private float panelH() { int n = (int) place[3] + 2; return ((n + cols() - 1) / cols()) * cell() + 52 * dp; }
    private float panelX() { return wide() ? (getWidth() - panelW()) / 2 : (getWidth() - panelW()) / 2 - 22 * dp; }
    private float panelY() { return wide() ? 16 * dp : 150 * dp; }
    private float floorX(int i) { return panelX() + 10 * dp + (i % cols() + .5f) * cell(); }
    private float floorY(int i) { int n = (int) place[3] + 2, rows = (n + cols() - 1) / cols(); return panelY() + 42 * dp + (rows - 1 - i / cols() + .5f) * cell(); }
    private boolean floorTouch(float x, float y) {
        if (!panel()) return false;
        if (place[2] == 0) for (int i = 0; i < (int) place[3] + 2; i++) if (Math.hypot(x - floorX(i), y - floorY(i)) < 29 * dp) { if (i != (int) place[4]) Native.floor(i); return true; }
        return x > panelX() && x < panelX() + panelW() && y > panelY() && y < panelY() + panelH();
    }
    private String floorName(int i) { return i == 0 ? "PB" : i > (int) place[3] ? "T" : String.valueOf(i); }
    private void drawPanel(Canvas c) {
        float x = panelX(), y = panelY(); boolean go = place[2] > 0; int n = (int) place[3] + 2;
        box.set(x, y, x + panelW(), y + (go ? 52 * dp : panelH())); paint.setStyle(Paint.Style.FILL); paint.setColor(0xCC081013); c.drawRoundRect(box, 18 * dp, 18 * dp, paint);
        paint.setTextAlign(Paint.Align.CENTER); paint.setTextSize(16 * dp); paint.setColor(0xFFFFFFFF);
        c.drawText(go ? (place[5] > place[4] ? "Subiendo a " : place[5] < place[4] ? "Bajando a " : "Llegando a ") + (place[5] > place[3] ? "la terraza" : place[5] == 0 ? "planta baja" : "piso " + (int) place[5]) : "¿A qué piso vas?", box.centerX(), y + 31 * dp, paint);
        if (go) return;
        for (int i = 0; i < n; i++) { boolean here = i == (int) place[4]; circle(c, floorX(i), floorY(i), 25 * dp, floorName(i), i > (int) place[3] || i == 0 ? 17 : 19, here ? TEAL : 0xFF1C2B31, here ? 0xFF0B1A1C : 0xFFFFFFFF); }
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

    private void circle(Canvas c, float x, float y, float r, String s, float size, int bg, int fg) {
        paint.setStyle(Paint.Style.FILL); paint.setTextAlign(Paint.Align.CENTER);
        paint.setColor(bg); c.drawCircle(x, y, r, paint);
        paint.setColor(fg); paint.setTextSize(size * dp); c.drawText(s, x, y + size * .36f * dp, paint);
    }

    private void drawPedal(Canvas c, boolean g, boolean on) {
        RectF r = pedal(g);
        paint.setStyle(Paint.Style.FILL); paint.setColor(on ? (g ? 0xCC2BB89A : 0xCCD8455F) : 0x73000000); c.drawRoundRect(r, 14 * dp, 14 * dp, paint);
        paint.setColor(on ? 0x66FFFFFF : 0x33FFFFFF);
        for (int k = 0; k < (g ? 5 : 3); k++) { float y = r.top + (g ? 20 : 22) * dp + k * (g ? 17 : 17) * dp; c.drawRoundRect(r.left + 13 * dp, y, r.right - 13 * dp, y + 6 * dp, 3 * dp, 3 * dp, paint); }
        paint.setColor(0xFFFFFFFF); paint.setTextAlign(Paint.Align.CENTER); paint.setTextSize(12 * dp); c.drawText(g ? "Acelerar" : car[3] == 1 ? "Atrás" : "Freno", r.centerX(), r.bottom - 12 * dp, paint);
    }

    private void drawCar(Canvas c) {
        // volante
        float x = wheelX(), y = wheelY(), r = 62 * dp;
        c.save(); c.rotate(steer * 100, x, y);
        paint.setStyle(Paint.Style.STROKE); paint.setStrokeCap(Paint.Cap.ROUND);
        paint.setColor(0x59000000); paint.setStrokeWidth(17 * dp); c.drawCircle(x, y, r, paint);
        paint.setColor(wheel >= 0 ? 0xF2FFFFFF : 0xB3FFFFFF); paint.setStrokeWidth(9 * dp); c.drawCircle(x, y, r, paint);
        paint.setStrokeWidth(8 * dp); c.drawLine(x - r, y, x - 18 * dp, y, paint); c.drawLine(x + 18 * dp, y, x + r, y, paint); c.drawLine(x, y + 16 * dp, x, y + r, paint);
        paint.setStyle(Paint.Style.FILL); paint.setColor(0xE6102226); c.drawCircle(x, y, 20 * dp, paint);
        paint.setColor(TEAL); paint.setTextAlign(Paint.Align.CENTER); paint.setTextSize(20 * dp); c.drawText("N", x, y + 7 * dp, paint);
        paint.setColor(ROSE); c.drawCircle(x, y - r, 4 * dp, paint);
        c.restore();
        drawPedal(c, false, brake >= 0); drawPedal(c, true, gas >= 0);
        circle(c, sideX(0), sideY(0), 26 * dp, "Derrape", 10.5f, hand >= 0 ? 0xE6FF7FA8 : 0x73000000, 0xFFFFFFFF);
        circle(c, sideX(1), sideY(1), 26 * dp, "Cámara", 10.5f, 0x73000000, 0xFFFFFFFF);
        circle(c, sideX(2), sideY(2), 26 * dp, "Luces", 11, car[4] > 0 ? 0xE64FE0C0 : 0x73000000, car[4] > 0 ? 0xFF0B1A1C : 0xFFFFFFFF);
        circle(c, sideX(3), sideY(3), 26 * dp, "Bajar", 11, 0x73000000, 0xFFFFFFFF);
        icon(c);
        // marchas: bajar, automática o manual, subir
        boolean man = car[8] > 0;
        circle(c, shiftX(-1), shiftY(), 26 * dp, "−", 30, down ? 0xE64FE0C0 : 0x73000000, 0xFFFFFFFF);
        circle(c, shiftX(1), shiftY(), 26 * dp, "+", 30, up ? 0xE64FE0C0 : 0x73000000, 0xFFFFFFFF);
        x = shiftX(0); y = shiftY(); box.set(x - 27 * dp, y - 26 * dp, x + 27 * dp, y + 26 * dp);
        paint.setColor(0x99060B0E); c.drawRoundRect(box, 12 * dp, 12 * dp, paint);
        paint.setColor(0xFFFFFFFF); paint.setTextSize(23 * dp); paint.setFakeBoldText(true); c.drawText(car[3] == 0 ? "P" : car[3] == 1 ? "R" : String.valueOf((int) car[7]), x, y + 3 * dp, paint); paint.setFakeBoldText(false);
        paint.setColor(man ? ROSE : TEAL); paint.setTextSize(10.5f * dp); c.drawText(man ? "Manual" : "Auto", x, y + 18 * dp, paint);
    }
    private float shiftX(int k) { return wheelX() + k * 62 * dp; }
    private float shiftY() { return getHeight() - 220 * dp; }

    @Override protected void onDraw(Canvas c) {
        if (driving) { drawCar(c); drawInfo(c); return; }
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
        if (near) { circle(c, bx(0), by(0) - 104 * dp, 42 * dp, "Subir", 15, 0xE64FE0C0, 0xFF0B1A1C); }
        else if (place[0] >= 1) { int q = (int) place[0]; circle(c, bx(0), by(0) - 104 * dp, 42 * dp, q == 1 ? "Abrir" : q == 2 ? "Cerrar" : q == 3 ? "Ascensor" : q == 5 ? "Comprar" : "Ya viene", q > 2 ? 13.5f : 15, q == 4 ? 0x99000000 : 0xE64FE0C0, q == 4 ? 0xFFFFFFFF : 0xFF0B1A1C); }
        if (panel()) drawPanel(c);
        drawInfo(c);
    }

    private void drawInfo(Canvas c) {
        drawMoney(c);
        paint.setStyle(Paint.Style.FILL);
        if (showInfo && !info.isEmpty()) {
            paint.setTextAlign(Paint.Align.LEFT); paint.setTextSize(11 * dp); float y = (note.isEmpty() ? 58 : 90) * dp;
            float left = (driving && wide() ? 192 : 16) * dp, room = (driving && wide() ? getWidth() * .5f : getWidth() - 94 * dp) - left;   // sin meterse debajo de los botones ni del retrovisor
            for (String l : info.split("\n")) while (!l.isEmpty()) {
                int n = paint.breakText(l, true, room, null);
                if (n < l.length()) { int s = l.lastIndexOf(' ', n); if (s > 0) n = s; }
                String part = l.substring(0, Math.max(1, n)); l = l.substring(part.length()).trim();
                paint.setColor(0x99000000); c.drawText(part, left + dp, y + dp, paint); paint.setColor(0xFFFFFFFF); c.drawText(part, left, y, paint); y += 15 * dp;
            }
        }
    }
}
