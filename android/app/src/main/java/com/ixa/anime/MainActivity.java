package com.ixa.anime;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.*;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.res.AssetManager;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.graphics.ImageDecoder;
import android.graphics.PixelFormat;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaMetadataRetriever;
import android.net.Uri;
import android.opengl.GLSurfaceView;
import android.os.*;
import android.provider.DocumentsContract;
import android.text.InputType;
import android.view.*;
import android.widget.EditText;
import android.widget.FrameLayout;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import org.videolan.libvlc.LibVLC;
import org.videolan.libvlc.Media;
import org.videolan.libvlc.MediaPlayer;
import org.videolan.libvlc.interfaces.IMedia;
import org.videolan.libvlc.util.VLCVideoLayout;

/** What only Android can do for the app: the surfaces, folders, pictures, network and video. The screens are C# (app/), drawn by the C++ engine (core/). */
public final class MainActivity extends Activity implements GLSurfaceView.Renderer {
    static native boolean nSurface(byte[] assets, byte[] data);
    static native boolean nFrame(float w, float h, float d, float dt, float l, float t, float r, float b);
    static native void nTouch(int phase, float x, float y);
    static native void nEvent(int type, double a, double b, byte[] s);
    static native boolean nBack();
    static native void nPhoto(byte[] key, Bitmap b);
    static native byte[] nList(byte[] body, byte[] at);
    static native byte[] nEscape(byte[] url);
    static native boolean nIsS3(byte[] url);
    static native byte[] nSign(byte[] url, byte[] user, byte[] key, long now);
    static native byte[] nListS3(byte[] url, byte[] user, byte[] key, long now, byte[] more);
    static native byte[] nObjects(byte[] xml, byte[] url);
    static { System.loadLibrary("ixa"); }

    // numbers of app/Host.cs
    static final int E_FILE = 10, E_SCANEND = 11, E_PICKED = 12, E_FETCHED = 13, E_SAVED = 14, E_ANSWER = 15, E_PLAYING = 20, E_ENDED = 21, E_TRACKS = 22, E_BROKEN = 23, E_TAGS = 32, E_ROOT = 40, E_SLEEP = 50;
    static MainActivity on; static LibVLC vlc;
    static final Handler main = new Handler(Looper.getMainLooper()); static final ExecutorService work = Executors.newFixedThreadPool(3), files = Executors.newSingleThreadExecutor();
    GLSurfaceView gl; FrameLayout root; VLCVideoLayout layout; MediaPlayer player; ParcelFileDescriptor fd; boolean attached, landscape; int kind; String photo = ""; float il, it, ir, ib; volatile int w = 1, h = 1; long last; boolean moving; AudioFocusRequest focus; float speed = 1; File subs;

    static byte[] u(String s) { return s.getBytes(StandardCharsets.UTF_8); }
    /** Any thread: something happened, the screens should know. */
    static void say(int t, double a, double b, String s) { final MainActivity m = on; if (m == null) return; m.gl.queueEvent(() -> nEvent(t, a, b, u(s))); m.gl.requestRender(); }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); on = this; root = new FrameLayout(this); layout = new VLCVideoLayout(this); layout.setVisibility(View.GONE); root.addView(layout, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        gl = new GLSurfaceView(this); gl.setEGLContextClientVersion(3); gl.setEGLConfigChooser(8, 8, 8, 8, 0, 0); gl.getHolder().setFormat(PixelFormat.TRANSLUCENT); gl.setZOrderOnTop(true); gl.setPreserveEGLContextOnPause(true); gl.setRenderer(this); gl.setRenderMode(GLSurfaceView.RENDERMODE_WHEN_DIRTY); root.addView(gl, new FrameLayout.LayoutParams(-1, -1)); setContentView(root);
        gl.setOnTouchListener((v, e) -> { int a = e.getActionMasked(); int p = a == MotionEvent.ACTION_DOWN ? 0 : a == MotionEvent.ACTION_MOVE ? 1 : a == MotionEvent.ACTION_UP ? 2 : a == MotionEvent.ACTION_CANCEL || a == MotionEvent.ACTION_POINTER_DOWN ? 3 : -1; if (p >= 0) { float x = e.getX(), y = e.getY(); gl.queueEvent(() -> nTouch(p, x, y)); gl.requestRender(); } return true; });
        root.setOnApplyWindowInsetsListener((v, i) -> { insets(i); return i; }); test(getIntent());
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); test(i); }
    /** Only in the test build: takes a folder of the app itself as if it had been chosen, so the emulator can play something. */
    void test(Intent i) { String d = i.getStringExtra("prueba"); if (d == null || (getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) == 0) return; main.postDelayed(() -> { File dir = new File(getFilesDir(), d); File[] l = dir.listFiles(); if (l == null) return; Arrays.sort(l); int k = d.startsWith("musica") ? 1 : 0; for (File f : l) say(E_FILE, k, f.length(), Uri.fromFile(f) + "\t" + f.getName() + "\t" + (k == 1 ? "Serie de prueba" : d)); say(E_SCANEND, k, 0, ""); }, 2500); }
    void insets(WindowInsets i) { DisplayCutout c = i.getDisplayCutout(); il = Math.max(landscape ? 0 : i.getSystemWindowInsetLeft(), c == null ? 0 : c.getSafeInsetLeft()); it = Math.max(landscape ? 0 : i.getSystemWindowInsetTop(), c == null ? 0 : c.getSafeInsetTop()); ir = Math.max(landscape ? 0 : i.getSystemWindowInsetRight(), c == null ? 0 : c.getSafeInsetRight()); ib = landscape ? 0 : i.getSystemWindowInsetBottom(); gl.requestRender(); }

    // ---- drawing: a frame is made only while something moves
    @Override public void onSurfaceCreated(javax.microedition.khronos.opengles.GL10 g, javax.microedition.khronos.egl.EGLConfig c) { File a = new File(getFilesDir(), "letras"); unpack(a); File d = new File(getFilesDir(), "ixa"); d.mkdirs(); nSurface(u(a.getPath()), u(d.getPath())); }
    @Override public void onSurfaceChanged(javax.microedition.khronos.opengles.GL10 g, int a, int b) { w = a; h = b; }
    @Override public void onDrawFrame(javax.microedition.khronos.opengles.GL10 g) { long t = System.nanoTime(); float dt = moving ? Math.min((t - last) / 1e9f, .05f) : 1 / 60f; last = t; float dens = getResources().getDisplayMetrics().density, small = Math.min(w, h); float d = small / dens < 600 ? small / 411f : dens; moving = nFrame(w, h, d, dt, il, it, ir, ib); if (moving) gl.requestRender(); }
    void unpack(File to) { try { long v = getPackageManager().getPackageInfo(getPackageName(), 0).lastUpdateTime; File mark = new File(to, "v" + v); if (mark.exists()) return; to.mkdirs(); AssetManager m = getAssets(); for (String n : m.list("")) if (n.endsWith(".ttf")) try (InputStream i = m.open(n); OutputStream o = new FileOutputStream(new File(to, n))) { copy(i, o); } mark.createNewFile(); } catch (Exception e) { android.util.Log.e("IXA", "letras", e); } }
    static void copy(InputStream i, OutputStream o) throws IOException { byte[] b = new byte[65536]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); }

    // ---- what the screens ask for. Called on the thread of the surface
    static void call(int op, float a, float b, byte[] raw) {
        final String s = new String(raw, StandardCharsets.UTF_8); final MainActivity m = on; if (m == null) return; String[] p = s.split("\t", -1);
        switch (op) {
            case 4: work.execute(() -> m.fetch((int) a, s)); break; case 5: work.execute(() -> m.decode((int) a, p[0], p[1])); break; case 20: work.execute(() -> m.save((int) a, p[0], p[1])); break; case 14: if (s.startsWith("http")) work.execute(() -> Server.scan(m, (int) a, s)); else files.execute(() -> m.scan((int) a, s)); break;
            case 16: if (a < 0) { if (!s.startsWith("http")) files.execute(() -> m.tags(s)); break; }
            default: main.post(() -> m.act(op, a, b, p, s)); }
    }
    void act(int op, float a, float b, String[] p, String s) {
        try { switch (op) {
            case 1: kind = (int) a; startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION), 1); break;
            case 2: kind = (int) a; startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true).putExtra(Intent.EXTRA_MIME_TYPES, kind == 1 ? new String[] { "audio/*", "application/ogg" } : new String[] { "video/*", "application/x-matroska", "application/octet-stream" }), 2); break;
            case 3: photo = s; startActivityForResult(Build.VERSION.SDK_INT >= 33 ? new Intent(android.provider.MediaStore.ACTION_PICK_IMAGES).setType("image/*") : new Intent(Intent.ACTION_GET_CONTENT).setType("image/*"), 3); break;
            case 6: play(a, p[0]); break; case 7: if (player != null) { if (a > 0) player.pause(); else { hold(true); player.play(); } } break; case 8: if (player != null) player.setTime((long) (a * 1000)); break; case 9: stop(); break; case 10: if (player != null) { int id = Math.round(b); if (a > 0) player.setSpuTrack(id); else player.setAudioTrack(id); } break; case 11: speed = a; if (player != null) player.setRate(a); break;
            case 12: prompt(p[0], p[1], p.length > 2 ? p[2] : ""); break; case 13: turn(a > 0); break; case 15: gl.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP); break;
            case 16: if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED && !getPreferences(0).getBoolean("aviso", false)) { getPreferences(0).edit().putBoolean("aviso", true).apply(); requestPermissions(new String[] { "android.permission.POST_NOTIFICATIONS" }, 9); } startForegroundService(new Intent(this, MusicService.class).setAction("toca").putExtra("uri", p[0]).putExtra("titulo", p[1]).putExtra("artista", p[2])); break;
            case 17: MusicService.pause(a > 0); break; case 18: MusicService.seek(a); break; case 21: MusicService.end(); break;
            case 23: Server.ask(this, (int) a, "", "", ""); break; case 24: if (s.startsWith("http")) Server.leave(this, s); break;
            case 22: { View v = getWindow().getDecorView(); int f = v.getSystemUiVisibility() & ~(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR); v.setSystemUiVisibility(a > 0 ? f | View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR : f); break; } } }
        catch (ActivityNotFoundException e) { new AlertDialog.Builder(this).setMessage("Tu teléfono no tiene una app para elegir archivos.").setPositiveButton("Entendido", null).show(); }
    }
    void prompt(String id, String title, String value) {
        EditText t = new EditText(this); t.setText(value); t.setSelection(value.length()); t.setSingleLine(true); t.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES); int q = (int) (22 * getResources().getDisplayMetrics().density); FrameLayout f = new FrameLayout(this); f.setPadding(q, q / 3, q, 0); f.addView(t);
        AlertDialog d = new AlertDialog.Builder(this).setTitle(title).setView(f).setPositiveButton("Listo", (x, y) -> say(E_ANSWER, 0, 0, id + "\t" + t.getText().toString().replace('\t', ' '))).setNegativeButton("Cancelar", null).create(); d.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_VISIBLE); d.show(); t.requestFocus();
    }
    void turn(boolean land) {
        landscape = land; setRequestedOrientation(land ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : ActivityInfo.SCREEN_ORIENTATION_PORTRAIT); View v = getWindow().getDecorView(); int base = View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION, light = v.getSystemUiVisibility() & (View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        v.setSystemUiVisibility(base | light | (land ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY : 0)); if (land) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); root.requestApplyInsets();
    }

    // ---- folders
    @Override protected void onActivityResult(int q, int r, Intent i) {
        super.onActivityResult(q, r, i); if (r != RESULT_OK || i == null) return; ContentResolver c = getContentResolver();
        if (q == 1 && i.getData() != null) { Uri t = i.getData(); c.takePersistableUriPermission(t, Intent.FLAG_GRANT_READ_URI_PERMISSION); String id = DocumentsContract.getTreeDocumentId(t); String n = id.substring(Math.max(id.lastIndexOf('/'), id.lastIndexOf(':')) + 1); say(E_ROOT, kind, 0, t + "\t" + (n.isEmpty() ? "Memoria" : n)); }
        else if (q == 2) { List<Uri> l = new ArrayList<>(); ClipData d = i.getClipData(); if (d != null) for (int k = 0; k < d.getItemCount(); k++) l.add(d.getItemAt(k).getUri()); else if (i.getData() != null) l.add(i.getData()); int k0 = kind; files.execute(() -> { for (Uri u : l) { try { c.takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (SecurityException e) { continue; } try (Cursor k = c.query(u, new String[] { "_display_name", "_size" }, null, null, null)) { if (k != null && k.moveToFirst()) say(E_FILE, k0, k.getLong(1), u + "\t" + k.getString(0).replace('\t', ' ') + "\t"); } catch (Exception e) { android.util.Log.w("IXA", "archivo", e); } } say(E_SCANEND, k0, 0, ""); }); }
        else if (q == 3 && i.getData() != null) { Uri u = i.getData(); String key = photo; work.execute(() -> { try { File dir = new File(getFilesDir(), "ixa"); String n = key + "-" + System.currentTimeMillis() + ".jpg"; Bitmap b = picture(ImageDecoder.createSource(c, u), key.equals("avatar") ? 700 : 1700); try (OutputStream o = new FileOutputStream(new File(dir, n))) { b.compress(Bitmap.CompressFormat.JPEG, 92, o); } for (File f : dir.listFiles()) if (f.getName().startsWith(key + "-") && !f.getName().equals(n)) f.delete(); say(E_PICKED, 0, 0, key + "\t" + n); } catch (Exception e) { android.util.Log.e("IXA", "foto", e); } }); }
    }
    static final java.util.regex.Pattern SEASON = java.util.regex.Pattern.compile("(?i)(temporada|season|s|t) ?\\d{1,2}|\\d{1,2}(ª|a|st|nd|rd|th)? ?(temporada|season)");
    void scan(int k, String root) { try { Uri t = Uri.parse(root); String id = DocumentsContract.getTreeDocumentId(t); int[] left = { 20000 }; walk(k, t, id, id.substring(Math.max(id.lastIndexOf('/'), id.lastIndexOf(':')) + 1), 0, left); } catch (Exception e) { android.util.Log.w("IXA", "carpeta " + root, e); } say(E_SCANEND, k, 0, root); }
    void walk(int k, Uri t, String id, String folder, int deep, int[] left) {
        if (deep > 8) return; List<String[]> in = new ArrayList<>();
        try (Cursor c = getContentResolver().query(DocumentsContract.buildChildDocumentsUriUsingTree(t, id), new String[] { "document_id", "_display_name", "mime_type", "_size" }, null, null, null)) { while (c != null && c.moveToNext() && left[0]-- > 0) { String n = c.getString(1).replace('\t', ' '); if (n.startsWith(".")) continue; if (DocumentsContract.Document.MIME_TYPE_DIR.equals(c.getString(2))) in.add(new String[] { c.getString(0), n }); else say(E_FILE, k, c.getLong(3), DocumentsContract.buildDocumentUriUsingTree(t, c.getString(0)) + "\t" + n + "\t" + folder); } }
        for (String[] d : in) walk(k, t, d[0], SEASON.matcher(d[1]).matches() ? folder + " " + d[1] : d[1], deep + 1, left);
    }
    void tags(String uri) { MediaMetadataRetriever r = new MediaMetadataRetriever(); try { r.setDataSource(this, Uri.parse(uri)); String l = r.extractMetadata(9); say(E_TAGS, 0, 0, uri + "\t" + tag(r, 7) + "\t" + tag(r, 2) + "\t" + tag(r, 1) + "\t" + (l == null ? 0 : Long.parseLong(l) / 1000)); } catch (Exception e) { android.util.Log.w("IXA", "cancion"); } finally { try { r.release(); } catch (Exception e) { } } }
    static String tag(MediaMetadataRetriever r, int k) { String s = r.extractMetadata(k); return s == null ? "" : s.replace('\t', ' ').replace('\n', ' ').trim(); }

    // ---- pictures and network
    static Bitmap picture(ImageDecoder.Source s, int max) throws IOException { return ImageDecoder.decodeBitmap(s, (d, i, x) -> { d.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE); int w = i.getSize().getWidth(), h = i.getSize().getHeight(); float k = Math.min(1f, max / (float) Math.max(w, h)); d.setTargetSize(Math.max(1, Math.round(w * k)), Math.max(1, Math.round(h * k))); }); }
    void decode(int max, String key, String path) { try { Bitmap b = picture(ImageDecoder.createSource(new File(path)), max); gl.queueEvent(() -> { nPhoto(u(key), b); b.recycle(); }); gl.requestRender(); } catch (Exception e) { android.util.Log.w("IXA", "no se pudo leer " + path); } }
    static HttpURLConnection open(String url) throws IOException { HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(); c.setConnectTimeout(12000); c.setReadTimeout(20000); c.setRequestProperty("User-Agent", "IXA-Anime/1.0 (https://github.com/maipaz496-ops/Nexus-Engine; app personal Android)"); c.setRequestProperty("Accept-Language", "es"); return c; }
    void fetch(int id, String s) { int n = s.indexOf('\n'); String url = s.substring(0, n), body = s.substring(n + 1); int st = 0; String out = ""; try { HttpURLConnection c = open(url); if (!body.isEmpty()) { c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json"); c.setRequestProperty("Accept", "application/json"); try (OutputStream o = c.getOutputStream()) { o.write(u(body)); } } st = c.getResponseCode(); try (InputStream i = st < 400 ? c.getInputStream() : c.getErrorStream()) { ByteArrayOutputStream o = new ByteArrayOutputStream(); if (i != null) copy(i, o); out = o.toString("UTF-8"); } } catch (Exception e) { android.util.Log.w("IXA", "red: " + e); } android.util.Log.i("IXA", "red " + st + " " + out.length() + " " + url.substring(0, Math.min(40, url.length()))); say(E_FETCHED, id, st, out); }
    void save(int id, String url, String path) { boolean ok = false; File t = new File(path + ".parte"); try { t.getParentFile().mkdirs(); HttpURLConnection c = open(url); if (c.getResponseCode() == 200) { try (InputStream i = c.getInputStream(); OutputStream o = new FileOutputStream(t)) { copy(i, o); } ok = t.renameTo(new File(path)); } } catch (Exception e) { android.util.Log.w("IXA", "portada: " + e); } android.util.Log.i("IXA", "portada " + ok); say(E_SAVED, id, ok ? 1 : 0, ""); }

    // ---- video: libVLC, because anime comes in MKV with styled subtitles and 10 bit
    static LibVLC vlc(Context c) { if (vlc == null) vlc = new LibVLC(c.getApplicationContext(), new ArrayList<>(Arrays.asList("--sub-language=spa,es,lat", "--avcodec-skiploopfilter=1", "--audio-time-stretch", "--no-sub-autodetect-file"))); return vlc; }
    boolean hold(boolean on) { AudioManager m = getSystemService(AudioManager.class); if (focus == null) focus = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build()).setOnAudioFocusChangeListener(f -> { if (f < 0 && player != null && player.isPlaying()) player.pause(); }).build(); if (on) return m.requestAudioFocus(focus) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED; m.abandonAudioFocusRequest(focus); return true; }
    void play(float at, String uri) {
        if (player != null) end(); hold(true); speed = 1; layout.setVisibility(View.VISIBLE); player = new MediaPlayer(vlc(this)); final MediaPlayer me = player; attach();
        final boolean far = uri.startsWith("http"); Media md; if (far) { md = Server.media(this, uri); } else { try { fd = getContentResolver().openFileDescriptor(Uri.parse(uri), "r"); } catch (Exception e) { say(E_BROKEN, 0, 0, "El archivo ya no está en esa carpeta, o la app perdió el permiso para leerlo."); return; } md = new Media(vlc(this), fd.getFileDescriptor()); }
        md.setHWDecoderEnabled(true, false); if (at > 1) md.addOption(":start-time=" + String.format(Locale.US, "%.1f", at)); player.setMedia(md); md.release();
        player.setEventListener(e -> { if (me != player) return; switch (e.type) {
            case MediaPlayer.Event.Playing: android.util.Log.i("IXA", "video " + me.getLength()); say(E_PLAYING, me.getTime() / 1e3, me.getLength() / 1e3, "sigue"); tracks(); if (subs != null) { me.addSlave(IMedia.Slave.Type.Subtitle, Uri.fromFile(subs), true); subs = null; } break; case MediaPlayer.Event.Paused: say(E_PLAYING, me.getTime() / 1e3, me.getLength() / 1e3, "pausa"); break;
            case MediaPlayer.Event.TimeChanged: say(E_PLAYING, e.getTimeChanged() / 1e3, me.getLength() / 1e3, ""); break; case MediaPlayer.Event.Buffering: if (e.getBuffering() < 100) say(E_PLAYING, me.getTime() / 1e3, me.getLength() / 1e3, "espera"); break;
            case MediaPlayer.Event.ESAdded: case MediaPlayer.Event.ESDeleted: case MediaPlayer.Event.ESSelected: tracks(); break; case MediaPlayer.Event.EndReached: say(E_ENDED, 0, 0, ""); break; case MediaPlayer.Event.EncounteredError: say(E_BROKEN, 0, 0, far ? "No me pude conectar al servidor. Fijate si tenés internet y si el video sigue ahí." : "El archivo está dañado o tiene un formato que no se puede leer."); break; } });
        subs = null; files.execute(() -> { File f = beside(uri); main.post(() -> { if (f == null || me != player) return; if (me.isPlaying()) me.addSlave(IMedia.Slave.Type.Subtitle, Uri.fromFile(f), true); else subs = f; }); }); player.play();
    }
    /** Subtitles kept in their own file next to the video, with the same name. */
    File beside(String uri) { if (uri.startsWith("http")) return Server.words(this, uri); try { Uri v = Uri.parse(uri); if (!DocumentsContract.isTreeUri(v)) return null; String id = DocumentsContract.getDocumentId(v); int cut = id.lastIndexOf('/'); if (cut < 0) return null; String name = id.substring(cut + 1), base = name.contains(".") ? name.substring(0, name.lastIndexOf('.')) : name, best = null, bn = "";
            try (Cursor c = getContentResolver().query(DocumentsContract.buildChildDocumentsUriUsingTree(v, id.substring(0, cut)), new String[] { "document_id", "_display_name" }, null, null, null)) { while (c != null && c.moveToNext()) { String n = c.getString(1), l = n.toLowerCase(Locale.ROOT); if (n.startsWith(base) && (l.endsWith(".ass") || l.endsWith(".srt") || l.endsWith(".ssa") || l.endsWith(".vtt")) && (best == null || l.contains("es"))) { best = c.getString(0); bn = n; } } }
            if (best == null) return null; File f = new File(getCacheDir(), "sub" + bn.substring(bn.lastIndexOf('.'))); try (InputStream i = getContentResolver().openInputStream(DocumentsContract.buildDocumentUriUsingTree(v, best)); OutputStream o = new FileOutputStream(f)) { copy(i, o); } return f; } catch (Exception e) { return null; } }
    void tracks() { if (player == null) return; StringBuilder b = new StringBuilder(); list(b, 'a', player.getAudioTracks(), player.getAudioTrack()); list(b, 's', player.getSpuTracks(), player.getSpuTrack()); say(E_TRACKS, 0, 0, b.toString()); }
    static void list(StringBuilder b, char k, MediaPlayer.TrackDescription[] l, int at) { if (l != null) for (MediaPlayer.TrackDescription t : l) if (k == 's' || t.id >= 0) b.append(k).append('\t').append(t.id).append('\t').append(t.name.replace('\t', ' ')).append('\t').append(t.id == at ? 1 : 0).append('\n'); }
    void attach() { if (player != null && !attached) { player.attachViews(layout, null, true, false); attached = true; } } void detach() { if (player != null && attached) { player.detachViews(); attached = false; } }
    void end() { MediaPlayer p = player; player = null; if (p != null) { p.setEventListener(null); p.stop(); if (attached) { p.detachViews(); attached = false; } p.release(); } try { if (fd != null) fd.close(); } catch (IOException e) { } fd = null; }
    void stop() { end(); hold(false); layout.setVisibility(View.GONE); }

    // ---- life
    @Override protected void onStart() { super.onStart(); attach(); } @Override protected void onResume() { super.onResume(); turn(landscape); gl.onResume(); gl.requestRender(); }
    @Override protected void onPause() { if (player != null && player.isPlaying()) player.pause(); say(E_SLEEP, 0, 0, ""); gl.onPause(); super.onPause(); } @Override protected void onStop() { detach(); super.onStop(); }
    @Override protected void onDestroy() { end(); if (on == this) { if (isFinishing()) MusicService.end(); } super.onDestroy(); }
    @Override public void onBackPressed() { gl.queueEvent(() -> { if (!nBack()) main.post(() -> moveTaskToBack(true)); }); gl.requestRender(); }
}
