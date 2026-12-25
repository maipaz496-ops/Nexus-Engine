package com.nexus.engine;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

/** El plano de las dos ciudades (mapa.txt), dibujado con formas: queda nítido con cualquier aumento. Lo usan el minimapa y el mapa grande. */
final class CityMap {
    static final int[] TINT = {0xFF7FB2FF, 0xFF2FE3FF, 0xFFFFB02E, 0xFFFF4FB0, 0xFFFF5A46, 0xFFB085FF, 0xFF4FE79A};     // un color por distrito
    static final String[] SHOP = {"Ramen", "Juegos", "Ropa", "Farmacia", "Torre"};
    static final int[] SHOPS = {0xFFFF5A46, 0xFFB085FF, 0xFFFF7FA8, 0xFF4FE79A, 0xFF7FB2FF, 0xFFFFC65C};
    private final ArrayList<float[]> land = new ArrayList<>(), park = new ArrayList<>(), road = new ArrayList<>(), house = new ArrayList<>(), shop = new ArrayList<>(), stop = new ArrayList<>(), name = new ArrayList<>();
    private final ArrayList<String> names = new ArrayList<>();
    private float[] motorway, railway, circle;
    private final RectF r = new RectF();
    private final Path track = new Path();
    boolean ready;
    // lo que cambia: x, z, rumbo, manejando, auto x z, noche, adentro
    final float[] now = new float[8];
    float[] dots = new float[0];
    int dotCount;

    void load(File f) {
        try (BufferedReader in = new BufferedReader(new InputStreamReader(new FileInputStream(f), StandardCharsets.UTF_8))) {
            for (String l; (l = in.readLine()) != null; ) {
                String[] p = l.split(" ");
                float[] v = new float[p.length - 1];
                for (int i = 0; i < v.length; i++) try { v[i] = Float.parseFloat(p[i + 1]); } catch (NumberFormatException e) { v[i] = 0; }
                switch (p[0]) {
                    case "L": land.add(v); break; case "P": park.add(v); break; case "R": road.add(v); break;
                    case "B": house.add(new float[]{v[0], v[1], v[2], v[3], v[4], tint((v[0] + v[2]) / 2, (v[1] + v[3]) / 2)}); break;
                    case "K": shop.add(v); break; case "S": stop.add(v); break; case "O": circle = v; break;
                    case "M": motorway = v; break; case "T": railway = v; break;
                    case "D": name.add(v); names.add(p[4].replace('_', ' ')); break;
                    default: break;
                }
            }
            ready = true;
        } catch (IOException | RuntimeException e) { ready = false; }
    }
    /** El distrito de un punto, como City2::district. */
    static int tint(float x, float z) { return x < 1200 ? -1 : x < 1950 ? (z < 200 ? 3 : 4) : x < 2750 ? (z < -200 ? 0 : z < 200 ? 1 : 5) : z < 200 ? 2 : 6; }
    private static int mix(int a, int b, float t) { int o = 0; for (int s = 0; s < 32; s += 8) { int x = a >>> s & 255, y = b >>> s & 255; o |= (int) (x + (y - x) * t) << s; } return o; }
    private void loop(float[] v) {
        track.rewind(); float b = v[4];
        track.moveTo(v[0] + b, v[2]); track.lineTo(v[1] - b, v[2]); track.quadTo(v[1], v[2], v[1], v[2] + b); track.lineTo(v[1], v[3] - b); track.quadTo(v[1], v[3], v[1] - b, v[3]); track.lineTo(v[0] + b, v[3]); track.quadTo(v[0], v[3], v[0], v[3] - b); track.lineTo(v[0], v[2] + b); track.quadTo(v[0], v[2], v[0] + b, v[2]); track.close();
    }

    /** (cx, cy): punto de la pantalla donde cae (x, z); k: píxeles por metro; turn: giro en grados; reach: metros visibles; px: un punto de pantalla. */
    void draw(Canvas c, Paint p, float cx, float cy, float x, float z, float k, float turn, float reach, float dp, boolean big) {
        final float u = dp / k;                                                           // un dp en metros
        c.save(); c.translate(cx, cy); c.rotate(turn); c.scale(k, k); c.translate(-x, -z);
        p.setStyle(Paint.Style.FILL); p.setStrokeCap(Paint.Cap.BUTT);
        p.setColor(0xFF172030); for (float[] v : land) if (near(v, x, z, reach)) c.drawRect(v[0], v[1], v[2], v[3], p);
        p.setColor(0xFF1E4B3A); for (float[] v : park) if (near(v, x, z, reach)) { r.set(v[0], v[1], v[2], v[3]); c.drawRoundRect(r, 5, 5, p); }
        p.setColor(0xFF46526B); for (float[] v : road) if (near(v, x, z, reach)) c.drawRect(v[0], v[1], v[2], v[3], p);
        if (circle != null) { c.drawCircle(circle[0], circle[1], circle[2], p); p.setColor(0xFF1E4B3A); c.drawCircle(circle[0], circle[1], circle[3], p); }
        if (k > .55f * dp) {                                                                // línea del medio
            p.setColor(0x99FFD98A); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(Math.max(.35f, .7f * u));
            for (float[] v : road) if (near(v, x, z, reach)) { boolean h = v[2] - v[0] > v[3] - v[1]; if (h) c.drawLine(v[0], (v[1] + v[3]) / 2, v[2], (v[1] + v[3]) / 2, p); else c.drawLine((v[0] + v[2]) / 2, v[1], (v[0] + v[2]) / 2, v[3], p); }
            p.setStyle(Paint.Style.FILL);
        }
        for (float[] v : house) if (near(v, x, z, reach)) {
            float t = Math.min(1, v[4] / 230f); int d = (int) v[5], ink = d < 0 ? 0xFF8FA3C7 : TINT[d];
            p.setColor(mix(0xFF26304A, ink, .10f + .32f * t)); c.drawRect(v[0], v[1], v[2], v[3], p);
            if (k > .16f * dp) { p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(1.1f * u); p.setColor(mix(0xFF3B4869, ink, .35f + .5f * t)); c.drawRect(v[0], v[1], v[2], v[3], p); p.setStyle(Paint.Style.FILL); }
        }
        p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.ROUND);
        if (motorway != null && x > 700) { loop(motorway); p.setStrokeWidth(Math.max(9, 4.4f * u)); p.setColor(0xCC10151F); c.drawPath(track, p); p.setStrokeWidth(Math.max(6, 2.6f * u)); p.setColor(0xE6FFB02E); c.drawPath(track, p); }
        if (railway != null && x > 700) { loop(railway); p.setStrokeWidth(Math.max(4, 3.4f * u)); p.setColor(0xCC10151F); c.drawPath(track, p); p.setStrokeWidth(Math.max(1.6f, 1.5f * u)); p.setColor(0xFF2FE3FF); c.drawPath(track, p); }
        p.setStyle(Paint.Style.FILL);
        c.restore();
        // letras y señales: siempre derechas y del mismo tamaño
        double a = Math.toRadians(turn); float co = (float) Math.cos(a) * k, si = (float) Math.sin(a) * k;
        for (float[] v : shop) if ((v[2] > 4 || k > (big ? .5f : .7f) * dp) && Math.abs(v[0] - x) < reach && Math.abs(v[1] - z) < reach) icon(c, p, cx + (v[0] - x) * co - (v[1] - z) * si, cy + (v[0] - x) * si + (v[1] - z) * co, (int) v[2], (v[2] > 4 ? 9f : big ? 7f : 6.2f) * dp);
        for (float[] v : stop) if (Math.abs(v[0] - x) < reach && Math.abs(v[1] - z) < reach) { float sx = cx + (v[0] - x) * co - (v[1] - z) * si, sy = cy + (v[0] - x) * si + (v[1] - z) * co, q = 6 * dp; r.set(sx - q, sy - q, sx + q, sy + q); p.setColor(0xFF0B1420); c.drawRoundRect(r, 3 * dp, 3 * dp, p); p.setColor(0xFF2FE3FF); p.setTextAlign(Paint.Align.CENTER); p.setFakeBoldText(true); p.setTextSize(9.5f * dp); c.drawText("T", sx, sy + 3.4f * dp, p); p.setFakeBoldText(false); }
        for (int i = 0; i + 2 < dotCount; i += 3) {
            float X = dots[i] - x, Z = dots[i + 1] - z; if (Math.abs(X) > reach || Math.abs(Z) > reach) continue; float sx = cx + X * co - Z * si, sy = cy + X * si + Z * co; int t = (int) dots[i + 2];
            if (t == 2) { p.setColor(0x552FE3FF); c.drawCircle(sx, sy, 4.6f * dp, p); p.setColor(0xFF2FE3FF); c.drawCircle(sx, sy, 2.5f * dp, p); }
            else { p.setColor(0xCC0B1420); c.drawCircle(sx, sy, 3f * dp, p); p.setColor(t == 1 ? 0xFFFFD98A : 0xFFFFFFFF); c.drawCircle(sx, sy, 2f * dp, p); }
        }
        if (now[3] == 0) { float X = now[4] - x, Z = now[5] - z, d = (float) Math.hypot(X, Z), f = !big && d * k > reach * k * .7f ? 0 : 1; if (f > 0) { float sx = cx + X * co - Z * si, sy = cy + X * si + Z * co; r.set(sx - 6 * dp, sy - 6 * dp, sx + 6 * dp, sy + 6 * dp); p.setColor(0xFFFF7FA8); c.drawRoundRect(r, 4 * dp, 4 * dp, p); p.setColor(0xFF2A0D18); r.set(sx - 4 * dp, sy - .5f * dp, sx + 4 * dp, sy + 2.5f * dp); c.drawRoundRect(r, 1.4f * dp, 1.4f * dp, p); r.set(sx - 2.6f * dp, sy - 3 * dp, sx + 2.6f * dp, sy + .5f * dp); c.drawRoundRect(r, 1.3f * dp, 1.3f * dp, p); } }
        if (big) for (int i = 0; i < names.size(); i++) { float[] v = name.get(i); float sx = cx + (v[0] - x) * co - (v[1] - z) * si, sy = cy + (v[0] - x) * si + (v[1] - z) * co; p.setTextAlign(Paint.Align.CENTER); p.setFakeBoldText(true); p.setTextSize(15 * dp); String s = names.get(i).toUpperCase(); float w = p.measureText(s) / 2 + 10 * dp; r.set(sx - w, sy - 16 * dp, sx + w, sy + 8 * dp); p.setColor(0xD90B1420); c.drawRoundRect(r, 12 * dp, 12 * dp, p); p.setColor(TINT[i % TINT.length]); c.drawText(s, sx, sy + 1.5f * dp, p); p.setFakeBoldText(false); }
    }
    private static boolean near(float[] v, float x, float z, float d) { return v[2] > x - d && v[0] < x + d && v[3] > z - d && v[1] < z + d; }

    /** Disco de color con un dibujo adentro: tazón, joystick, remera, cruz, edificio. */
    void icon(Canvas c, Paint p, float x, float y, int kind, float q) {
        p.setStyle(Paint.Style.FILL); p.setColor(0xE60B1420); c.drawCircle(x, y, q * 1.18f, p); p.setColor(SHOPS[kind]); c.drawCircle(x, y, q, p); p.setColor(0xFF10151F); float s = q * .1f;
        if (kind == 0) { r.set(x - 5.4f * s, y - 5 * s, x + 5.4f * s, y + 5 * s); c.drawArc(r, 0, 180, true, p); c.drawRect(x - 2 * s, y + 4 * s, x + 2 * s, y + 5.6f * s, p); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(1.2f * s); c.drawLine(x - 1.5f * s, y - 1 * s, x + 4 * s, y - 6 * s, p); c.drawLine(x + .8f * s, y - 1 * s, x + 5.6f * s, y - 4.8f * s, p); p.setStyle(Paint.Style.FILL); }
        else if (kind == 1) { c.drawCircle(x, y - 3.4f * s, 2.3f * s, p); c.drawRect(x - .8f * s, y - 2 * s, x + .8f * s, y + 3 * s, p); r.set(x - 5 * s, y + 2 * s, x + 5 * s, y + 5.4f * s); c.drawRoundRect(r, 1.4f * s, 1.4f * s, p); }
        else if (kind == 2) { track.rewind(); track.moveTo(x - 2 * s, y - 5 * s); track.lineTo(x - 6 * s, y - 2.6f * s); track.lineTo(x - 4.6f * s, y); track.lineTo(x - 3 * s, y - 1 * s); track.lineTo(x - 3 * s, y + 5 * s); track.lineTo(x + 3 * s, y + 5 * s); track.lineTo(x + 3 * s, y - 1 * s); track.lineTo(x + 4.6f * s, y); track.lineTo(x + 6 * s, y - 2.6f * s); track.lineTo(x + 2 * s, y - 5 * s); track.quadTo(x, y - 2.8f * s, x - 2 * s, y - 5 * s); track.close(); c.drawPath(track, p); }
        else if (kind == 3) { c.drawRect(x - 1.7f * s, y - 5 * s, x + 1.7f * s, y + 5 * s, p); c.drawRect(x - 5 * s, y - 1.7f * s, x + 5 * s, y + 1.7f * s, p); }
        else if (kind == 5) { r.set(x - 6 * s, y - .8f * s, x + 6 * s, y + 3 * s); c.drawRoundRect(r, 1.6f * s, 1.6f * s, p); track.rewind(); track.moveTo(x - 4.4f * s, y); track.lineTo(x - 2.4f * s, y - 3.8f * s); track.lineTo(x + 2 * s, y - 3.8f * s); track.lineTo(x + 4.2f * s, y); track.close(); c.drawPath(track, p); c.drawCircle(x - 3.3f * s, y + 3.2f * s, 1.5f * s, p); c.drawCircle(x + 3.3f * s, y + 3.2f * s, 1.5f * s, p); }
        else { c.drawRect(x - 3 * s, y - 5.4f * s, x + 3 * s, y + 5.4f * s, p); p.setColor(SHOPS[4]); for (int i = 0; i < 3; i++) { c.drawRect(x - 1.9f * s, y + (-4 + i * 3) * s, x - .5f * s, y + (-2.4f + i * 3) * s, p); c.drawRect(x + .5f * s, y + (-4 + i * 3) * s, x + 1.9f * s, y + (-2.4f + i * 3) * s, p); } }
    }
    /** La flecha del jugador. */
    void arrow(Canvas c, Paint p, float x, float y, float deg, float q) {
        c.save(); c.rotate(deg, x, y); track.rewind(); track.moveTo(x, y - q); track.lineTo(x + q * .72f, y + q * .8f); track.lineTo(x, y + q * .42f); track.lineTo(x - q * .72f, y + q * .8f); track.close();
        p.setStyle(Paint.Style.STROKE); p.setStrokeJoin(Paint.Join.ROUND); p.setStrokeWidth(q * .42f); p.setColor(0xFF0B1420); c.drawPath(track, p); p.setStyle(Paint.Style.FILL); p.setColor(0xFFFFFFFF); c.drawPath(track, p); c.restore();
    }
}
