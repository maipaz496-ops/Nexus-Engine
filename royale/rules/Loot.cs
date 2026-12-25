// What lies in each place of the map. The engine says where something can lie and how good the place is (rules_places); this decides what. All the odds are in these tables.
namespace Royale;

public enum Tier { Poor, Fair, Rich }

public readonly record struct Place(float X, float Y, float Z, Tier Tier);

public sealed class Loot(int seed)
{
    readonly Random dice = new(seed);

    static readonly float[] Filled = [.62f, .82f, 1f];                    // how often a place has something
    // weapon, ammunition, healing, vest or helmet, pack, grenades
    static readonly float[][] Kinds = [[.34f, .22f, .22f, .11f, .06f, .05f], [.36f, .18f, .18f, .15f, .06f, .07f], [.42f, .10f, .15f, .19f, .07f, .07f]];
    // Chispa, Avispa, Quebracho, Tero, Lechuza, Tranquera, Zonda
    static readonly float[][] Arms = [[.34f, .24f, .13f, .05f, .01f, .22f, .01f], [.14f, .23f, .26f, .13f, .04f, .16f, .04f], [.02f, .12f, .32f, .20f, .14f, .08f, .12f]];
    static readonly float[][] Levels = [[.80f, .19f, .01f], [.42f, .46f, .12f], [.10f, .45f, .45f]];

    public void Fill(IEnumerable<Place> places, Action<int, int, float, float, float> put)
    {
        foreach (var p in places)
        {
            if (dice.NextSingle() > Filled[(int)p.Tier]) continue;
            switch (Pick(Kinds[(int)p.Tier]))
            {
                case 0:
                    var w = Items.Weapons[Pick(Arms[(int)p.Tier])]; put(w.Item, w.Mag, p.X, p.Y, p.Z);
                    var turn = dice.NextSingle() * MathF.Tau; var box = Items.All[w.Ammo];           // a weapon never comes without something to load it
                    for (var i = 0; i < (p.Tier == Tier.Poor ? 1 : 2); i++) put(w.Ammo, box.Stack, p.X + MathF.Cos(turn + i * .9f) * .34f, p.Y, p.Z + MathF.Sin(turn + i * .9f) * .34f);
                    break;
                case 1: var ammo = 9 + Pick([.32f, .40f, .10f, .18f]); put(ammo, Items.All[ammo].Stack, p.X, p.Y, p.Z); break;
                case 2: if (dice.NextSingle() < (p.Tier == Tier.Rich ? .55f : .22f)) put(Items.Kit, 1, p.X, p.Y, p.Z); else put(Items.Bandage, 3, p.X, p.Y, p.Z); break;
                case 3: var level = Pick(Levels[(int)p.Tier]); put((dice.Next(2) == 0 ? Items.Vest1 : Items.Helmet1) + level, (int)Items.Plate(level + 1), p.X, p.Y, p.Z); break;
                case 4: put(Items.Pack1 + Pick(Levels[(int)p.Tier]), 1, p.X, p.Y, p.Z); break;
                default: put(Items.Grenade, 1 + dice.Next(2), p.X, p.Y, p.Z); break;
            }
        }
    }
    int Pick(float[] odds) { var r = dice.NextSingle() * odds.Sum(); for (var i = 0; i < odds.Length - 1; i++) if ((r -= odds[i]) < 0) return i; return odds.Length - 1; }
}
