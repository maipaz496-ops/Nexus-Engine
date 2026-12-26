// What a combatant carries and does with it: hands, bag, plates, reloading, healing. Knows nothing about screens; the player and, later, the bots use the same one.
namespace Royale;

[Flags]
public enum Heard { None = 0, Empty = 1, MagOut = 2, MagIn = 4, Rack = 8, Pick = 16, Healed = 32, Switch = 64, Shell = 128, Plate = 256, Hurt = 512, Swing = 1024, Bandage = 2048, Shot = 4096 }
public enum Busy { None, Reload, Heal, Draw }

public sealed class Held(Weapon w, int mag) { public Weapon W { get; } = w; public int Mag { get; set => field = Math.Clamp(value, 0, W.Mag); } = mag; }

public sealed class Fighter(Body body)
{
    public const int Slots = 4, KnifeSlot = 3;
    const float LongDraw = .78f, ShortDraw = .56f;      // a long gun over the shoulder; pistol and bare hands
    readonly Held?[] hands = [null, null, null, new(Items.Weapons[Items.Knife], 0)];
    readonly SortedDictionary<int, int> bag = [];
    float cool, heat, busyLeft, busyFull; bool triggerWas; int healing;

    public int Slot { get; private set; } = KnifeSlot;
    public Held Hand => hands[Slot]!;
    public IReadOnlyList<Held?> Hands => hands;
    public IReadOnlyDictionary<int, int> Bag => bag;
    public int VestLevel { get; private set; }
    public int HelmetLevel { get; private set; }
    public int PackLevel { get; private set; }
    public float Vest, Helmet;
    public Busy Busy { get; private set; }
    public float BusyT => Busy == Busy.None ? 0 : 1 - busyLeft / busyFull;
    public Heard Heard { get; set; }
    public int Count(int item) => bag.GetValueOrDefault(item);
    public float Load => bag.Sum(p => p.Value * Items.All[p.Key].Weight);
    public float Room => 100 + (PackLevel == 0 ? 0 : 10 + 50 * PackLevel);

    // ---- bag
    /// <summary>How many of them fit; the rest stays outside.</summary>
    public int Take(int item, int n)
    {
        var w = Items.All[item].Weight; if (w > 0) n = Math.Min(n, (int)MathF.Floor((Room - Load) / w + 1e-3f)); if (n <= 0) return 0;
        bag[item] = Count(item) + n; return n;
    }
    public int Spend(int item, int n) { n = Math.Min(n, Count(item)); if (n <= 0) return 0; if (Count(item) == n) bag.Remove(item); else bag[item] -= n; return n; }

    /// <summary>Puts the thing on. What it replaces comes back as (item, count), count being rounds in the magazine or points of the plate; (-1, 0) when nothing; null when it is not wanted or does not fit.</summary>
    public (int Item, int Count)? Equip(int item, int count)
    {
        var i = Items.All[item];
        switch (i.Kind)
        {
            case Kind.Weapon:
                var w = Items.Weapons[item]; if (w.Melee) return null;
                var to = w.Pistol ? 2 : hands[0] is null ? 0 : hands[1] is null ? 1 : Slot < 2 ? Slot : 0; var old = hands[to]; hands[to] = new(w, count); if (Slot == to || Slot == KnifeSlot || !w.Pistol && old is null && Slot == 2) { Slot = to; Start(Busy.Draw, w.Pistol ? ShortDraw : LongDraw); }
                return old is null ? (-1, 0) : (old.W.Item, old.Mag);
            case Kind.Vest: return Plate(i.Level, count, VestLevel, ref Vest, Items.Vest1 - 1, l => VestLevel = l);
            case Kind.Helmet: return Plate(i.Level, count, HelmetLevel, ref Helmet, Items.Helmet1 - 1, l => HelmetLevel = l);
            case Kind.Pack: if (i.Level <= PackLevel) return null; var was = PackLevel; PackLevel = i.Level; return was == 0 ? (-1, 0) : (Items.Pack1 - 1 + was, 1);
            default: var n = Take(item, count); return n == 0 ? null : n < count ? (item, count - n) : (-1, 0);
        }
    }
    static (int, int)? Plate(int level, int points, int now, ref float plate, int first, Action<int> wear)
    {
        if (points <= plate) return null;                                    // the one she has still takes more
        var old = plate; plate = points; wear(level); return now == 0 || old < 1 ? (-1, 0) : (first + now, (int)old);
    }
    /// <summary>Empties a hand; the knife cannot be dropped.</summary>
    public (int Item, int Count)? Let(int slot) { if (slot is < 0 or >= KnifeSlot || hands[slot] is not { } h) return null; hands[slot] = null; if (Slot == slot) { Slot = Best(); Start(Busy.Draw, Slot < 2 ? LongDraw : ShortDraw); } return (h.W.Item, h.Mag); }
    int Best() => hands[0] is not null ? 0 : hands[1] is not null ? 1 : hands[2] is not null ? 2 : KnifeSlot;

    // ---- hands
    public void Select(int slot) { if (slot is < 0 or >= Slots || hands[slot] is null || slot == Slot) return; var gun = Slot < 2 || slot < 2; Slot = slot; Start(Busy.Draw, gun ? LongDraw : ShortDraw); Heard |= Heard.Switch; heat = 0; }
    void Start(Busy b, float seconds) { Busy = b; busyFull = busyLeft = Math.Max(.01f, seconds); }

    public void Reload()
    {
        var h = Hand; if (Busy is Busy.Reload or Busy.Draw || h.W.Melee || h.Mag >= h.W.Mag) return;
        if (Count(h.W.Ammo) == 0) { Heard |= Heard.Empty; return; }
        Start(Busy.Reload, h.W.Reload);
    }
    public bool Heal(int item)
    {
        if (Busy != Busy.None || !body.Alive || Count(item) == 0 || Items.All[item].Kind != Kind.Heal || body.Health >= (item == Items.Bandage ? 75 : 100)) return false;
        healing = item; Start(Busy.Heal, item == Items.Bandage ? 2.5f : 4.5f); Heard |= Heard.Bandage; return true;
    }
    /// <summary>The best thing to use now: bandages for scratches, the kit when it is serious.</summary>
    public bool Heal() => body.Health < 45 && Heal(Items.Kit) || Heal(Items.Bandage) || Heal(Items.Kit);

    /// <summary>One step of time. Returns the rays to shoot now (0: none).</summary>
    public int Step(float dt, bool trigger, bool aiming, bool still)
    {
        cool -= dt; heat = Math.Max(0, heat - dt * 5); var pressed = trigger && !triggerWas; triggerWas = trigger; var h = Hand;
        if (Busy != Busy.None)
        {
            if (Busy == Busy.Heal && (trigger || !still)) Busy = Busy.None;                                    // healing asks for calm
            else if (Busy == Busy.Reload && h.W.ByOne && pressed && h.Mag > 0) Busy = Busy.None;                // a shotgun fires what it has
            else
            {
                var t = BusyT; busyLeft -= dt; if (Busy == Busy.Reload && !h.W.ByOne) { var now = BusyT; foreach (var (at, what) in Reloading) if (t < at && now >= at) Heard |= what; }
                if (busyLeft <= 0) Finish(h);
            }
            if (Busy != Busy.None) return 0;
        }
        if (!trigger || cool > 0 || !(pressed || h.W.Auto)) return 0;
        if (h.W.Melee) { cool = h.W.Every; Heard |= Heard.Swing; return 1; }
        if (h.Mag == 0) { if (pressed) { Heard |= Heard.Empty; Reload(); } return 0; }
        h.Mag--; cool = Math.Max(cool, -dt) + h.W.Every; heat = Math.Min(8, heat + 1); Heard |= Heard.Shot; if (h.Mag == 0 && Count(h.W.Ammo) > 0) cool = Math.Max(cool, .12f); return h.W.Pellets;
    }
    static readonly (float, Heard)[] Reloading = [(.12f, Heard.MagOut), (.64f, Heard.MagIn), (.82f, Heard.Rack)];      // as the hands do it: src/arms.cpp
    void Finish(Held h)
    {
        var was = Busy; Busy = Busy.None;
        if (was == Busy.Heal) { if (Spend(healing, 1) > 0) { body.Mend(healing == Items.Bandage ? 15 : 60, healing == Items.Bandage ? 75 : 100); Heard |= Heard.Healed; } }
        else if (was == Busy.Reload)
        {
            h.Mag += Spend(h.W.Ammo, h.W.ByOne ? 1 : h.W.Mag - h.Mag); Heard |= h.W.ByOne ? Heard.Shell : Heard.None;
            if (h.W.ByOne && h.Mag < h.W.Mag && Count(h.W.Ammo) > 0) Start(Busy.Reload, h.W.Reload);
        }
    }
    /// <summary>Half angle of the cone of fire, degrees.</summary>
    public float Spread(bool aiming, float speed, bool grounded, Stance s)
    {
        var w = Hand.W; var low = s == Stance.Crouch ? .75f : s == Stance.Prone ? .55f : 1;
        return ((aiming ? w.Aimed : w.Hip) + w.Moving * Math.Min(1, speed / 4) * (aiming ? .5f : 1) + heat * (aiming ? .07f : .22f) + (grounded ? 0 : 3)) * low;
    }
    public bool Hurt(float damage, bool head) { damage = head ? Items.Through(damage, HelmetLevel, ref Helmet) : Items.Through(damage, VestLevel, ref Vest); if (HelmetLevel > 0 && Helmet <= 0) HelmetLevel = 0; if (VestLevel > 0 && Vest <= 0) VestLevel = 0; Heard |= Heard.Hurt; return body.Wound(damage); }
}
