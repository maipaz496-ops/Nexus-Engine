package com.ixa.anime;

import android.app.*;
import android.content.*;
import android.media.*;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.net.Uri;
import android.os.*;
import org.videolan.libvlc.Media;
import org.videolan.libvlc.MediaPlayer;

/** A song that goes on with the screen off, with its buttons in the notification. */
public final class MusicService extends Service {
    static final int E_SONG = 30, E_SONGENDED = 31, E_KEY = 33; static MusicService on;
    MediaPlayer player; ParcelFileDescriptor fd; MediaSession session; String title = "", artist = ""; boolean still; AudioFocusRequest focus; AudioManager audio;
    final BroadcastReceiver unplugged = new BroadcastReceiver() { @Override public void onReceive(Context c, Intent i) { set(true); } };

    @Override public IBinder onBind(Intent i) { return null; }
    @Override public void onCreate() {
        on = this; audio = getSystemService(AudioManager.class); getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("musica", "Música", NotificationManager.IMPORTANCE_LOW)); session = new MediaSession(this, "IXA");
        session.setCallback(new MediaSession.Callback() { @Override public void onPlay() { set(false); } @Override public void onPause() { set(true); } @Override public void onSkipToNext() { MainActivity.say(E_KEY, 0, 0, "siguiente"); } @Override public void onSkipToPrevious() { MainActivity.say(E_KEY, 0, 0, "anterior"); } @Override public void onSeekTo(long t) { if (player != null) { player.setTime(t); state(); } } }); session.setActive(true);
        focus = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()).setOnAudioFocusChangeListener(f -> { if (f == AudioManager.AUDIOFOCUS_LOSS || f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) set(true); }).build(); registerReceiver(unplugged, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY));
    }
    @Override public int onStartCommand(Intent i, int f, int id) {
        String a = i == null ? "" : String.valueOf(i.getAction()); if (a.equals("toca")) { title = i.getStringExtra("titulo"); artist = i.getStringExtra("artista"); still = false; show(); play(i.getStringExtra("uri")); } else if (a.equals("pausa")) set(!still); else if (a.equals("siguiente") || a.equals("anterior")) MainActivity.say(E_KEY, 0, 0, a); else if (player == null) stopSelf(); return START_NOT_STICKY;
    }
    void play(String uri) {
        drop(); audio.requestAudioFocus(focus); final boolean far = uri.startsWith("http"); if (!far) try { fd = getContentResolver().openFileDescriptor(Uri.parse(uri), "r"); } catch (Exception e) { MainActivity.say(E_SONGENDED, 0, 0, ""); return; } player = new MediaPlayer(MainActivity.vlc(this)); final MediaPlayer me = player; Media m = far ? Server.media(this, uri) : new Media(MainActivity.vlc(this), fd.getFileDescriptor()); m.addOption(":no-video"); player.setMedia(m); m.release(); long[] told = { 0 };
        player.setEventListener(e -> { if (me != player) return; double l = me.getLength() / 1e3; switch (e.type) { case MediaPlayer.Event.Playing: MainActivity.say(E_SONG, me.getTime() / 1e3, l, "sigue"); state(); show(); break; case MediaPlayer.Event.Paused: MainActivity.say(E_SONG, me.getTime() / 1e3, l, "pausa"); state(); show(); break; case MediaPlayer.Event.LengthChanged: state(); break; case MediaPlayer.Event.TimeChanged: if (Math.abs(e.getTimeChanged() - told[0]) > 450) { told[0] = e.getTimeChanged(); MainActivity.say(E_SONG, told[0] / 1e3, l, ""); } break; case MediaPlayer.Event.EndReached: case MediaPlayer.Event.EncounteredError: MainActivity.say(E_SONGENDED, 0, 0, ""); break; } }); player.play();
    }
    void set(boolean stop) { still = stop; if (player == null) return; if (stop) player.pause(); else { audio.requestAudioFocus(focus); player.play(); } }
    void state() { if (player == null) return; session.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE, title).putString(MediaMetadata.METADATA_KEY_ARTIST, artist).putLong(MediaMetadata.METADATA_KEY_DURATION, player.getLength()).build()); session.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS | PlaybackState.ACTION_SEEK_TO).setState(still ? PlaybackState.STATE_PAUSED : PlaybackState.STATE_PLAYING, player.getTime(), still ? 0 : 1).build()); }
    PendingIntent to(String a) { return PendingIntent.getService(this, a.hashCode(), new Intent(this, MusicService.class).setAction(a), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT); }
    void show() { Notification n = new Notification.Builder(this, "musica").setSmallIcon(R.drawable.icon_note).setContentTitle(title).setContentText(artist).setOngoing(!still).setVisibility(Notification.VISIBILITY_PUBLIC).setContentIntent(PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE))
            .addAction(act(android.R.drawable.ic_media_previous, "Anterior", "anterior")).addAction(act(still ? android.R.drawable.ic_media_play : android.R.drawable.ic_media_pause, still ? "Seguir" : "Pausa", "pausa")).addAction(act(android.R.drawable.ic_media_next, "Siguiente", "siguiente")).setStyle(new Notification.MediaStyle().setMediaSession(session.getSessionToken()).setShowActionsInCompactView(0, 1, 2)).build(); if (Build.VERSION.SDK_INT >= 29) startForeground(1, n, android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK); else startForeground(1, n); }
    Notification.Action act(int icon, String t, String a) { return new Notification.Action.Builder(android.graphics.drawable.Icon.createWithResource(this, icon), t, to(a)).build(); }
    void drop() { MediaPlayer p = player; player = null; if (p != null) { p.setEventListener(null); p.stop(); p.release(); } try { if (fd != null) fd.close(); } catch (Exception e) { } fd = null; }
    @Override public void onTaskRemoved(Intent i) { stopSelf(); }
    @Override public void onDestroy() { drop(); audio.abandonAudioFocusRequest(focus); session.release(); unregisterReceiver(unplugged); if (on == this) on = null; }
    static void pause(boolean p) { if (on != null) on.set(p); } static void seek(float t) { if (on != null && on.player != null) { on.player.setTime((long) (t * 1000)); on.state(); } } static void end() { if (on != null) on.stopSelf(); }
}
