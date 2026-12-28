using System.Runtime.InteropServices;
using System.Text;
namespace Ixa;
// The engine as C# sees it. Order = struct Api in core/engine.cpp.
[StructLayout(LayoutKind.Sequential)] unsafe struct Api {
    public void* Self;
    public delegate* unmanaged<void*, float, float, float, float, float, float, uint, uint, int, float, float, float, void> Box;
    public delegate* unmanaged<void*, byte*, int, float, float, float, float, float, float, uint, uint, int, float, float, float, void> Photo;
    public delegate* unmanaged<void*, byte*, int, float, float, float, int, uint, float, int, float, float> Text;
    public delegate* unmanaged<void*, byte*, int, float, float, float, float, float, int, uint, int, int, float> Para;
    public delegate* unmanaged<void*, float, float, float, float, float, uint, int, float, float, void> Dots;
    public delegate* unmanaged<void*, float, float, float, float, float, uint, uint, void> Ring;
    public delegate* unmanaged<void*, float, float, float, float, void> Clip; public delegate* unmanaged<void*, void> Unclip;
    public delegate* unmanaged<void*, ulong, float, float, float, float, float, int, float> Scroll; public delegate* unmanaged<void*, ulong, float, void> ScrollTo;
    public delegate* unmanaged<void*, ulong, float, float, float, float, int> Hit; public delegate* unmanaged<void*, ulong, float> Press; public delegate* unmanaged<void*, ulong, float, float, float, float, float*, float*, int> Grab;
    public delegate* unmanaged<void*, ulong, float, float, float> Spring; public delegate* unmanaged<void*, ulong, float, void> Jump; public delegate* unmanaged<void*, void> Moving;
    public delegate* unmanaged<void*, byte*, int, int> Has; public delegate* unmanaged<void*, byte*, int, void> Forget; public delegate* unmanaged<void*, byte*, int, byte*, int, int, void> Fog; public delegate* unmanaged<void*, byte*, int, uint*, int, int> Palette;
    public delegate* unmanaged<void*, byte*, int, byte*, byte*, int, int*, float*, void> Parse;
    public delegate* unmanaged<void*, int, float, float, byte*, int, void> Call; public delegate* unmanaged<void*, uint, void> Clear;
}
enum Op { PickFolder = 1, PickFiles, PickPhoto, Fetch, Decode, Play, Pause, Seek, Stop, Track, Speed, Prompt, Turn, Scan, Buzz, Song, SongPause, SongSeek, Open, Save, SongStop, Bars, Server, Forget }
enum Ev { Gpu = 1, Photo, Swipe, File = 10, ScanEnd, Picked, Fetched, Saved, Answer, Playing = 20, Ended, Tracks, Broken, Song = 30, SongEnded, Tags, SongKey, Root = 40, Sleep = 50 }
readonly record struct Rgb(uint V) {
    public static Rgb Hex(uint rgb, float a = 1) => new((rgb >> 16 & 255) | (rgb & 0xFF00) | (rgb & 255) << 16 | (uint)(Math.Clamp(a, 0, 1) * 255 + .5f) << 24);
    public float R => (V & 255) / 255f; public float G => (V >> 8 & 255) / 255f; public float B => (V >> 16 & 255) / 255f; public float A => (V >> 24) / 255f; public uint AsHex => (V & 255) << 16 | (V & 0xFF00) | V >> 16 & 255;
    public Rgb Fade(float a) => new((V & 0xFFFFFF) | (uint)(Math.Clamp(A * a, 0, 1) * 255 + .5f) << 24);
    public Rgb Mix(Rgb o, float t) { uint c = 0; for (var i = 0; i < 32; i += 8) { float a = V >> i & 255, b = o.V >> i & 255; c |= (uint)(a + (b - a) * Math.Clamp(t, 0, 1) + .5f) << i; } return new(c); }
    static float Lin(float c) => c <= .04045f ? c / 12.92f : MathF.Pow((c + .055f) / 1.055f, 2.4f);
    public float Light => .2126f * Lin(R) + .7152f * Lin(G) + .0722f * Lin(B);
    public float Against(Rgb o) { float a = Light, b = o.Light; return (Math.Max(a, b) + .05f) / (Math.Min(a, b) + .05f); }
    public static implicit operator uint(Rgb c) => c.V;
}
enum F { Regular, Semi, Bold, Display, Icon }
readonly record struct Box(float X, float Y, float W, float H) { public float R => X + W; public float Bo => Y + H; public float Cx => X + W / 2; public float Cy => Y + H / 2; public Box In(float d) => new(X + d, Y + d, W - 2 * d, H - 2 * d); }
static unsafe class Ui {
    public static Api* A; static byte[] _u = new byte[4096]; static byte[] _u2 = new byte[1024];
    static int U(string s, ref byte[] b) { var n = Encoding.UTF8.GetMaxByteCount(s.Length); if (b.Length < n) b = new byte[n]; return Encoding.UTF8.GetBytes(s, b); }
    public static ulong Id(string s, int i = 0) { var h = 14695981039346656037ul; foreach (var c in s) h = (h ^ c) * 1099511628211ul; return (h ^ (uint)(i + 1)) * 1099511628211ul | 1; }
    public static void Rect(Box b, Rgb c, float radius = 0, float cut = 0, float stroke = 0, float soft = 0, float skew = 0) => A->Box(A->Self, b.X, b.Y, b.W, b.H, radius, cut, c, c, 0, stroke, soft, skew);
    public static void Grad(Box b, Rgb c0, Rgb c1, int dir = 0, float radius = 0, float cut = 0) => A->Box(A->Self, b.X, b.Y, b.W, b.H, radius, cut, c0, c1, dir, 0, 0, 0);
    public static void Photo(string key, Box b, float radius = 0, float cut = 0, float alpha = 1, float zoom = 1, float fx = .5f, float fy = .5f) { var n = U(key, ref _u); var c = Rgb.Hex(0xFFFFFF, alpha); fixed (byte* p = _u) A->Photo(A->Self, p, n, b.X, b.Y, b.W, b.H, radius, cut, c, c, 0, zoom, fx, fy); }
    public static void Melt(string key, Box b, float alpha = 1, float zoom = 1, float fx = .5f, float fy = .5f) { var n = U(key, ref _u); fixed (byte* p = _u) A->Photo(A->Self, p, n, b.X, b.Y, b.W, b.H, 0, 0, Rgb.Hex(0xFFFFFF, alpha), Rgb.Hex(0xFFFFFF, 0), 0, zoom, fx, fy); }      // a photo that goes away downwards
    public static float Text(string s, float x, float y, float size, F f, Rgb c, float maxw = 0, int align = 0, float outline = 0) { var n = U(s, ref _u); fixed (byte* p = _u) return A->Text(A->Self, p, n, x, y, size, (int)f, c, maxw, align, outline); }
    public static float Width(string s, float size, F f) => Text(s, 0, 0, size, f, new(0));
    public static float Para(string s, float x, float y, float w, float size, F f, Rgb c, int lines = 99, float line = 1.42f, bool draw = true) { var n = U(s, ref _u); fixed (byte* p = _u) return A->Para(A->Self, p, n, x, y, w, size, size * line, (int)f, c, lines, draw ? 1 : 0); }
    public static void Icon(string i, float cx, float cy, float size, Rgb c) => Text(i, cx, cy - size * .5f, size, F.Icon, c, 0, 1);
    public static void Dots(Box b, float cell, Rgb c, int dir = 0, float radius = 0, float cut = 0) => A->Dots(A->Self, b.X, b.Y, b.W, b.H, cell, c, dir, radius, cut);
    public static void Ring(float x, float y, float r, float t, float part, Rgb on, Rgb off) => A->Ring(A->Self, x, y, r, t, part, on, off);
    public static void Clip(Box b) => A->Clip(A->Self, b.X, b.Y, b.W, b.H); public static void Unclip() => A->Unclip(A->Self);
    public static float Scroll(ulong id, Box b, float content, bool side = false) => A->Scroll(A->Self, id, b.X, b.Y, b.W, b.H, content, side ? 2 : 1); public static void ScrollTo(ulong id, float at, bool now = false) => A->ScrollTo(A->Self, id, now ? -at - 1 : at);
    public static bool Hit(ulong id, Box b) => A->Hit(A->Self, id, b.X, b.Y, b.W, b.H) != 0; public static void Wall(Box b) => A->Hit(A->Self, 0, b.X, b.Y, b.W, b.H); public static float Press(ulong id) => A->Press(A->Self, id);
    public static int Grab(ulong id, Box b, out float x, out float y) { float px, py; var r = A->Grab(A->Self, id, b.X, b.Y, b.W, b.H, &px, &py); x = px; y = py; return r; }      // 0 nothing, 1 held, 2 let go
    public static float Spring(ulong id, float to, float speed = 16) => A->Spring(A->Self, id, to, speed); public static void Jump(ulong id, float v) => A->Jump(A->Self, id, v); public static void Moving() => A->Moving(A->Self);
    public static bool Has(string key) { var n = U(key, ref _u); fixed (byte* p = _u) return A->Has(A->Self, p, n) != 0; }
    public static void Forget(string key) { var n = U(key, ref _u); fixed (byte* p = _u) A->Forget(A->Self, p, n); }
    public static void Fog(string from, string to, int radius) { var n = U(from, ref _u); var m = U(to, ref _u2); fixed (byte* p = _u, q = _u2) A->Fog(A->Self, p, n, q, m, radius); }
    public static uint[] Palette(string key, int count) { var n = U(key, ref _u); var o = new uint[count]; fixed (byte* p = _u) fixed (uint* q = o) n = A->Palette(A->Self, p, n, q, count); return o[..n]; }
    public static (string series, string title, int season, float episode) Parse(string file) { var n = U(file, ref _u); byte* a = stackalloc byte[512], b = stackalloc byte[512]; int s; float e; fixed (byte* p = _u) A->Parse(A->Self, p, n, a, b, 512, &s, &e); return (Marshal.PtrToStringUTF8((nint)a) ?? "", Marshal.PtrToStringUTF8((nint)b) ?? "", s, e); }
    public static void Call(Op op, float a = 0, float b = 0, string s = "") { var n = U(s, ref _u); fixed (byte* p = _u) A->Call(A->Self, (int)op, a, b, p, n); }
    public static void Clear(Rgb c) => A->Clear(A->Self, c);
}
static unsafe class Bridge {
    [UnmanagedCallersOnly(EntryPoint = "ixa_start")] static int Start(Api* api, byte* dir, int n) { try { Ui.A = api; App.Start(Encoding.UTF8.GetString(dir, n)); return 1; } catch (Exception e) { Console.Error.WriteLine("ixa " + e); return 0; } }
    [UnmanagedCallersOnly(EntryPoint = "ixa_frame")] static void Frame(float w, float h, float dt, float* inset) { try { App.Frame(w, h, dt, inset[0], inset[1], inset[2], inset[3]); } catch (Exception e) { Console.Error.WriteLine("ixa " + e); } }
    [UnmanagedCallersOnly(EntryPoint = "ixa_event")] static void Event(int type, double a, double b, byte* s, int n) { try { App.Event((Ev)type, a, b, Encoding.UTF8.GetString(s, n)); } catch (Exception e) { Console.Error.WriteLine("ixa " + e); } }
    [UnmanagedCallersOnly(EntryPoint = "ixa_back")] static int Back() { try { return App.Back() ? 1 : 0; } catch (Exception e) { Console.Error.WriteLine("ixa " + e); return 0; } }
}
