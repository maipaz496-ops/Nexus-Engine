// One match: the plane that crosses the island, the jump, the parachute, the ring that closes and who is left. Metres and seconds; x to the east, z to the south.
namespace Royale;

public enum Air { Ground, Plane, Fall, Chute }
public enum Stage { Training, Playing, Won, Lost }

/// <summary>How the plane flies. Doors open over the island only.</summary>
public sealed record Flight(float Height = 420, float Speed = 58, float Aside = 170, float Reach = 780, float Doors = 440);

/// <summary>One step of the ring: it waits, closes to a radius, and hurts this much a second from then on.</summary>
public sealed record Ring(float Wait, float Close, float Radius, float Hurt);

public sealed class Match
{
    public static readonly Flight Plan = new();
    public static readonly Ring[] Rings = [new(110, 70, 330, 1), new(60, 55, 190, 2), new(45, 45, 105, 4), new(35, 35, 55, 7), new(25, 30, 24, 10), new(15, 25, 8, 14)];
    public const float Whole = 720, OpenAt = 110;                              // first radius: all the island is inside; metres over the ground where the parachute opens by itself

    readonly Random dice;
    readonly float dx, dz, ax, az;                                             // course of the plane and the point it starts from
    (float X, float Z, float R) from = (0, 0, Whole);
    float clock;                                                               // of the present step of the ring

    public Match(int seed)
    {
        dice = new(seed); var turn = dice.NextSingle() * MathF.Tau; var aside = (dice.NextSingle() * 2 - 1) * Plan.Aside;
        (dx, dz) = (MathF.Sin(turn), MathF.Cos(turn)); (ax, az) = (dz * aside - dx * Plan.Reach, -dx * aside - dz * Plan.Reach);
        Next = Choose(0, 0, 380);
    }

    public float Seconds { get; private set; }
    public float Flown => Math.Min(Seconds * Plan.Speed, 2 * Plan.Reach);
    public bool PlaneThere => Seconds * Plan.Speed < 2 * Plan.Reach;
    public (float X, float Y, float Z) Plane => (ax + dx * Flown, Plan.Height, az + dz * Flown);
    public float PlaneYaw => MathF.Atan2(-dx, -dz);
    public (float X0, float Z0, float X1, float Z1) Path => (ax, az, ax + dx * 2 * Plan.Reach, az + dz * 2 * Plan.Reach);
    bool Over => Plane is var p && MathF.Abs(p.X) < Plan.Doors && MathF.Abs(p.Z) < Plan.Doors;
    public bool DoorsOpen => Over;
    bool been; public bool MustJump { get; private set; }                      // the island is ending

    public int Step { get; private set; }                                      // of Rings; Rings.Length: closed for good
    public bool Closing => Step < Rings.Length && clock > Rings[Step].Wait;
    public bool Closed => Step == Rings.Length;
    public float Left => Closed ? 0 : Closing ? Rings[Step].Wait + Rings[Step].Close - clock : Rings[Step].Wait - clock;     // seconds to the next change
    public (float X, float Z, float R) Zone { get; private set; } = (0, 0, Whole);
    public (float X, float Z, float R) Next { get; private set; }
    public float Hurt => Step == 0 && !Closing ? 0 : Rings[Math.Min(Step, Rings.Length - 1)].Hurt;

    /// <summary>Somewhere wholly inside the ring of now, and on the island.</summary>
    (float, float, float) Choose(float x, float z, float land)
    {
        var r = Rings[Step].Radius; var room = Step == 0 ? 210 : Zone.R - r;
        for (var i = 0; ; i++) { var a = dice.NextSingle() * MathF.Tau; var d = MathF.Sqrt(dice.NextSingle()) * room; var (cx, cz) = (x + MathF.Sin(a) * d, z + MathF.Cos(a) * d); if (i > 40 || MathF.Abs(cx) < land && MathF.Abs(cz) < land) return (cx, cz, r); }
    }

    /// <summary>True when the ring has something new to say.</summary>
    public bool Go(float dt)
    {
        Seconds += dt; if (Over) been = true; else if (been || !PlaneThere) MustJump = true;
        if (Closed) return false; var was = Closing; clock += dt; var ring = Rings[Step];
        if (Closing) { var t = Math.Clamp((clock - ring.Wait) / ring.Close, 0, 1); Zone = (from.X + (Next.X - from.X) * t, from.Z + (Next.Z - from.Z) * t, from.R + (Next.R - from.R) * t); }
        if (clock < ring.Wait + ring.Close) return Closing != was;
        Zone = from = Next; Step++; clock = 0; if (!Closed) Next = Choose(Zone.X, Zone.Z, 380); return true;
    }

    /// <summary>Metres to the ring from outside; 0 inside.</summary>
    public float Outside(float x, float z) => Math.Max(0, MathF.Sqrt((x - Zone.X) * (x - Zone.X) + (z - Zone.Z) * (z - Zone.Z)) - Zone.R);
}
