// The only file that touches pointers. Mirrors src/rules.h.
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace Royale;

public enum Stance { Stand, Crouch, Prone }

[StructLayout(LayoutKind.Sequential)]
public struct In { public float Dt, X, Y, Z, Speed, Landed; public int Grounded, WantsSprint; public Stance Stance; public int Restart; }

[StructLayout(LayoutKind.Sequential)]
public struct Out
{
    public float MaxSpeed, JumpSpeed, Health, Stamina; public int CanSprint, Alive, Respawn, Checkpoint;
    public float SpawnX, SpawnY, SpawnZ, MarkX, MarkY, MarkZ; public int HasMark;
}

public static unsafe class Bridge
{
    const int Version = 1;
    static delegate* unmanaged[Cdecl]<byte*, void> log;
    static Game? game;
    static int errors;

    public static void Log(string text) { if (log == null) return; fixed (byte* p = Encoding.UTF8.GetBytes(text + '\0')) log(p); }

    [UnmanagedCallersOnly(EntryPoint = "rules_begin", CallConvs = [typeof(CallConvCdecl)])]
    static int Begin(int version, int sizeIn, int sizeOut, delegate* unmanaged[Cdecl]<byte*, void> logger, byte* saveDir)
    {
        try
        {
            if (version != Version || sizeIn != sizeof(In) || sizeOut != sizeof(Out)) return -1;
            log = logger; errors = 0;
            game = new Game(Marshal.PtrToStringUTF8((nint)saveDir) ?? ".");
            Log($"rules: C# 14, .NET {Environment.Version}, {RuntimeInformation.RuntimeIdentifier}");
            return Version;
        }
        catch (Exception e) { Log("rules: ERROR " + e); return -2; }
    }

    // A mistake in the rules is written down and the match goes on: it must never take the engine with it.
    [UnmanagedCallersOnly(EntryPoint = "rules_step", CallConvs = [typeof(CallConvCdecl)])]
    static int Step(In* input, Out* output, byte* text, int room)
    {
        try
        {
            if (game is null) return 0;
            var s = game.Step(*input, out *output);
            Encoding.UTF8.GetEncoder().Convert(s, new Span<byte>(text, room), true, out _, out var used, out _);
            return used;
        }
        catch (Exception e) { if (errors++ < 5) Log("rules: ERROR " + e); return 0; }
    }

    [UnmanagedCallersOnly(EntryPoint = "rules_end", CallConvs = [typeof(CallConvCdecl)])]
    static void End() { try { game?.Save(); } catch (Exception e) { Log("rules: ERROR " + e.Message); } game = null; }
}
