package com.nexus.engine;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import java.util.Locale;

/** Configuración provisoria: sube desde abajo y el parque sigue corriendo arriba, para comparar gráficos y rendimiento en vivo. */
final class SettingsPanel extends LinearLayout {
    private static final int BLUE = 0xFF1F6FD6, INK = 0xFF14233A, SOFT = 0xFFE8EEF6, GREY = 0xFF4A5A72;
    private static final String[] TABS = {"Gráficos", "Sonido", "Controles", "Mundo"};
    private static final String[] MODES = {"Fluido", "Medio", "Nítido", "Máximo"};
    private static final String[] NOTES = {"Más fps, menos detalle", "La resolución se ajusta sola", "Siempre en resolución completa", "Reflejos y brillos. Puede ir lento"};
    private interface Set { void to(float v); }
    private interface Show { String of(float v); }

    private final float dp;
    private final Controls controls;
    private final SharedPreferences prefs;
    private final TextView[] tabs = new TextView[TABS.length];
    private final LinearLayout body;
    private final ScrollView scroll;
    private int tab;

    SettingsPanel(Context c, Controls controls) {
        super(c);
        this.controls = controls;
        dp = getResources().getDisplayMetrics().density;
        prefs = c.getSharedPreferences("ajustes", Context.MODE_PRIVATE);
        setOrientation(VERTICAL);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(0xFFFFFFFF);
        bg.setCornerRadii(new float[]{px(24), px(24), px(24), px(24), 0, 0, 0, 0});
        setBackground(bg);
        setPadding(px(18), px(14), px(18), px(14));
        setClickable(true);                                // los toques del panel no mueven la cámara
        setVisibility(GONE);

        LinearLayout head = new LinearLayout(c);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = text("Configuración", 21, INK, true);
        head.addView(title, new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
        TextView done = button("Listo", INK, 0xFFFFFFFF, 22);
        done.setPadding(px(20), 0, px(20), 0);
        done.setOnClickListener(v -> toggle());
        head.addView(done, new LayoutParams(LayoutParams.WRAP_CONTENT, px(44)));
        addView(head);

        LinearLayout row = new LinearLayout(c);
        for (int i = 0; i < TABS.length; i++) {
            final int k = i;
            tabs[i] = button(TABS[i], SOFT, INK, 12);
            tabs[i].setOnClickListener(v -> open(k));
            LayoutParams p = new LayoutParams(0, px(46), 1);
            if (i > 0) p.leftMargin = px(6);
            row.addView(tabs[i], p);
        }
        addView(row, below(12));

        body = new LinearLayout(c);
        body.setOrientation(VERTICAL);
        scroll = new ScrollView(c) {                       // nunca más de medio alto de pantalla: el parque tiene que verse
            @Override protected void onMeasure(int w, int h) {
                super.onMeasure(w, MeasureSpec.makeMeasureSpec(Math.max(px(110), getResources().getDisplayMetrics().heightPixels / 2 - px(130)), MeasureSpec.AT_MOST));
            }
        };
        scroll.addView(body);
        addView(scroll, below(8));
        controls.showInfo = prefs.getBoolean("datos", true);
        controls.lookSpeed = camera(prefs.getFloat("camara", .5f));
        controls.stickScale = stick(prefs.getFloat("joystick", .5f));
    }

    /** Manda al motor lo guardado (al abrir el juego y con cada cambio). */
    void apply() {
        Native.graphics(prefs.getInt("detalle", 1), prefs.getBoolean("sombras", true), prefs.getFloat("nitidez", .7f));
        Native.volume(prefs.getFloat("volumen", .8f)); Native.weather(prefs.getInt("clima", 0));
    }

    boolean isOpen() { return getVisibility() == VISIBLE; }
    void toggle() { if (isOpen()) setVisibility(GONE); else { open(tab); setVisibility(VISIBLE); } }

    private void open(int k) {
        if (k != tab) scroll.scrollTo(0, 0);
        tab = k;
        for (int i = 0; i < tabs.length; i++) { tabs[i].setBackground(round(i == k ? BLUE : SOFT, 12, 0)); tabs[i].setTextColor(i == k ? 0xFFFFFFFF : INK); }
        body.removeAllViews();
        if (k == 0) {
            int now = prefs.getInt("detalle", 1);
            for (int i = 0; i < MODES.length; i++) {
                final int m = i;
                LinearLayout o = new LinearLayout(getContext());
                o.setGravity(Gravity.CENTER_VERTICAL);
                o.setPadding(px(14), 0, px(14), 0);
                o.setBackground(round(i == now ? 0xFFEAF2FD : 0xFFFFFFFF, 12, i == now ? BLUE : 0xFFD3DCE8));
                o.addView(text(MODES[i], 16, INK, true), new LayoutParams(px(76), LayoutParams.WRAP_CONTENT));
                TextView n = text(NOTES[i], 13, GREY, false);
                n.setGravity(Gravity.END);
                o.addView(n, new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
                o.setOnClickListener(v -> { prefs.edit().putInt("detalle", m).apply(); apply(); open(0); });
                LayoutParams p = below(8);
                p.height = px(48);
                body.addView(o, p);
            }
            toggleRow("Sombras", "sombras", v -> apply());
            slider("Nitidez", "nitidez", .7f, SettingsPanel::percent, v -> apply());
            toggleRow("Mostrar fps y datos", "datos", v -> { controls.showInfo = v > 0; controls.invalidate(); });
        } else if (k == 1) {
            slider("Volumen", "volumen", .8f, SettingsPanel::percent, v -> apply());
        } else if (k == 2) {
            slider("Velocidad de la cámara", "camara", .5f, SettingsPanel::percent, v -> controls.lookSpeed = camera(v));
            slider("Tamaño del joystick", "joystick", .5f, SettingsPanel::percent, v -> { controls.stickScale = stick(v); controls.invalidate(); });
        } else {
            String[] sky = {"Cambia solo", "Despejado", "Nublado", "Lluvia", "Tormenta"}; int now = prefs.getInt("clima", 0);
            body.addView(text("Clima", 16, INK, false), below(12)); LinearLayout row = new LinearLayout(getContext());
            for (int i = 0; i < sky.length; i++) { final int w = i; TextView b = button(sky[i], i == now ? BLUE : SOFT, i == now ? 0xFFFFFFFF : INK, 12); b.setTextSize(12); b.setOnClickListener(v -> { prefs.edit().putInt("clima", w).apply(); Native.weather(w); open(3); }); LayoutParams p = new LayoutParams(0, px(44), i == 0 ? 1.25f : 1); if (i > 0) p.leftMargin = px(5); row.addView(b, p); }
            body.addView(row, below(8));
            bar("Hora del día", Native.hour() / 24f, SettingsPanel::clock, v -> Native.setHour(Math.min(v * 24f, 23.95f)));
        }
    }

    private static float camera(float v) { return (float) Math.pow(3, v * 2 - 1); }     // de un tercio al triple
    private static float stick(float v) { return .7f + .6f * v; }
    private static String percent(float v) { return Math.round(v * 100) + " %"; }
    private static String clock(float v) { int m = Math.min(1437, Math.round(v * 1440)); return String.format(Locale.ROOT, "%02d:%02d", m / 60, m % 60); }

    private void slider(String name, String key, float def, Show show, Set set) { bar(name, prefs.getFloat(key, def), show, v -> { prefs.edit().putFloat(key, v).apply(); set.to(v); }); }

    private void bar(String name, float value, Show show, Set set) {
        LinearLayout top = new LinearLayout(getContext());
        top.addView(text(name, 16, INK, false), new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
        final TextView val = text(show.of(value), 16, INK, true);
        top.addView(val);
        body.addView(top, below(14));
        SeekBar s = new SeekBar(getContext());
        s.setMax(100);
        s.setProgress(Math.round(value * 100));
        s.setContentDescription(name);
        s.setProgressTintList(ColorStateList.valueOf(BLUE));
        s.setThumbTintList(ColorStateList.valueOf(BLUE));
        s.setPadding(px(12), px(8), px(12), px(8));
        s.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar b, int p, boolean user) { if (user) { val.setText(show.of(p / 100f)); set.to(p / 100f); } }
            @Override public void onStartTrackingTouch(SeekBar b) {}
            @Override public void onStopTrackingTouch(SeekBar b) {}
        });
        body.addView(s, new LayoutParams(LayoutParams.MATCH_PARENT, px(40)));
    }

    private void toggleRow(String name, String key, Set set) {
        LinearLayout r = new LinearLayout(getContext());
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.addView(text(name, 16, INK, false), new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
        final TextView b = button("", SOFT, INK, 12);
        final Runnable paint = () -> { boolean on = prefs.getBoolean(key, true); b.setText(on ? "Sí" : "No"); b.setTextColor(on ? 0xFFFFFFFF : INK); b.setBackground(round(on ? BLUE : SOFT, 12, 0)); };
        paint.run();
        r.addView(b, new LayoutParams(px(64), px(40)));
        r.setOnClickListener(v -> { boolean on = !prefs.getBoolean(key, true); prefs.edit().putBoolean(key, on).apply(); paint.run(); set.to(on ? 1 : 0); });
        LayoutParams p = below(10);
        p.height = px(48);
        body.addView(r, p);
    }

    private TextView text(String s, float size, int color, boolean bold) {
        TextView t = new TextView(getContext());
        t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }
    private TextView button(String s, int bg, int fg, int radius) { TextView t = text(s, 14, fg, true); t.setGravity(Gravity.CENTER); t.setSingleLine(true); t.setBackground(round(bg, radius, 0)); return t; }
    private GradientDrawable round(int color, int radius, int line) { GradientDrawable d = new GradientDrawable(); d.setColor(color); d.setCornerRadius(px(radius)); if (line != 0) d.setStroke(px(2), line); return d; }
    private LayoutParams below(int gap) { LayoutParams p = new LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT); p.topMargin = px(gap); return p; }
    private int px(float v) { return Math.round(v * dp); }
}
