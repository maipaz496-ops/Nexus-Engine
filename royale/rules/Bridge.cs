// The only file that touches pointers. Mirrors src/rules.h.
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace Royale;

public enum Stance { Stand, Crouch, Prone }

[StructLayout(LayoutKind.Sequential)]
public struct In { public float Dt, X, Y, Z, Speed, Landed; public int Grounded, WantsSprint; public Stance Stance; public int Restart; public float Yaw; public int Fire, Aim, Reload, Slot, Heal, Throw, Action, Arg; public float Wet, Below; public int Jump; }     // Slot -1: as it is; Action: see Game.Do; Wet: metres of water round her

[StructLayout(LayoutKind.Sequential)]
public struct Out
{
    public float MaxSpeed, JumpSpeed, Health, Stamina; public int CanSprint, Alive, Respawn, Checkpoint;
    public float SpawnX, SpawnY, SpawnZ, MarkX, MarkY, MarkZ; public int HasMark;
    public int Weapon, Mag, Reserve, Slot, Rays, Thrown, Busy, Heard, VestLevel, HelmetLevel, PackLevel, Grenades, Heals, ThingsRevision; public float BusyT, Spread, KickUp, KickSide, Fov, Reach, Vest, Helmet;
    public Air Air; public Stage Stage; public int Left, RingStep, Closing, Doors, PlaneThere; public float PlaneX, PlaneY, PlaneZ, PlaneYaw, PathX0, PathZ0, PathX1, PathZ1, ZoneX, ZoneZ, ZoneR, NextX, NextZ, NextR, RingLeft, Outside, HurtX, HurtZ, HurtAge;
}

[StructLayout(LayoutKind.Sequential)]
public struct PlaceIn { public float X, Y, Z; public int Tier; }

[StructLayout(LayoutKind.Sequential)]
public struct ThingOut { public int Uid, Item, Count; public float X, Y, Z; }

[StructLayout(LayoutKind.Sequential)]
public struct TargetOut { public float X, Z, Health; public int Plates, Down; }

[StructLayout(LayoutKind.Sequential)]
public struct HitOut { public float Damage; public int Head, Fell, Plate; }

public static unsafe class Bridge
{
    const int Version = 5;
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

    /// <summary>Where things can lie on this map. Seed 0: by the clock. Returns how many things there are.</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_places", CallConvs = [typeof(CallConvCdecl)])]
    static int Places(PlaceIn* p, int n, int seed) { try { if (game is null) return 0; var list = new Place[n]; for (var i = 0; i < n; i++) list[i] = new(p[i].X, p[i].Y, p[i].Z, (Tier)Math.Clamp(p[i].Tier, 0, 2)); game.Places(list, seed); return game.Range.Count; } catch (Exception e) { Complain(e); return 0; } }

    [UnmanagedCallersOnly(EntryPoint = "rules_things", CallConvs = [typeof(CallConvCdecl)])]
    static int Things(float x, float z, float reach, ThingOut* o, int room) { var n = 0; if (game is not null) foreach (var g in game.Range.Around(x, z, reach)) { if (g.Away > 0) continue; if (n == room) break; o[n++] = new() { Uid = g.Uid, Item = g.Item, Count = g.Count, X = g.X, Y = g.Y, Z = g.Z }; } return n; }

    [UnmanagedCallersOnly(EntryPoint = "rules_targets", CallConvs = [typeof(CallConvCdecl)])]
    static int Targets(TargetOut* o, int room) { var n = 0; if (game is not null) foreach (var t in game.Range.Targets) { if (n == room) break; o[n++] = new() { X = t.X, Z = t.Z, Health = t.Health, Plates = t.Plates, Down = t.Down ? 1 : 0 }; } return n; }
    /// <summary>One step of the other people of the match: what their bodies did goes in, what they want comes out. Returns how many there are.</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_others", CallConvs = [typeof(CallConvCdecl)])]
    static int Others(float dt, BotIn* given, BotOut* told, int room) { try { return game?.Others(dt, new(given, room), new(told, room)) ?? 0; } catch (Exception e) { Complain(e); return 0; } }

    /// <summary>A ray of one of them reached somebody (100: the player).</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_bot_hit", CallConvs = [typeof(CallConvCdecl)])]
    static int BotHit(int by, int who, int zone, float distance, HitOut* o) { try { if (game is null) return 0; *o = game.BotHit(by, who, zone == 1, distance); return 1; } catch (Exception e) { Complain(e); return 0; } }
    /// <summary>Her name, as she wrote it.</summary>
    [UnmanagedCallersOnly(EntryPoint = "rules_name", CallConvs = [typeof(CallConvCdecl)])]
    static void Name(byte* s) { try { game?.Career.Rename(Marshal.PtrToStringUTF8((nint)s) ?? ""); } catch (Exception e) { Complain(e); } }
    static void Complain(Exception e) { if (errors++ < 5) Log("rules: ERROR " + e); }

    [UnmanagedCallersOnly(EntryPoint = "rules_end", CallConvs = [typeof(CallConvCdecl)])]
    static void End() { try { game?.Save(); } catch (Exception e) { Log("rules: ERROR " + e.Message); } game = null; }
}
