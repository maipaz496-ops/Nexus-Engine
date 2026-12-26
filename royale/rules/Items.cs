// Everything that can lie on the ground or be carried. The number of an item is its place in this list and in royale/tools/arms.py.
namespace Royale;

public enum Kind { Weapon, Grenade, Ammo, Heal, Vest, Helmet, Pack }

public sealed record Item(string Id, string Name, Kind Kind, float Weight = 0, int Stack = 1, int Level = 0);

/// <summary>Angles in degrees, distances in metres, times in seconds.</summary>
public sealed record Weapon(int Item, int Ammo, float Damage, float PerMinute, bool Auto, int Mag, float Reload, float Hip, float Aimed, float Moving, float KickUp, float KickSide, float Near, float Far, float Least, float Head, float Fov, float Pace,
    int Pellets = 1, bool ByOne = false, float Reach = 400, bool Pistol = false)
{
    public float Every => 60 / PerMinute;
    public bool Melee => Ammo < 0;
    /// <summary>Full damage up to Near, falling to Least of it at Far.</summary>
    public float At(float distance) => Damage * float.Lerp(1, Least, Math.Clamp((distance - Near) / (Far - Near), 0, 1));
}

public static class Items
{
    public const int Knife = 7, Grenade = 8, Bandage = 13, Kit = 14, Vest1 = 15, Helmet1 = 18, Pack1 = 21;

    public static readonly Item[] All =
    [
        new("chispa", "Chispa", Kind.Weapon), new("avispa", "Avispa", Kind.Weapon), new("quebracho", "Quebracho", Kind.Weapon), new("tero", "Tero", Kind.Weapon),
        new("lechuza", "Lechuza", Kind.Weapon), new("tranquera", "Tranquera", Kind.Weapon), new("zonda", "Zonda", Kind.Weapon), new("manos", "Manos libres", Kind.Weapon),
        new("granizo", "Granada Granizo", Kind.Grenade, 12),
        new("ligera", "Munición ligera", Kind.Ammo, .4f, 60), new("media", "Munición media", Kind.Ammo, .5f, 60), new("pesada", "Munición pesada", Kind.Ammo, 1.5f, 10), new("cartuchos", "Cartuchos", Kind.Ammo, 1.2f, 12),
        new("venda", "Venda", Kind.Heal, 3, 3), new("botiquin", "Botiquín", Kind.Heal, 14),
        new("chaleco1", "Chaleco nivel 1", Kind.Vest, Level: 1), new("chaleco2", "Chaleco nivel 2", Kind.Vest, Level: 2), new("chaleco3", "Chaleco nivel 3", Kind.Vest, Level: 3),
        new("casco1", "Casco nivel 1", Kind.Helmet, Level: 1), new("casco2", "Casco nivel 2", Kind.Helmet, Level: 2), new("casco3", "Casco nivel 3", Kind.Helmet, Level: 3),
        new("mochila1", "Mochila nivel 1", Kind.Pack, Level: 1), new("mochila2", "Mochila nivel 2", Kind.Pack, Level: 2), new("mochila3", "Mochila nivel 3", Kind.Pack, Level: 3),
    ];

    public static readonly Weapon[] Weapons =
    [
        new(0, 9, 24, 330, false, 12, 1.5f, 2.2f, .8f, 1.2f, 1.1f, .30f, 15, 45, .55f, 1.8f, 50, 1, Pistol: true),
        new(1, 9, 17, 800, true, 30, 1.9f, 2.6f, 1f, 1f, .42f, .22f, 14, 45, .5f, 1.6f, 48, .97f),
        new(2, 10, 29, 600, true, 30, 2.3f, 2.8f, .55f, 1.6f, .72f, .30f, 35, 110, .6f, 1.8f, 42, .93f),
        new(3, 10, 36, 400, false, 20, 2.2f, 2.6f, .25f, 1.8f, .85f, .20f, 60, 180, .7f, 2f, 28, .93f),
        new(4, 11, 95, 44, false, 5, 3.2f, 4.5f, .04f, 3f, 3.2f, .40f, 200, 400, .8f, 2.4f, 14, .86f),
        new(5, 12, 13, 72, false, 6, .55f, 3.8f, 2.8f, .8f, 2.8f, .60f, 8, 28, .2f, 1.3f, 48, .92f, Pellets: 8, ByOne: true, Reach: 60),
        new(6, 10, 27, 680, true, 75, 4.6f, 3.6f, 1.1f, 2.4f, .62f, .40f, 40, 120, .6f, 1.6f, 44, .82f),
        new(7, -1, 45, 100, false, 0, 0, 0, 0, 0, 0, 0, 3, 4, 1, 1.5f, 62, 1, Reach: 2.1f),
    ];

    /// <summary>What is left of a hit after a plate, and the wear of the plate (points it can still take).</summary>
    public static float Through(float damage, int level, ref float plate)
    {
        if (level == 0 || plate <= 0) return damage;
        var stopped = Math.Min(damage * Stops[level], plate); plate -= stopped; return damage - stopped;
    }
    static readonly float[] Stops = [0, .30f, .45f, .60f];
    public static float Plate(int level) => level * 45;
}
