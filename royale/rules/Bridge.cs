// The only file that touches pointers. Mirrors src/rules.h.
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace Royale;

public enum Stance { Stand, Crouch, Prone }

[StructLayout(LayoutKind.Sequential)]
public struct In { public float Dt, X, Y, Z, Speed, Landed; public int Grounded, WantsSprint; public Stance Stance; public int Restart; public float Yaw; public int Fire, Aim, Reload, Slot, Heal, Throw, Action, Arg; }     // Slot -1: as it is; Action: see Game.Do

[StructLayout(LayoutKind.Sequential)]
public struct Out
{
    public float MaxSpeed, JumpSpeed, Health, Stamina; public int CanSprint, Alive, Respawn, Checkpoint;
    public float SpawnX, SpawnY, SpawnZ, MarkX, MarkY, MarkZ; public int HasMark;
    public int Weapon, Mag, Reserve, Slot, Rays, Thrown, Busy, Heard, VestLevel, HelmetLevel, PackLevel, Grenades, Heals, ThingsRevision; public float BusyT, Spread, KickUp, KickSide, Fov, Reach, Vest, Helmet;
}

[StructLayout(LayoutKind.Sequential)]
public struct ThingOut { public int Uid, Item, Count; public float X, Y, Z; }

[StructLayout(LayoutKind.Sequential)]
public struct TargetOut { public float X, Z, Health; public int Plates, Down; }

[StructLayout(LayoutKind.Sequential)]
public struct HitOut { public float Damage; public int Head, Fell, Plate; }

public static unsafe class Bridge
{
    const int Version = 2;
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

    /// <summary>A ray of the last shot reached a target. zone 1: head.</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_hit", CallConvs = [typeof(CallConvCdecl)])]
    static int Hit(int target, int zone, float distance, HitOut* o) { try { if (game is null) return 0; *o = game.Hit(target, zone == 1, distance); return 1; } catch (Exception e) { Complain(e); return 0; } }

    /// <summary>An explosion reached somebody (target -1: the player) at this distance.</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_blast", CallConvs = [typeof(CallConvCdecl)])]
    static int Blast(int target, float distance, HitOut* o) { try { if (game is null) return 0; *o = game.Blast(target, distance); return 1; } catch (Exception e) { Complain(e); return 0; } }

    [UnmanagedCallersOnly(EntryPoint = "rules_things", CallConvs = [typeof(CallConvCdecl)])]
    static int Things(ThingOut* o, int room) { var n = 0; if (game is not null) foreach (var g in game.Range.Things) { if (g.Away > 0) continue; if (n == room) break; o[n++] = new() { Uid = g.Uid, Item = g.Item, Count = g.Count, X = g.X, Y = g.Y, Z = g.Z }; } return n; }

    [UnmanagedCallersOnly(EntryPoint = "rules_targets", CallConvs = [typeof(CallConvCdecl)])]
    static int Targets(TargetOut* o, int room) { var n = 0; if (game is not null) foreach (var t in game.Range.Targets) { if (n == room) break; o[n++] = new() { X = t.X, Z = t.Z, Health = t.Health, Plates = t.Plates, Down = t.Down ? 1 : 0 }; } return n; }
    static void Complain(Exception e) { if (errors++ < 5) Log("rules: ERROR " + e); }

    [UnmanagedCallersOnly(EntryPoint = "rules_end", CallConvs = [typeof(CallConvCdecl)])]
    static void End() { try { game?.Save(); } catch (Exception e) { Log("rules: ERROR " + e.Message); } game = null; }
}
