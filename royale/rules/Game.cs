// One call per picture: what the body did goes in, what it may do and the lines for the screen come out.
// Lines: "kind|text". Kinds: goal, note, big; slot|n|name|rounds|1 if in hand; near|uid|name|note; row|item|name|note|verb (the bag).
using System.Globalization;

namespace Royale;

public sealed class Game
{
    readonly Body body = new();
    readonly Training course = new();
    readonly Fighter me;
    public Range Range { get; } = new();
    readonly System.Text.StringBuilder lines = new();
    readonly Random dice = new(7);
    readonly string record;
    float best = float.PositiveInfinity, noteLeft, deadFor;
    string note = "";

    public Game(string saveDir)
    {
        me = new(body);
        record = Path.Combine(saveDir, "training.txt");
        if (File.Exists(record) && float.TryParse(File.ReadAllText(record), CultureInfo.InvariantCulture, out var t) && t > 0) best = t;
    }

    public string Step(in In i, out Out o)
    {
        o = default; noteLeft -= i.Dt; Range.Step(i.Dt); me.Heard = Heard.None;
        if (i.Restart != 0) { course.Restart(); Respawn(ref o); Say("De nuevo desde el principio"); }
        if (body.Alive)
        {
            body.Move(i);
            if (i.Landed > 0 && body.Land(i.Landed) is > 0 and var d) Say(body.Alive ? $"Caída: -{d:0}" : "Caíste de muy alto");
            if (body.Alive && InYard(i) && course.Move(i)) Reached();
            if (body.Alive) Fight(i, ref o);
        }
        else if ((deadFor += i.Dt) > 2.5f) Respawn(ref o);

        var m = Moves.Of(i.Stance); var sprint = body.CanSprint(i.Stance);
        o.CanSprint = sprint ? 1 : 0; o.MaxSpeed = !body.Alive ? 0 : (sprint && i.WantsSprint != 0 && i.Aim == 0 && i.Fire == 0 && me.Busy != Busy.Heal ? m.Sprint : m.Run) * me.Hand.W.Pace * (me.Busy == Busy.Heal ? .35f : i.Aim != 0 ? .55f : 1) * (1 - .5f * Math.Clamp(i.Wet / .9f, 0, 1)); o.JumpSpeed = body.Alive ? m.Jump : 0;
        o.Health = body.Health; o.Stamina = body.Stamina; o.Alive = body.Alive ? 1 : 0; o.Checkpoint = course.Next;
        if (!course.Done && InYard(i)) { var k = Training.Marks[course.Next]; (o.MarkX, o.MarkY, o.MarkZ, o.HasMark) = (k.X, k.Y, k.Z, 1); }
        o.Weapon = me.Hand.W.Item; o.Mag = me.Hand.Mag; o.Reserve = me.Hand.W.Melee ? 0 : me.Count(me.Hand.W.Ammo); o.Slot = me.Slot; o.Busy = (int)me.Busy; o.BusyT = me.BusyT; o.Heard = (int)me.Heard; o.VestLevel = me.VestLevel; o.HelmetLevel = me.HelmetLevel; o.PackLevel = me.PackLevel;
        o.Grenades = me.Count(Items.Grenade); o.Heals = me.Count(Items.Bandage) + me.Count(Items.Kit); o.ThingsRevision = Range.Revision; o.Fov = me.Hand.W.Fov; o.Reach = me.Hand.W.Reach; o.Spread = me.Spread(i.Aim != 0, i.Speed, i.Grounded != 0, i.Stance) * MathF.PI / 180;
        o.Vest = me.VestLevel == 0 ? 0 : me.Vest / Items.Plate(me.VestLevel); o.Helmet = me.HelmetLevel == 0 ? 0 : me.Helmet / Items.Plate(me.HelmetLevel);
        return Screen(i);
    }

    void Fight(in In i, ref Out o)
    {
        if (i.Slot >= 0) me.Select(i.Slot);
        if (i.Reload != 0) me.Reload();
        if (i.Heal != 0 && !me.Heal()) Say(o.Heals == 0 && me.Count(Items.Bandage) + me.Count(Items.Kit) == 0 ? "No tenés con qué curarte" : "Ahora no hace falta");
        if (i.Throw != 0 && me.Spend(Items.Grenade, 1) > 0) o.Thrown = 1;
        if (i.Action != 0) Do(i.Action, i.Arg, i);
        var before = me.Hand; o.Rays = me.Step(i.Dt, i.Fire != 0, i.Aim != 0, i.Speed < 1.6f);
        if (o.Rays > 0 && !before.W.Melee)
        {
            shot = before.W; Range.Fired++; landed = false; var k = MathF.PI / 180 * (i.Stance == Stance.Prone ? .55f : i.Stance == Stance.Crouch ? .8f : 1) * (i.Aim != 0 ? .85f : 1); o.KickUp = before.W.KickUp * k; o.KickSide = before.W.KickSide * k * (dice.NextSingle() * 2 - 1);
        }
        else if (o.Rays > 0) shot = before.W;
        // ammunition for what she carries is picked up by walking over it
        foreach (var g in Range.Near(i.X, i.Y, i.Z, 1.1f)) if (Items.All[g.Item].Kind == Kind.Ammo && !g.Stock) { var n = me.Take(g.Item, g.Count); if (n > 0) { me.Heard |= Heard.Pick; Range.Taken(g, g.Count - n); break; } }
    }
    Weapon shot = Items.Weapons[Items.Knife]; bool landed;

    /// <summary>1 take from the ground (uid), 2 use from the bag (item), 3 drop from the bag (item), 4 drop what is in a hand (slot).</summary>
    void Do(int action, int arg, in In i)
    {
        float x = i.X - MathF.Sin(i.Yaw) * .8f, z = i.Z - MathF.Cos(i.Yaw) * .8f;
        if (action == 1)
        {
            if (Range.Near(i.X, i.Y, i.Z).FirstOrDefault(g => g.Uid == arg) is not { } g) return; var item = Items.All[g.Item];
            if (me.Equip(g.Item, g.Count) is not { } old) { Say(item.Kind is Kind.Vest or Kind.Helmet or Kind.Pack ? "Ya tenés uno mejor" : "No entra más en la mochila"); return; }
            me.Heard |= Heard.Pick; if (old.Item == g.Item && item.Kind is not Kind.Weapon) { Range.Taken(g, old.Count); return; }
            Range.Taken(g, 0); if (old.Item >= 0) Range.Put(old.Item, old.Count, x, i.Y + .04f, z);
        }
        else if (action == 2) { if (!me.Heal(arg)) Say("Ahora no hace falta"); }
        else if (action == 3) { var n = me.Spend(arg, Math.Max(1, Items.All[arg].Stack)); if (n > 0) { Range.Put(arg, n, x, i.Y + .04f, z); me.Heard |= Heard.Switch; } }
        else if (action == 4 && me.Let(arg) is { } let) { Range.Put(let.Item, let.Count, x, i.Y + .04f, z); me.Heard |= Heard.Switch; }
    }

    public HitOut Hit(int target, bool head, float distance)
    {
        if (target < 0 || target >= Range.Targets.Length) return default; if (!landed) { landed = true; Range.Landed++; }
        return Felled(Range.Targets[target].Hit(shot.At(distance) * (head ? shot.Head : 1), head), head);
    }
    HitOut Felled((float Damage, bool Fell, bool Plate) r, bool head) { if (r.Fell) Range.Felled++; return new() { Damage = r.Damage, Head = head ? 1 : 0, Fell = r.Fell ? 1 : 0, Plate = r.Plate ? 1 : 0 }; }
    public HitOut Blast(int target, float distance)
    {
        const float full = 2.5f, end = 7.5f; var d = 120 * Math.Clamp((end - distance) / (end - full), 0, 1); if (d <= 0) return default;
        if (target >= 0) return target < Range.Targets.Length ? Felled(Range.Targets[target].Hit(d, false), false) : default;
        if (body.Alive && me.Hurt(d, false)) Say("Te alcanzó tu granada"); return new() { Damage = d };
    }

    void Reached()
    {
        if (!course.Done) { Say("Bien"); return; }
        var t = course.Seconds;
        if (t >= best) { Say($"Recorrido completo: {t:0.0} s. Récord: {best:0.0} s", 8); return; }
        best = t; Say($"Recorrido completo: {t:0.0} s. ¡Nuevo récord!", 8); Save();
    }

    void Respawn(ref Out o)
    {
        body.Heal(); deadFor = 0; o.Respawn = 1;
        var at = course.Next == 0 ? Training.Start : Training.Marks[course.Next - 1];
        (o.SpawnX, o.SpawnY, o.SpawnZ) = (at.X, at.Y + .05f, at.Z);
    }

    void Say(string s, float seconds = 3) { note = s; noteLeft = seconds; }

    string Screen(in In i)
    {
        lines.Clear(); if (!body.Alive) return Goal(i) + "\nbig|Eliminada"; lines.Append(Goal(i)); if (noteLeft > 0) lines.Append("\nnote|").Append(note);
        for (var s = 0; s < Fighter.Slots; s++) if (me.Hands[s] is { } h) lines.Append("\nslot|").Append(s).Append('|').Append(Items.All[h.W.Item].Name).Append('|').Append(h.W.Melee ? "" : $"{h.Mag}/{me.Count(h.W.Ammo)}").Append('|').Append(s != me.Slot ? 0 : !h.W.Melee && h.Mag * 5 <= h.W.Mag ? 2 : 1);
        var shown = 0; foreach (var g in Range.Near(i.X, i.Y, i.Z)) { if (shown++ == 4) break; var t = Items.All[g.Item]; lines.Append("\nnear|").Append(g.Uid).Append('|').Append(t.Name).Append('|').Append(t.Kind is Kind.Weapon or Kind.Vest or Kind.Helmet or Kind.Pack ? "" : "x" + g.Count); }
        lines.Append($"\nbag|{me.Load:0}/{me.Room:0}"); foreach (var (item, n) in me.Bag) lines.Append("\nrow|").Append(item).Append('|').Append(Items.All[item].Name).Append("|x").Append(n).Append('|').Append(Items.All[item].Kind == Kind.Heal ? "Usar" : "");
        return lines.ToString();
    }

    static bool InYard(in In i) => MathF.Abs(i.X) < 25 && i.Z is > -43 and < 34;

    string Goal(in In i)
    {
        if (!InYard(i)) return "";
        if (i.X < -2.4f && i.Z > -3) return Range.Fired == 0 ? "goal|Polígono: agarrá un arma de las mesas" : $"goal|Polígono   derribados {Range.Felled}   puntería {100f * Range.Landed / Range.Fired:0} %";
        return course.Done ? "goal|Entrenamiento terminado" : $"goal|{course.Next + 1}/{Training.Marks.Length}  {Training.Marks[course.Next].Teaches}";
    }

    public void Save() { if (float.IsFinite(best)) File.WriteAllText(record, best.ToString(CultureInfo.InvariantCulture)); }
}
