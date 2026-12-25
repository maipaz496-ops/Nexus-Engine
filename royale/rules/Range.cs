// The shooting range of the training ground: tables with everything, and targets that get up again. Places as in src/level.cpp.
namespace Royale;

public sealed class Ground(int uid, int item, int count, float x, float y, float z, bool stock)
{
    public int Uid => uid; public int Item => item; public int Count { get; set; } = count; public float X => x; public float Y => y; public float Z => z;
    public bool Stock => stock;                      // comes back to its place on the table
    public float Away { get; set; }                  // seconds until it does
}

public sealed class Target(float x, float z, int plates, float sway = 0)
{
    public float X => x + (sway == 0 ? 0 : MathF.Sin(clock * .9f) * sway); public float Z => z; public int Plates => plates;
    public float Health { get; private set; } = 100; public float DownFor { get; private set; } float clock, vest = Items.Plate(plates), helmet = Items.Plate(plates);
    public bool Down => DownFor > 0;
    public void Step(float dt) { clock += Down ? 0 : dt; if (Down && (DownFor -= dt) <= 0) { DownFor = 0; Health = 100; vest = helmet = Items.Plate(plates); } }
    /// <summary>Damage done after plates, and whether that brought it down.</summary>
    public (float Damage, bool Fell, bool Plate) Hit(float damage, bool head)
    {
        if (Down) return (0, false, false); var before = vest + helmet; damage = Math.Min(Health, head ? Items.Through(damage, plates, ref helmet) : Items.Through(damage, plates, ref vest)); Health -= damage; if (Health <= .01f) DownFor = 3; return (damage, Down, vest + helmet < before);
    }
}

public sealed class Range
{
    public readonly List<Ground> Things = []; public readonly Target[] Targets = [new(-6, 20, 0), new(-9.5f, 16, 1), new(-3.6f, 12, 2), new(-9, 7, 0, 3), new(-6, 0, 0), new(3, -39, 0), new(-12.5f, 2.5f, 3)];
    public int Revision { get; private set; } = 1; int next = 1; public int Felled, Fired, Landed;

    public Range()
    {
        float x = -20; const float top = .84f;
        for (var w = 0; w < Items.Knife; w++) { Put(w, Items.Weapons[w].Mag, x, top, 30.55f, true); x += 1.75f; }
        x = -20.2f; foreach (var (i, n) in new[] { (9, 60), (9, 60), (10, 60), (10, 60), (11, 10), (12, 12), (8, 2), (13, 3), (14, 1) }) { Put(i, n, x, top, 28.05f, true); x += .62f; }
        x = -14.2f; for (var i = Items.Vest1; i < Items.All.Length; i++) { Put(i, Items.All[i].Kind is Kind.Pack ? 1 : (int)Items.Plate(Items.All[i].Level), x, top, 28.05f, true); x += .78f; }
    }
    public Ground Put(int item, int count, float x, float y, float z, bool stock = false) { var g = new Ground(next++, item, count, x, y, z, stock); Things.Add(g); Revision++; return g; }
    public void Step(float dt) { foreach (var t in Targets) t.Step(dt); foreach (var g in Things) if (g.Away > 0 && (g.Away -= dt) <= 0) { g.Away = 0; Revision++; } }
    public void Taken(Ground g, int left) { if (g.Stock) g.Away = 5; else if (left > 0) g.Count = left; else Things.Remove(g); Revision++; }
    public IEnumerable<Ground> Near(float x, float y, float z, float reach = 1.75f) => Things.Where(g => g.Away <= 0 && MathF.Abs(g.Y - y) < 1.6f && Sq(g.X - x) + Sq(g.Z - z) < reach * reach).OrderBy(g => Sq(g.X - x) + Sq(g.Z - z));
    static float Sq(float v) => v * v;
}
