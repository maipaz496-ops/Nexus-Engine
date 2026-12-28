package com.ixa.anime;

import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.net.Uri;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.text.InputType;
import android.util.Base64;
import android.view.View;
import android.widget.*;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import okhttp3.*;
import org.videolan.libvlc.Media;

/** A server of the owner: WebDAV, or a web page that lists its files. The key is kept encrypted on this phone and is only sent to that server. */
final class Server {
    static final OkHttpClient web = new OkHttpClient.Builder().connectTimeout(12, TimeUnit.SECONDS).readTimeout(25, TimeUnit.SECONDS).followRedirects(false).build(); static final Map<String, String> subs = new ConcurrentHashMap<>();
    static SharedPreferences box(Context c) { return c.getSharedPreferences("servidores", 0); }
    static String origin(String u) { int a = u.indexOf("://"), b = u.indexOf('/', a + 3); return b < 0 ? u : u.substring(0, b); }

    // ---- the key
    static SecretKey key() throws Exception { KeyStore k = KeyStore.getInstance("AndroidKeyStore"); k.load(null); if (!k.containsAlias("ixa")) { KeyGenerator g = KeyGenerator.getInstance("AES", "AndroidKeyStore"); g.init(new KeyGenParameterSpec.Builder("ixa", KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT).setBlockModes("GCM").setEncryptionPaddings("NoPadding").build()); g.generateKey(); } return (SecretKey) k.getKey("ixa", null); }
    static void keep(Context c, String origin, String user, String pass) throws Exception { Cipher x = Cipher.getInstance("AES/GCM/NoPadding"); x.init(Cipher.ENCRYPT_MODE, key()); byte[] d = x.doFinal((user + "\n" + pass).getBytes(StandardCharsets.UTF_8)); box(c).edit().putString(origin, Base64.encodeToString(x.getIV(), Base64.NO_WRAP) + " " + Base64.encodeToString(d, Base64.NO_WRAP)).apply(); }
    static String[] who(Context c, String url) { String v = box(c).getString(origin(url), null); if (v == null) return null; try { String[] p = v.split(" "); Cipher x = Cipher.getInstance("AES/GCM/NoPadding"); x.init(Cipher.DECRYPT_MODE, key(), new GCMParameterSpec(128, Base64.decode(p[0], 0))); String[] w = new String(x.doFinal(Base64.decode(p[1], 0)), StandardCharsets.UTF_8).split("\n", 2); return w.length == 2 && !w[0].isEmpty() ? w : null; } catch (Exception e) { return null; } }
    static void leave(Context c, String url) { box(c).edit().remove(origin(url)).apply(); }

    // ---- asking for it
    static void ask(MainActivity m, int kind, String url, String user, String error) {
        float d = m.getResources().getDisplayMetrics().density; int q = (int) (22 * d); LinearLayout l = new LinearLayout(m); l.setOrientation(LinearLayout.VERTICAL); l.setPadding(q, q / 2, q, 0); TextView t = new TextView(m); t.setText(error.isEmpty() ? "Tu nube con WebDAV o una compu tuya. Por ejemplo, Koofr:\nhttps://app.koofr.net/dav/Koofr/Anime" : error); if (!error.isEmpty()) t.setTextColor(0xFFFF6B7F); l.addView(t);
        EditText a = field(m, l, "Dirección", url, InputType.TYPE_TEXT_VARIATION_URI), u = field(m, l, "Usuario o correo", user, InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS), p = field(m, l, "Contraseña", "", InputType.TYPE_TEXT_VARIATION_PASSWORD);
        new AlertDialog.Builder(m).setTitle("Conectar a un servidor").setView(l).setNegativeButton("Cancelar", null).setPositiveButton("Conectar", (x, y) -> { String s = a.getText().toString().trim(), w = u.getText().toString().trim(), k = p.getText().toString(); if (s.isEmpty()) return; AlertDialog wait = new AlertDialog.Builder(m).setMessage("Conectando...").setCancelable(false).show(); MainActivity.work.execute(() -> { String[] r = join(m, kind, s, w, k); MainActivity.main.post(() -> { try { wait.dismiss(); } catch (IllegalArgumentException e) { } if (r[1] != null) ask(m, kind, r[0], w, r[1]); }); }); }).show();
    }
    static EditText field(Context c, LinearLayout l, String hint, String v, int type) { EditText e = new EditText(c); e.setHint(hint); e.setText(v); e.setSingleLine(true); e.setInputType(InputType.TYPE_CLASS_TEXT | type); e.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO); l.addView(e); return e; }
    static boolean home(String host) { return host.matches("10\\..*|192\\.168\\..*|172\\.(1[6-9]|2\\d|3[01])\\..*|100\\.(6[4-9]|[7-9]\\d|1[01]\\d|12[0-7])\\..*|127\\..*") || host.endsWith(".local") || !host.contains("."); }
    /** Tries it once; {address, what went wrong or null}. */
    static String[] join(MainActivity m, int kind, String s, String user, String pass) {
        if (!s.contains("://")) s = (home(s.split("[:/]")[0]) ? "http://" : "https://") + s; s = new String(MainActivity.nEscape(MainActivity.u(s)), StandardCharsets.UTF_8); if (!s.endsWith("/")) s += "/"; HttpUrl h = HttpUrl.parse(s); if (h == null || !h.username().isEmpty()) return new String[] { s, "Esa dirección no está bien escrita." };
        if (!h.isHttps() && !home(h.host()) && !user.isEmpty()) return new String[] { s, "Esa dirección empieza con http y mandaría tu contraseña sin proteger. Probá con https." };
        try { int[] st = { 0 }; String[] at = { s }; List<String[]> l = list(at, user.isEmpty() ? null : new String[] { user, pass }, st); if (l == null) return new String[] { s, st[0] == 401 || st[0] == 403 ? "El usuario o la contraseña no son correctos. Si usás Koofr, tiene que ser una contraseña de aplicación." : st[0] == 404 ? "El servidor respondió, pero esa carpeta no existe." : "El servidor respondió con el error " + st[0] + "." };
            if (!user.isEmpty()) keep(m, origin(at[0]), user, pass); String n = Uri.decode(at[0].substring(origin(at[0]).length())).replaceAll("/+$", ""); n = n.substring(n.lastIndexOf('/') + 1); MainActivity.say(MainActivity.E_ROOT, kind, 0, at[0] + "\t" + (n.isEmpty() ? h.host() : n + "  ·  " + h.host())); return new String[] { s, null }; }
        catch (Exception e) { android.util.Log.w("IXA", "servidor: " + e.getClass().getSimpleName()); return new String[] { s, "No me pude conectar. Revisá la dirección y que haya internet." }; }
    }
    /** What is in a folder: {d or f, address, name}. */
    static List<String[]> list(String[] at, String[] who, int[] st) throws Exception {
        String body = null; for (int go = 0; go < 4; go++) { boolean dav = go < 3 && body == null && st[0] != 405 && st[0] != 501; Request.Builder r = new Request.Builder().url(at[0]).header("User-Agent", "IXA-Anime/1.2"); if (who != null) r.header("Authorization", Credentials.basic(who[0], who[1], StandardCharsets.UTF_8)); if (dav) r.header("Depth", "1").method("PROPFIND", RequestBody.create("<?xml version=\"1.0\"?><propfind xmlns=\"DAV:\"><prop><resourcetype/></prop></propfind>", MediaType.get("application/xml")));
            try (Response a = web.newCall(r.build()).execute()) { st[0] = a.code(); if (a.isRedirect()) { HttpUrl n = a.request().url().resolve(String.valueOf(a.header("Location"))); if (n == null || !n.host().equals(a.request().url().host()) || a.request().url().isHttps() && !n.isHttps()) return null; at[0] = n.toString(); continue; } if (dav && (st[0] == 405 || st[0] == 501)) continue; if (!a.isSuccessful()) return null; body = a.body().string(); break; } }
        if (body == null) return null; List<String[]> l = new ArrayList<>(); for (String x : new String(MainActivity.nList(MainActivity.u(body), MainActivity.u(at[0])), StandardCharsets.UTF_8).split("\n")) if (!x.isEmpty()) l.add(x.split("\t", 3)); return l;
    }
    static void scan(MainActivity m, int kind, String root) { int[] left = { 400 }; try { String p = Uri.decode(root).replaceAll("/+$", ""); walk(m, kind, root, p.substring(p.lastIndexOf('/') + 1), who(m, root), 0, left); } catch (Exception e) { android.util.Log.w("IXA", "servidor: " + e.getClass().getSimpleName()); } MainActivity.say(MainActivity.E_SCANEND, kind, 0, root); }
    static void walk(MainActivity m, int kind, String url, String folder, String[] who, int deep, int[] left) throws Exception {
        if (deep > 6 || left[0]-- <= 0) return; int[] st = { 0 }; List<String[]> l = list(new String[] { url }, who, st); if (l == null) return; Map<String, String> w = new HashMap<>(); for (String[] x : l) { String n = x[2].toLowerCase(Locale.ROOT); if (n.endsWith(".ass") || n.endsWith(".srt") || n.endsWith(".ssa") || n.endsWith(".vtt")) w.put(x[2], x[1]); }
        for (String[] x : l) if (x[0].equals("f")) { int dot = x[2].lastIndexOf('.'); String b = dot > 0 ? x[2].substring(0, dot) : x[2]; for (Map.Entry<String, String> e : w.entrySet()) if (!e.getValue().equals(x[1]) && e.getKey().startsWith(b)) subs.put(x[1], e.getValue()); MainActivity.say(MainActivity.E_FILE, kind, 0, x[1] + "\t" + x[2] + "\t" + folder); }
        for (String[] x : l) if (x[0].equals("d")) walk(m, kind, x[1], MainActivity.SEASON.matcher(x[2]).matches() ? folder + " " + x[2] : x[2], who, deep + 1, left);
    }

    // ---- playing from it
    static Media media(Context c, String url) { String[] w = who(c, url); String u = w == null ? url : url.replaceFirst("://", "://" + java.util.regex.Matcher.quoteReplacement(Uri.encode(w[0]) + ":" + Uri.encode(w[1]) + "@")); Media m = new Media(MainActivity.vlc(c), Uri.parse(u)); m.addOption(":network-caching=3500"); m.addOption(":http-reconnect"); return m; }
    static File words(Context c, String url) { String s = subs.get(url); if (s == null) return null; String[] w = who(c, s); Request.Builder r = new Request.Builder().url(s); if (w != null) r.header("Authorization", Credentials.basic(w[0], w[1], StandardCharsets.UTF_8)); try (Response a = web.newCall(r.build()).execute()) { if (!a.isSuccessful()) return null; File f = new File(c.getCacheDir(), "sub" + s.substring(s.lastIndexOf('.'))); try (FileOutputStream o = new FileOutputStream(f)) { o.write(a.body().bytes()); } return f; } catch (Exception e) { return null; } }
}
