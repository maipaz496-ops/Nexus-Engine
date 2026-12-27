// One call per picture: what the body did goes in, what it may do and the lines for the screen come out.
// Two stages share it: the training ground, where death lasts 2.5 s, and the match (Match.cs), where it is the end.
// Lines: "kind|text". Kinds: goal, note, big; slot|n|name|rounds|0 on the back, 1 in hand, 2 in hand and nearly empty|item|size of the magazine|AUTO or UNO; near|uid|name|note; row|item|name|note|verb (the bag); play|text; end|1 if won|title; stat|name|value.
using System.Globalization;

namespace Royale;

public sealed class Game
{
    readonly Body body = new();
    readonly Training course = new();
    Fighter me;
    Match? match; Stage stage; Air air; Place[] places = []; int seed, round; float ending, lived, burn; int passed;
    /// <summary>Other people alive (Bots.cs). A match without anybody is won by outliving the ring.</summary>
    public int Rivals => bots?.Alive ?? 0; int against; Bots? bots; int kills; string killer = ""; readonly List<(string Line, float Left)> feed = []; float hurtX, hurtZ, hurtAge = 9;
    public Range Range { get; } = new();
    readonly System.Text.StringBuilder lines = new();
    readonly Random dice = new(7);
    readonly string record; public Career Career { get; } bool counted;
    float best = float.PositiveInfinity, noteLeft, deadFor;
    string note = "";

    public Game(string saveDir)
    {
        me = new(body);
        record = Path.Combine(saveDir, "training.txt"); Career = new(saveDir);
        if (File.Exists(record) && float.TryParse(File.ReadAllText(record), CultureInfo.InvariantCulture, out var t) && t > 0) best = t;
    }

    /// <summary>Where things can lie. Seed 0: by the clock.</summary>
    public void Places(Place[] list, int from) { places = list; seed = from != 0 ? from : Environment.TickCount; Scatter(); }
    void Scatter() { Range.Clear(); new Loot(seed + round).Fill(places, (item, count, x, y, z) => Range.Put(item, count, x, y, z)); }

    void Begin(ref Out o, int rivals)
    {
        counted = false; kills = 0; killer = ""; feed.Clear(); hurtAge = 9;
        round++; Scatter(); me = new(body); body.Heal(); match = new(seed * 31 + round); stage = Stage.Playing; air = Air.Plane; bots = rivals > 0 ? new(rivals, Range, match, places, seed * 17 + round) { Told = Tell, HurtHer = Shot } : null; against = Rivals; ending = lived = burn = 0; noteLeft = 0; o.Respawn = 1; (o.SpawnX, o.SpawnY, o.SpawnZ) = match.Plane;
    }
    /// <summary>A match that ended goes to her record, once.</summary>
    void Count()
    {
        counted = true; Career.Played(stage == Stage.Won ? 1 : Rivals + 1, against + 1, kills, passed, stage == Stage.Won);
    }
    void Leave(ref Out o) { match = null; bots = null; stage = Stage.Training; air = Air.Ground; me = new(body); round++; Scatter(); course.Restart(); Respawn(ref o); }

    void Tell(string by, string who, int weapon, bool hers)
    {
        if (hers) { kills++; Say($"Eliminaste a {who}", 2.5f); } feed.Add(($"feed|{(hers ? "Vos" : by)}|{who}|{weapon}|{(hers ? 1 : 0)}", 5)); if (feed.Count > 4) feed.RemoveAt(0);
    }
    /// <summary>A bot's ray reached her.</summary>
    bool Shot(float damage, bool head, int by)
    {
        if (!body.Alive || stage != Stage.Playing || air == Air.Plane) return false; var p = bots!.Of(by); (hurtX, hurtZ, hurtAge) = (p.X, p.Z, 0); var fell = me.Hurt(damage, head); stung = true; if (fell) { killer = bots.All[by].Name; feed.Add(($"feed|{killer}|Vos|{bots.All[by].Me.Hand.W.Item}|2", 6)); } return fell;
    }
    bool stung, lobby;
    public int Others(float dt, ReadOnlySpan<BotIn> given, Span<BotOut> told) => bots is null || match is null ? 0 : bots.Step(dt, given, told);
    public HitOut BotHit(int by, int who, bool head, float distance) => bots?.Hit(by, who, head, distance) ?? default;

    /// <summary>Plane, fall, parachute, ring and the end of it.</summary>
    void Play(in In i, ref Out o)
    {
        var m = match!; var news = m.Go(i.Dt);
        if (air == Air.Plane && (m.MustJump || i.Jump != 0 && m.DoorsOpen)) { air = Air.Fall; o.Respawn = 1; var p = m.Plane; (o.SpawnX, o.SpawnY, o.SpawnZ) = (p.X, p.Y - 5, p.Z); }
        else if (air == Air.Fall && (i.Jump != 0 || i.Below < Match.OpenAt)) air = Air.Chute;
        else if (air is Air.Fall or Air.Chute && i.Grounded != 0) air = Air.Ground;
        if (stage != Stage.Playing) { ending += i.Dt; return; }
        lived += i.Dt; passed = m.Step;
        if (news) Say(m.Closing ? "¡La zona se está cerrando!" : m.Closed ? "La zona se cerró del todo" : $"Zona {m.Step + 1}: se cierra en {Match.Rings[m.Step].Wait:0} s", 4);
        // the storm goes through vests; it bites once a second
        if (air != Air.Plane && m.Outside(i.X, i.Z) > 0 && m.Hurt > 0) { if ((burn += i.Dt) >= 1) { burn -= 1; me.Heard |= Heard.Hurt; body.Wound(m.Hurt); } } else burn = 0;
        if (body.Alive && Rivals == 0 && (against > 0 || m.Closed)) { stage = Stage.Won; ending = 0; passed = m.Step; }
    }

    public string Step(in In i, out Out o)
    {
        o = default; noteLeft -= i.Dt; Range.Step(i.Dt); me.Heard = stung ? Heard.Hurt : Heard.None; stung = false; hurtAge += i.Dt; for (var k = feed.Count; k-- > 0;) { feed[k] = (feed[k].Line, feed[k].Left - i.Dt); if (feed[k].Left <= 0) feed.RemoveAt(k); }
        if (i.Restart == 1 && match is null) { course.Restart(); Respawn(ref o); Say("De nuevo desde el principio"); }
        Career.Step(i.Dt); lobby = match is null && i.Restart == 2; if (lobby && i.Action is >= 20 and < 30) o.Thrown = Career.Do(i.Action, i.Arg) ? 1 : 0;
        if (i.Action == 7 && stage != Stage.Playing) Begin(ref o, i.Arg == 0 ? Bots.Most : Math.Max(0, i.Arg)); else if (i.Action == 8 && match is not null) Leave(ref o);
        if (match is not null) Play(i, ref o);
        if (body.Alive)
        {
            if (i.Landed > 0 && air == Air.Ground && body.Land(i.Landed) is > 0 and var d) Say(body.Alive ? $"Caída: -{d:0}" : "Caíste de muy alto");
            if (body.Alive && match is null && InYard(i) && course.Move(i)) Reached();
            if (body.Alive && air == Air.Ground && stage != Stage.Won) Fight(i, ref o);
        }
        else if (match is null && (deadFor += i.Dt) > 2.5f) Respawn(ref o);

        bots?.See(new(i.X, i.Y, i.Z, i.Speed, body.Alive && air != Air.Plane && stage == Stage.Playing, air), o.Rays > 0 && !me.Hand.W.Melee); (o.HurtX, o.HurtZ, o.HurtAge) = (hurtX, hurtZ, hurtAge);
        if (!body.Alive && stage == Stage.Playing) { stage = Stage.Lost; ending = 0; }
        if (!counted && match is not null && stage is (Stage.Won or Stage.Lost)) Count();
        var m = Moves.Of(i.Stance); var sprint = body.CanSprint(i.Stance);
        o.CanSprint = sprint ? 1 : 0; o.MaxSpeed = !body.Alive ? 0 : (sprint && i.WantsSprint != 0 && i.Aim == 0 && i.Fire == 0 && me.Busy != Busy.Heal ? m.Sprint : m.Run) * me.Hand.W.Pace * (me.Busy == Busy.Heal ? .35f : i.Aim != 0 ? .55f : 1) * (1 - .5f * Math.Clamp(i.Wet / .9f, 0, 1)); o.JumpSpeed = body.Alive ? m.Jump : 0;
        o.Health = body.Health; o.Stamina = 1; o.Alive = body.Alive ? 1 : 0; o.Checkpoint = course.Next;
        if (match is null && !course.Done && InYard(i)) { var k = Training.Marks[course.Next]; (o.MarkX, o.MarkY, o.MarkZ, o.HasMark) = (k.X, k.Y, k.Z, 1); }
        o.Weapon = me.Hand.W.Item; o.Mag = me.Hand.Mag; o.Reserve = me.Hand.W.Melee ? 0 : me.Count(me.Hand.W.Ammo); o.Slot = me.Slot; o.Busy = (int)me.Busy; o.BusyT = me.BusyT; o.Heard = (int)me.Heard; o.VestLevel = me.VestLevel; o.HelmetLevel = me.HelmetLevel; o.PackLevel = me.PackLevel;
        o.Grenades = me.Count(Items.Grenade); o.Heals = me.Count(Items.Bandage) + me.Count(Items.Kit); o.ThingsRevision = Range.Revision; o.Fov = me.Hand.W.Fov; o.Reach = me.Hand.W.Reach; o.Spread = me.Spread(i.Aim != 0, i.Speed, i.Grounded != 0, i.Stance) * MathF.PI / 180;
        o.Vest = me.VestLevel == 0 ? 0 : me.Vest / Items.Plate(me.VestLevel); o.Helmet = me.HelmetLevel == 0 ? 0 : me.Helmet / Items.Plate(me.HelmetLevel);
        o.Air = air; o.Stage = stage; o.Left = Rivals + (body.Alive ? 1 : 0);
        if (match is { } g)
        {
            o.RingStep = g.Step; o.Closing = g.Closing ? 1 : 0; o.RingLeft = g.Left; o.Doors = g.DoorsOpen ? 1 : 0; o.PlaneThere = g.PlaneThere ? 1 : 0; (o.PlaneX, o.PlaneY, o.PlaneZ) = g.Plane; o.PlaneYaw = g.PlaneYaw; (o.PathX0, o.PathZ0, o.PathX1, o.PathZ1) = g.Path;
            (o.ZoneX, o.ZoneZ, o.ZoneR) = g.Zone; (o.NextX, o.NextZ, o.NextR) = g.Closed ? g.Zone : g.Next; o.Outside = air == Air.Plane ? 0 : g.Outside(i.X, i.Z);
            if (air == Air.Ground && stage == Stage.Playing && (o.Outside > 0 || MathF.Sqrt((i.X - o.NextX) * (i.X - o.NextX) + (i.Z - o.NextZ) * (i.Z - o.NextZ)) > o.NextR)) (o.MarkX, o.MarkY, o.MarkZ, o.HasMark) = Edge(i, o);
        }
        return Screen(i);
    }

    /// <summary>The nearest point a few steps inside the next ring.</summary>
    static (float, float, float, int) Edge(in In i, in Out o)
    {
        var (x, z) = (i.X - o.NextX, i.Z - o.NextZ); var k = Math.Max(0, o.NextR - Math.Min(6, o.NextR * .5f)) / Math.Max(1, MathF.Sqrt(x * x + z * z)); return (o.NextX + x * k, i.Y, o.NextZ + z * k, 1);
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
        if (target >= Bots.Player && bots is not null && target - Bots.Player < bots.All.Count) return bots.Wound(bots.All[target - Bots.Player], shot.At(distance) * (head ? shot.Head : 1), head, Bots.Player, shot.Item);
        if (target < 0 || target >= Range.Targets.Length) return default; if (!landed) { landed = true; Range.Landed++; }
        return Felled(Range.Targets[target].Hit(shot.At(distance) * (head ? shot.Head : 1), head), head);
    }
    HitOut Felled((float Damage, bool Fell, bool Plate) r, bool head) { if (r.Fell) Range.Felled++; return new() { Damage = r.Damage, Head = head ? 1 : 0, Fell = r.Fell ? 1 : 0, Plate = r.Plate ? 1 : 0 }; }
    public HitOut Blast(int target, float distance)
    {
        const float full = 2.5f, end = 7.5f; var d = 120 * Math.Clamp((end - distance) / (end - full), 0, 1); if (d <= 0) return default;
        if (target >= Bots.Player && bots is not null) return target - Bots.Player < bots.All.Count ? bots.Wound(bots.All[target - Bots.Player], d, false, Bots.Player, Items.Grenade) : default;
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
        lines.Clear(); if (lobby) { Career.Write(lines); return lines.ToString(); } if (match is not null && stage != Stage.Playing) return End();
        if (match is { } m && air != Air.Ground)
        {
            foreach (var (line, _) in feed) lines.Append(line).Append('\n'); if (air == Air.Plane) lines.Append(m.DoorsOpen ? "goal|Puertas abiertas: saltá donde quieras" : m.Seconds < 10 ? "goal|Llegando a la isla" : "goal|La isla terminó");
            else lines.Append(air == Air.Fall ? "goal|Caída libre: el paracaídas se abre solo cerca del piso" : "goal|Elegí dónde bajar");
            if (noteLeft > 0) lines.Append("\nnote|").Append(note); return lines.ToString();
        }
        if (match is null && body.Alive) lines.Append("play|JUGAR\n");
        if (!body.Alive) return Goal(i) + "\nbig|Eliminada"; lines.Append(Goal(i)); if (noteLeft > 0) lines.Append("\nnote|").Append(note);
        for (var s = 0; s < Fighter.Slots; s++) if (me.Hands[s] is { } h) lines.Append("\nslot|").Append(s).Append('|').Append(Items.All[h.W.Item].Name).Append('|').Append(h.W.Melee ? "" : $"{h.Mag}/{me.Count(h.W.Ammo)}").Append('|').Append(s != me.Slot ? 0 : !h.W.Melee && h.Mag * 5 <= h.W.Mag ? 2 : 1).Append('|').Append(h.W.Item).Append('|').Append(h.W.Mag).Append('|').Append(h.W.Melee ? "" : h.W.Auto ? "AUTO" : "UNO");
        var shown = 0; foreach (var g in Range.Near(i.X, i.Y, i.Z)) { if (shown++ == 4) break; var t = Items.All[g.Item]; lines.Append("\nnear|").Append(g.Uid).Append('|').Append(t.Name).Append('|').Append(t.Kind is Kind.Weapon or Kind.Vest or Kind.Helmet or Kind.Pack ? "" : "x" + g.Count); }
        if (match is not null) lines.Append("\nkills|").Append(kills); foreach (var (line, _) in feed) lines.Append('\n').Append(line);
        lines.Append($"\nbag|{me.Load:0}/{me.Room:0}"); foreach (var (item, n) in me.Bag) lines.Append("\nrow|").Append(item).Append('|').Append(Items.All[item].Name).Append("|x").Append(n).Append('|').Append(Items.All[item].Kind == Kind.Heal ? "Usar" : "");
        return lines.ToString();
    }

    string End()
    {
        if (ending < 1.2f) return stage == Stage.Won ? "" : "big|Eliminada"; var place = stage == Stage.Won ? 1 : Rivals + 1;
        return $"end|{(stage == Stage.Won ? 1 : 0)}|{(stage == Stage.Won ? "¡VICTORIA!" : "ELIMINADA")}{(against == 0 ? "" : $"\nstat|Puesto|{place} de {against + 1}")}\nstat|Tiempo con vida|{(int)lived / 60}:{(int)lived % 60:00}\nstat|Derribos|{kills}{(killer == "" || stage == Stage.Won ? "" : $"\nstat|Te eliminó|{killer}")}\nstat|Zonas superadas|{passed} de {Match.Rings.Length}\nstat|Ganaste|{Career.Earned} fichas";
    }

    static bool InYard(in In i) => MathF.Abs(i.X) < 25 && i.Z is > -43 and < 34;

    string Goal(in In i)
    {
        if (match is not null || !InYard(i)) return "";
        if (i.X < -2.4f && i.Z > -3) return Range.Fired == 0 ? "goal|Polígono: agarrá un arma de las mesas" : $"goal|Polígono   derribados {Range.Felled}   puntería {100f * Range.Landed / Range.Fired:0} %";
        return course.Done ? "goal|Entrenamiento terminado" : $"goal|{course.Next + 1}/{Training.Marks.Length}  {Training.Marks[course.Next].Teaches}";
    }

    public void Save() { if (float.IsFinite(best)) File.WriteAllText(record, best.ToString(CultureInfo.InvariantCulture)); }
}
