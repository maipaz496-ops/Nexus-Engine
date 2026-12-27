// The other people of a match: what each one wants, sees, carries and does. Twenty times a second. The engine walks them (src/bots.cpp: walls, paths, lines of sight, rays); here are the decisions and the numbers.
// They play by the rules of everybody: same bodies, same weapons, same bag, same storm. They know of an enemy only what the engine says they can see, or what they have just heard.
using System.Runtime.InteropServices;

namespace Royale;

[StructLayout(LayoutKind.Sequential)]
public struct BotIn { public float X, Y, Z, Speed; public int Clear, Landed, Stuck; }                  // Clear: nothing solid between its eyes and `Look`; Landed: its feet are on the ground; Stuck: no way to the goal

[StructLayout(LayoutKind.Sequential)]
public struct BotOut
{
    public int Alive, Stance, Weapon, Vest, Helmet, Pack, Look, Target, Rays, Busy; public Air Air;     // Look: whose line of sight it wants (bot, 100 the player, -1 nobody); Target: at whom it points
    public float BusyT, GoalX, GoalZ, Pace, OffYaw, OffPitch, Spread, Dead;                             // Off: how far from the target it points, radians; Dead: seconds
}

/// <summary>Somebody seen from outside: enough to look for, point at and hit.</summary>
public readonly record struct Person(float X, float Y, float Z, float Speed, bool There, Air Air);

public sealed class Bot(int id, string name, float skill, float nerve)
{
    public int Id => id; public string Name => name; public float Skill => skill; public float Nerve => nerve;      // 0..1: how well it shoots; how much it looks for a fight
    public Body Body { get; } = new(); public Fighter Me { get => field ??= new(Body); } public Air Air = Air.Plane;
    public float X, Y, Z, Speed, Yaw, JumpAt, LandX, LandZ;
    public float GoalX, GoalZ, Pace, Seen, Lost = 99, LastX, LastZ, Think, Move, Glance, Burst, Rest, OffYaw, OffPitch, Dead, Burn, Alarm, Stay; public int Target = -1, Look = -1, Want = -1, Kills; public Stance Stance; public bool Trigger, Ready, Flee;
    public readonly HashSet<int> Hopeless = [];                                                           // things it could not reach
    public float Far(float x, float z) => MathF.Sqrt((x - X) * (x - X) + (z - Z) * (z - Z));
}

public sealed class Bots
{
    public const int Player = 100, Most = 49;
    // Invented here; nobody real
    static readonly string[] Names = ["Tatú", "Zorzal", "Yarará", "Chimango", "Puma", "Ñandú", "Calandria", "Hornero", "Caburé", "Mulita", "Guanaco", "Lobizón", "Pampero", "Zonda22", "Yacaré", "Surubí", "Benteveo", "Coipo", "Vizcacha", "Aguará", "Carancho", "Tero7", "Lechiguana", "Mamboretá", "Sudestada", "Cascarudo", "Tucura", "Baqueano", "Chasqui", "Relincho", "Ombú", "Ceibo", "Quebracho", "Algarrobo", "Jarilla", "Cardón", "Totora", "Garúa", "Salitre", "Tosca", "Chañar", "Molle", "Peperina", "Tala", "Espinillo", "Curupí", "Pombero", "Luzmala", "Gualicho"];
    static readonly int[] Worth = [2, 5, 9, 9, 7, 5, 10, 0];                                              // of each weapon, to them

    // Fifty who fought each other in earnest would be three in two minutes, so among themselves they notice less, shoot worse and hurt less than with her; and less still while there are fewer of them than there should be by now.
    const float Notice = 12, NoticeMore = 44, Worse = 1.7f, Worst = 4.5f, Softer = .55f, Kinder = .8f, First = 50, Last = 540; float push = 1;
    float Plan => 1 + all.Count * MathF.Pow(1 - Math.Clamp((match.Seconds - First) / (Last - First), 0, 1), 1.15f);

    readonly Range range; readonly Match match; readonly Place[] places; readonly Random dice; readonly List<Bot> all = [];
    Person her; float herNoise;
    public IReadOnlyList<Bot> All => all; public int Alive { get; private set; } public string? Killer { get; private set; }
    public Action<string, string, int, bool>? Told;                                                       // killer, victim, weapon (-1: storm), hers
    public Func<float, bool, int, bool>? HurtHer;                                                         // damage, head, by whom; true when it killed

    public Bots(int count, Range range, Match match, Place[] places, int seed)
    {
        this.range = range; this.match = match; this.places = places; dice = new(seed); var names = Names.ToArray(); dice.Shuffle(names); Alive = count = Math.Min(count, Most);
        var (x0, z0, x1, z1) = match.Path; float dx = x1 - x0, dz = z1 - z0, whole = MathF.Sqrt(dx * dx + dz * dz); dx /= whole; dz /= whole;
        for (var i = 0; i < count; i++)
        {
            var b = new Bot(i, names[i], MathF.Pow(dice.NextSingle(), 1.4f), dice.NextSingle()); all.Add(b);
            // where to come down: a place with something in it, not further from the course of the plane than a parachute goes
            for (var k = 0; k < 60; k++)
            {
                if (places.Length == 0) { b.LandX = R(-200, 200); b.LandZ = R(-200, 200); } else { var p = places[dice.Next(places.Length)]; (b.LandX, b.LandZ) = (p.X, p.Z); }
                var along = (b.LandX - x0) * dx + (b.LandZ - z0) * dz; var aside = MathF.Abs((b.LandX - x0) * dz - (b.LandZ - z0) * dx); b.JumpAt = along - R(20, 110); if (aside < 230 && (k > 40 || all.All(q => q == b || b.Id % 5 == 0 || (q.LandX - b.LandX) * (q.LandX - b.LandX) + (q.LandZ - b.LandZ) * (q.LandZ - b.LandZ) > 45 * 45))) break;      // most look for a place of their own; one in five does not care
            }
        }
    }
    float R(float a, float b) => a + (b - a) * dice.NextSingle();
    /// <summary>-1..1, mostly near 0.</summary>
    float Bell() => (dice.NextSingle() + dice.NextSingle() + dice.NextSingle()) * 2 / 3 - 1;

    public Person Of(int id) => id == Player ? her : id >= 0 && id < all.Count && all[id] is var b ? new(b.X, b.Y, b.Z, b.Speed, b.Body.Alive && b.Air == Air.Ground, b.Air) : default;

    public void See(Person player, bool shooting) { her = player; if (shooting) { herNoise = .3f; } }

    public int Step(float dt, ReadOnlySpan<BotIn> given, Span<BotOut> told)
    {
        var n = Math.Min(all.Count, Math.Min(given.Length, told.Length)); if (herNoise > 0) { herNoise -= dt; if (dice.NextSingle() < dt * 6) Noise(her.X, her.Z, Player, 95); }
        push = Math.Clamp((Alive - Plan + 2) / 6, 0, 1); for (var i = 0; i < n; i++)
        {
            var b = all[i]; ref readonly var g = ref given[i]; ref var o = ref told[i]; o = default; b.Me.Heard = Heard.None; (b.X, b.Y, b.Z, b.Speed) = (g.X, g.Y, g.Z, g.Speed);
            if (!b.Body.Alive) b.Dead += dt; else { if (b.Air != Air.Ground) Fly(b, g); else { Storm(b, dt); if (b.Body.Alive) { Sense(b, g, dt); Decide(b, g, dt); o.Rays = Hands(b, dt); } } }
            o.Alive = b.Body.Alive ? 1 : 0; o.Air = b.Air; o.Stance = (int)b.Stance; o.Weapon = b.Me.Hand.W.Item; o.Vest = b.Me.VestLevel; o.Helmet = b.Me.HelmetLevel; o.Pack = b.Me.PackLevel; o.Look = b.Look; o.Target = b.Ready ? b.Target : -1; o.Busy = (int)b.Me.Busy; o.BusyT = b.Me.BusyT;
            o.GoalX = b.GoalX; o.GoalZ = b.GoalZ; o.Pace = b.Pace * b.Me.Hand.W.Pace; o.OffYaw = b.OffYaw; o.OffPitch = b.OffPitch; o.Dead = b.Dead; o.Spread = b.Me.Spread(true, b.Speed, true, b.Stance) * MathF.PI / 180;
        }
        return n;
    }

    void Fly(Bot b, in BotIn g)
    {
        (b.GoalX, b.GoalZ) = (b.LandX, b.LandZ);
        if (b.Air == Air.Plane) { if (match.DoorsOpen && match.Flown >= b.JumpAt || match.MustJump) b.Air = Air.Fall; }
        else if (g.Landed != 0) { b.Air = Air.Ground; b.Think = 0; }
    }

    void Storm(Bot b, float dt) { if (match.Outside(b.X, b.Z) > 0 && match.Hurt > 0) { if ((b.Burn += dt) >= 1) { b.Burn -= 1; if (b.Body.Wound(match.Hurt)) Fall(b, null, -1, false); } } else b.Burn = 0; }

    // ---- what it knows of the others
    void Sense(Bot b, in BotIn g, float dt)
    {
        b.Alarm -= dt; if (b.Target >= 0 && !Of(b.Target).There) Forget(b);
        if (b.Look >= 0 && b.Look == b.Target) { var t = Of(b.Target); if (g.Clear != 0) { b.Seen += dt; b.Lost = 0; (b.LastX, b.LastZ) = (t.X, t.Z); } else { b.Lost += dt; if (b.Lost > .8f) b.Seen = Math.Max(0, b.Seen - dt * 2); } if (b.Lost > 9) Forget(b); }
        else if (b.Look >= 0 && g.Clear != 0) { b.Target = b.Look; b.Seen = 0; b.Lost = 0; var t = Of(b.Target); (b.LastX, b.LastZ) = (t.X, t.Z); b.Move = 0; }
        if ((b.Glance -= dt) > 0) return; b.Glance = R(.22f, .40f);
        // somebody nearer, or anybody at all: one candidate at a time gets the engine's ray
        int best = -1; var near = b.Target >= 0 && b.Lost < 1.5f ? b.Far(b.LastX, b.LastZ) * .55f : 170f; void Weigh(int id)
        {
            if (id == b.Id || id == b.Target) return; var p = Of(id); if (!p.There) return; var d = b.Far(p.X, p.Z); if (d >= near || MathF.Abs(p.Y - b.Y) > 45) return;
            var side = MathF.Abs(MathF.IEEERemainder(MathF.Atan2(p.X - b.X, p.Z - b.Z) - b.Yaw, MathF.Tau)); if (d > 14 && b.Alarm <= 0 && (side > 1.05f || d > 60 + 60 * b.Skill)) return; if (id != Player && d > (Notice + NoticeMore * push) * (.6f + .8f * b.Nerve) * (match.Step > 2 ? 1.5f : 1)) return;
            if (id == Player && d > 22 && all.Count(q => q.Body.Alive && q.Target == Player && q.Lost < 3) >= 3) return;            // never the whole island against her
            near = d; best = id;
        }
        foreach (var q in all) Weigh(q.Id); Weigh(Player); b.Look = best >= 0 && (b.Target < 0 || dice.Next(3) == 0) ? best : b.Target;
    }
    static void Forget(Bot b) { b.Target = b.Look = -1; b.Seen = 0; b.Lost = 99; b.Ready = b.Flee = false; b.Think = 0; }
    void Noise(float x, float z, int who, float reach)
    {
        foreach (var b in all) { if (b.Id == who || !b.Body.Alive || b.Air != Air.Ground || b.Target >= 0 && b.Lost < 2) continue; var d = b.Far(x, z); if (d > reach) continue; b.Alarm = 3; b.Yaw = MathF.Atan2(x - b.X, z - b.Z); if (b.Want < 0 && b.Me.Slot != Fighter.KnifeSlot && dice.NextSingle() < b.Nerve * (who == Player ? .3f : .25f * push)) { Go(b, x + R(-9, 9), z + R(-9, 9), 5); b.Think = R(3, 6); } }
    }

    // ---- what it does about it
    static bool Armed(Bot b) => b.Me.Hands[0] is not null || b.Me.Hands[1] is not null || b.Me.Hands[2] is not null;
    static bool Loaded(Bot b) => !b.Me.Hand.W.Melee && (b.Me.Hand.Mag > 0 || b.Me.Count(b.Me.Hand.W.Ammo) > 0);
    /// <summary>With nothing to shoot, it looks for something first and leaves the fight to others.</summary>
    static bool CanShoot(Bot b) { for (var s = 0; s < 3; s++) if (b.Me.Hands[s] is { } h && (h.Mag > 0 || b.Me.Count(h.W.Ammo) > 0)) return true; return false; }
    static void Go(Bot b, float x, float z, float pace) { b.GoalX = x; b.GoalZ = z; b.Pace = pace; if (pace > 3) b.Stance = Stance.Stand; }

    void Decide(Bot b, in BotIn g, float dt)
    {
        b.Think -= dt; b.Move -= dt; b.Stay -= dt; if (g.Speed > .5f && !b.Ready) b.Yaw = MathF.Atan2(b.GoalX - b.X, b.GoalZ - b.Z);
        if (!Armed(b) && b.Target < 0) b.Me.Select(Fighter.KnifeSlot); else Choose(b);
        var fighting = b.Target >= 0 && b.Lost < 3.5f && (CanShoot(b) || b.Far(b.LastX, b.LastZ) < 3); var t = Of(b.Target); var d = b.Target >= 0 ? b.Far(b.LastX, b.LastZ) : 1e9f; b.Ready = fighting && b.Lost < 2.2f && (Loaded(b) || d < 4); if (b.Ready) b.Yaw = MathF.Atan2(b.LastX - b.X, b.LastZ - b.Z);
        var burning = match.Outside(b.X, b.Z) > 0; if ((burning || Late(b)) && b.Stay <= 0) { Inside(b); b.Stay = R(4, 7); b.Want = -1; b.Think = 3; }
        if (burning) return; if (b.Stay > 0 && !fighting) { if (b.Far(b.GoalX, b.GoalZ) < 2) b.Stay = 0; return; }
        if (fighting) { Fight(b, d); return; }
        if (b.Target >= 0 && b.Think <= 0) { if (b.Nerve > .35f && CanShoot(b)) { Go(b, b.LastX, b.LastZ, 4.5f); b.Think = 3; } else Forget(b); }          // where it was last seen
        if (b.Body.Health < 70 && b.Me.Busy == Busy.None && b.Me.Count(Items.Bandage) + b.Me.Count(Items.Kit) > 0 && (b.Body.Health < 45 || b.Me.Count(Items.Kit) > 0 || b.Body.Health < 74)) { b.Pace = 0; if (g.Speed < .3f) b.Me.Heal(); return; } if (b.Me.Busy == Busy.Heal) { b.Pace = 0; return; }
        if (!b.Me.Hand.W.Melee && b.Me.Hand.Mag < b.Me.Hand.W.Mag * .6f && b.Me.Count(b.Me.Hand.W.Ammo) > 0) b.Me.Reload();
        if (b.Want >= 0) { Take(b, g); if (b.Want >= 0) return; }
        if (b.Think > 0 && b.Far(b.GoalX, b.GoalZ) > 2.5f && g.Stuck == 0) return; b.Think = R(.5f, .9f); if (Seek(b)) return;
        if (b.Far(b.GoalX, b.GoalZ) < 2.5f || g.Stuck != 0 || b.Pace <= 0) { if (dice.NextSingle() < .25f) { b.Pace = 0; b.Think = R(1.5f, 5); b.Yaw += R(-1.6f, 1.6f); if (b.Me.Hands[0] is not null && dice.Next(2) == 0) b.Stance = Stance.Crouch; } else Wander(b); }
    }
    /// <summary>The ring is about to leave it out.</summary>
    bool Late(Bot b) { var (x, z, r) = match.Closed ? match.Zone : match.Next; var out_ = b.Far(x, z) - r * .85f; return out_ > 0 && (match.Closing || match.Left < out_ / 4.6f + 12 + 20 * (1 - b.Nerve)); }
    void Inside(Bot b) { var (x, z, r) = match.Closed ? match.Zone : match.Next; var a = MathF.Atan2(b.X - x, b.Z - z) + R(-.8f, .8f); var k = r * R(.2f, .75f); Go(b, x + MathF.Sin(a) * k, z + MathF.Cos(a) * k, 6.4f); }
    void Wander(Bot b)
    {
        var (x, z, r) = match.Closed ? match.Zone : match.Next; for (var i = 0; i < 12; i++)
        {
            float gx, gz; if (places.Length > 0 && match.Step < 4) { var p = places[dice.Next(places.Length)]; (gx, gz) = (p.X, p.Z); } else { var a = R(0, MathF.Tau); var k = MathF.Sqrt(dice.NextSingle()) * r * .9f; (gx, gz) = (x + MathF.Sin(a) * k, z + MathF.Cos(a) * k); }
            var d = b.Far(gx, gz); if (i < 11 && (d > 170 + i * 25 || d < 12 && r > 30 || MathF.Sqrt((gx - x) * (gx - x) + (gz - z) * (gz - z)) > r)) continue; Go(b, gx, gz, match.Step < 3 ? 6.4f : 4.5f); b.Think = 12; return;
        }
    }

    // ---- things
    static float Value(Bot b, Ground g)
    {
        var i = Items.All[g.Item]; var m = b.Me; bool long_ = m.Hands[0] is not null || m.Hands[1] is not null; switch (i.Kind)
        {
            case Kind.Weapon: var w = Items.Weapons[g.Item]; if (w.Melee) return 0; if (w.Pistol) return !long_ && m.Hands[2] is null ? 6 : 0; if (m.Hands[0] is null) return 12 + Worth[g.Item]; if (m.Hands[0]!.W.Item == g.Item || m.Hands[1]?.W.Item == g.Item) return 0; if (m.Hands[1] is null) return 3 + Worth[g.Item] * .3f; return Worth[g.Item] - Math.Min(Worth[m.Hands[0]!.W.Item], Worth[m.Hands[1]!.W.Item]) > 3 ? 4 : 0;
            case Kind.Ammo: return m.Hands.Any(h => h is not null && h.W.Ammo == g.Item) && m.Count(g.Item) < i.Stack * 3 ? 6 : 0;
            case Kind.Heal: return g.Item == Items.Kit ? m.Count(g.Item) < 2 ? 5 : 0 : m.Count(g.Item) < 6 ? 4 : 0;
            case Kind.Vest: return i.Level > m.VestLevel ? 5 + i.Level : 0; case Kind.Helmet: return i.Level > m.HelmetLevel ? 5 + i.Level : 0; case Kind.Pack: return i.Level > m.PackLevel ? 2 + i.Level : 0; default: return 0;
        }
    }
    bool Seek(Bot b)
    {
        var armed = b.Me.Hands[0] is not null; var reach = armed ? 24f : 42f; Ground? best = null; var most = 0f; foreach (var g in range.Around(b.X, b.Z, reach)) { if (g.Stock || g.Away > 0 || MathF.Abs(g.Y - b.Y) > 2.2f || match.Outside(g.X, g.Z) > 0 || b.Hopeless.Contains(g.Uid)) continue; var v = Value(b, g); if (v <= 0) continue; v /= 5 + b.Far(g.X, g.Z); if (v > most) { most = v; best = g; } }
        if (best is null) return false; b.Want = best.Uid; Go(b, best.X, best.Z, b.Far(best.X, best.Z) > 9 ? 6.4f : 4.5f); b.Think = 4 + b.Far(best.X, best.Z) / 3; return true;
    }
    void Take(Bot b, in BotIn g)
    {
        var d = b.Far(b.GoalX, b.GoalZ); if (d > 1.5f) { if (g.Stuck != 0 || b.Think <= 0) { b.Hopeless.Add(b.Want); b.Want = -1; } return; }
        var it = range.Near(b.X, b.Y, b.Z, 2.2f).FirstOrDefault(q => q.Uid == b.Want && !q.Stock); if (it is null) { b.Hopeless.Add(b.Want); b.Want = -1; b.Think = 0; return; }
        if (b.Me.Equip(it.Item, it.Count) is { } old) { if (old.Item == it.Item && Items.All[it.Item].Kind != Kind.Weapon) range.Taken(it, old.Count); else { range.Taken(it, 0); if (old.Item >= 0) range.Put(old.Item, old.Count, b.X, b.Y + .04f, b.Z); } } else b.Hopeless.Add(it.Uid);
        b.Want = -1; b.Think = R(.15f, .45f); b.Pace = 0;
    }
    /// <summary>The arm for the distance, among the ones that can shoot.</summary>
    void Choose(Bot b)
    {
        if (b.Me.Busy is Busy.Draw or Busy.Heal || b.Me.Busy == Busy.Reload && b.Lost > .5f) return; var d = b.Target >= 0 ? b.Far(b.LastX, b.LastZ) : 30f; int best = Fighter.KnifeSlot; var most = -1f;
        for (var s = 0; s < 3; s++) if (b.Me.Hands[s] is { } h && (h.Mag > 0 || b.Me.Count(h.W.Ammo) > 0)) { var v = Worth[h.W.Item] - MathF.Max(0, d - h.W.Far) * .15f - (h.W.Item == 4 && d < 25 ? 5 : 0) + (h.W.Item == 5 && d < 12 ? 6 : 0) + (s == b.Me.Slot ? 2.5f : 0) - (h.Mag == 0 ? 2 : 0); if (v > most || best == Fighter.KnifeSlot) { most = v; best = s; } }
        if (best != b.Me.Slot) b.Me.Select(best);
    }

    // ---- a fight: keeps the distance its weapon likes, never stands still for long, goes away to heal
    void Fight(Bot b, float d)
    {
        b.Want = -1; var w = b.Me.Hand.W; if (b.Move > 0) return; float ax = (b.LastX - b.X) / Math.Max(.1f, d), az = (b.LastZ - b.Z) / Math.Max(.1f, d);
        b.Flee = b.Body.Health < 38 && b.Me.Count(Items.Bandage) + b.Me.Count(Items.Kit) > 0 && dice.NextSingle() < .75f || !Loaded(b) && d > 6;
        if (b.Flee) { var s = R(-9, 9); Go(b, b.X - ax * 22 - az * s, b.Z - az * 22 + ax * s, 6.4f); b.Move = R(2.2f, 3.6f); return; }
        var (near, far) = w.Melee ? (0f, 1f) : w.Item switch { 5 => (4f, 12f), 0 or 1 => (7f, 24f), 4 => (45f, 170f), _ => (14f, 60f) }; var ahead = d > far ? Math.Min(d - far + 4, 14) : d < near ? -6 : R(-3, 3); var aside = R(2.5f, 6.5f) * (dice.Next(2) * 2 - 1);
        if (b.Lost > 1.2f) { ahead = b.Nerve > .3f ? Math.Min(d, 9) : 0; aside *= .6f; }                       // comes to look
        var calm = d > 24 && dice.NextSingle() < .38f; b.Stance = calm && dice.Next(4) != 0 ? Stance.Crouch : Stance.Stand; if (calm) { b.Pace = 0; b.Move = R(1.1f, 2.6f); return; }
        Go(b, b.X + ax * ahead - az * aside, b.Z + az * ahead + ax * aside, d > far || w.Melee ? 5.6f : 3.0f); b.Move = R(.8f, 1.7f);
    }

    int Hands(Bot b, float dt)
    {
        var w = b.Me.Hand.W; var d = b.Target >= 0 ? b.Far(b.LastX, b.LastZ) : 0; var react = float.Lerp(.75f, .28f, b.Skill) + Math.Min(.5f, d * .006f) + (b.Target == Player ? .15f : 0); var can = b.Ready && !b.Flee && b.Lost < .5f && b.Seen > react && (w.Melee ? d < 2 : d < w.Far * 1.5f);
        b.Rest -= dt; if (can && b.Burst <= 0 && b.Rest <= 0) { b.Burst = w.Auto ? R(.25f, .55f) + (d < 14 ? .5f : 0) : .06f; Aim(b, d); } if (!can) b.Burst = 0;
        b.Trigger = b.Burst > 0; if (b.Trigger && (b.Burst -= dt) <= 0) b.Rest = w.Auto ? R(.22f, .6f) : w.Every * .9f + R(.05f, .45f) * (1.3f - b.Skill);
        if (b.Ready && !w.Melee && b.Me.Hand.Mag == 0) b.Me.Reload(); var rays = b.Me.Step(dt, b.Trigger, b.Ready, b.Speed < 1.6f || b.Me.Busy != Busy.Heal);
        if (rays > 0) { if (w.Auto) { b.OffYaw += Bell() * .006f; b.OffPitch += .0022f + Bell() * .003f; } if (!w.Melee && dice.Next(3) == 0) Noise(b.X, b.Z, b.Id, 80); } return rays;
    }
    /// <summary>Points again. The first shots after seeing somebody are the worst; running, theirs or its own, spoils them all.</summary>
    void Aim(Bot b, float d)
    {
        var t = Of(b.Target); var e = float.Lerp(2.5f, .75f, b.Skill) * (1 + 1.9f * MathF.Exp(-b.Seen / 1.2f)) * (1 + .10f * t.Speed) * (1 + .10f * b.Speed) * (b.Stance == Stance.Crouch ? .8f : 1) * (b.Me.Hand.W.Item == 4 ? .45f : 1) * (b.Target == Player ? 1.2f : float.Lerp(Worst, Worse, push)) + (d < 6 ? 1.2f : 0);
        b.OffYaw = Bell() * e * 1.6f * MathF.PI / 180; b.OffPitch = Bell() * e * 1.1f * MathF.PI / 180;
    }

    // ---- hits
    /// <summary>A ray of bot `by` reached somebody.</summary>
    public HitOut Hit(int by, int who, bool head, float distance)
    {
        if (by < 0 || by >= all.Count) return default; var w = all[by].Me.Hand.W; var damage = w.At(distance) * (head ? w.Head : 1);
        if (who == Player) { if (HurtHer is null) return default; damage *= Kinder; var fell = HurtHer(damage, head, by); if (fell) { all[by].Kills++; Killer = all[by].Name; } return new() { Damage = damage, Head = head ? 1 : 0, Fell = fell ? 1 : 0 }; }
        return who >= 0 && who < all.Count && who != by ? Wound(all[who], damage * Softer, head, by, w.Item) : default;
    }
    /// <summary>by: a bot, or the player.</summary>
    public HitOut Wound(Bot b, float damage, bool head, int by, int weapon)
    {
        if (!b.Body.Alive || b.Air == Air.Plane) return default; var plates = b.Me.Vest + b.Me.Helmet; var was = b.Body.Health; var fell = b.Me.Hurt(damage, head); var from = Of(by); b.Alarm = 4; if (b.Me.Busy == Busy.Heal) b.Pace = 5;
        if (b.Target < 0 || b.Lost > 1 && b.Target != by) { b.Target = b.Look = by; b.Seen = 0; b.Lost = .3f; (b.LastX, b.LastZ) = (from.X, from.Z); b.Move = 0; b.Stay = Math.Min(b.Stay, 1); }
        if (fell) { if (by >= 0 && by < all.Count) { all[by].Kills++; all[by].Move = 0; } Fall(b, by == Player ? null : all[by].Name, weapon, by == Player); } return new() { Damage = was - b.Body.Health, Head = head ? 1 : 0, Fell = fell ? 1 : 0, Plate = b.Me.Vest + b.Me.Helmet < plates ? 1 : 0 };
    }
    /// <summary>Everything it carried stays on the ground around it.</summary>
    void Fall(Bot b, string? by, int weapon, bool hers)
    {
        Alive--; var k = 0; void Drop(int item, int n) { if (n <= 0) return; var a = k * 2.4f; var r = .35f + .13f * k++; range.Put(item, n, b.X + MathF.Cos(a) * r, b.Y + .05f, b.Z + MathF.Sin(a) * r); }
        for (var s = 0; s < 3; s++) if (b.Me.Hands[s] is { } h) Drop(h.W.Item, h.Mag); foreach (var (item, n) in b.Me.Bag.ToArray()) Drop(item, n);
        if (b.Me.VestLevel > 0) Drop(Items.Vest1 - 1 + b.Me.VestLevel, (int)b.Me.Vest); if (b.Me.HelmetLevel > 0) Drop(Items.Helmet1 - 1 + b.Me.HelmetLevel, (int)b.Me.Helmet); if (b.Me.PackLevel > 0) Drop(Items.Pack1 - 1 + b.Me.PackLevel, 1); Told?.Invoke(by ?? "", b.Name, weapon, hers);
    }
}
