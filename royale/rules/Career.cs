// What stays from one match to the next: her name, level, coins, missions and the paints of her weapons. Coins are only won by playing; nothing here costs money.
namespace Royale;

public sealed record Paint(string Name, int Price);
public sealed record Mission(string One, string Says, int[] Goals, int[] Rewards);

public sealed class Career
{
    public static readonly Paint[] Paints = [new("Fábrica", 0), new("Carmesí", 300), new("Hielo", 300), new("Jade", 500), new("Violeta", 700), new("Oro", 1500)];
    public static readonly Mission[] Missions =
    [
        new("Jugá una partida", "Jugá {0} partidas", [1, 5, 15, 40, 100], [100, 150, 300, 600, 1200]), new("Derribá a un rival", "Derribá a {0} rivales", [3, 15, 50, 150, 500], [100, 200, 400, 800, 2000]), new("Superá una zona", "Superá {0} zonas", [3, 20, 60, 150, 400], [80, 160, 320, 640, 1500]),
        new("Quedá entre los 10 primeros", "Quedá {0} veces entre los 10 primeros", [1, 5, 15, 40, 100], [150, 250, 450, 900, 1800]), new("Ganá una partida", "Ganá {0} partidas", [1, 3, 10, 25, 60], [300, 500, 1000, 2000, 5000]),
    ];
    readonly string file; readonly Dictionary<string, int> v = []; public string Name { get; private set; } = "Jugadora"; public string Said { get; private set; } = ""; float saidLeft;
    int this[string k] { get => v.GetValueOrDefault(k); set => v[k] = value; }
    public int Coins => this["fichas"]; public int Earned { get; private set; } public int Xp => this["xp"];

    public Career(string folder)
    {
        file = Path.Combine(folder, "perfil.txt"); if (!File.Exists(file)) return;
        foreach (var l in File.ReadAllLines(file)) { var k = l.IndexOf('='); if (k <= 0) continue; if (l[..k] == "nombre") Name = Clean(l[(k + 1)..]); else if (int.TryParse(l[(k + 1)..], out var n) && n >= 0) v[l[..k]] = n; }
    }
    void Save() { try { File.WriteAllLines(file + ".new", v.Select(p => $"{p.Key}={p.Value}").Prepend("nombre=" + Name)); File.Move(file + ".new", file, true); } catch (IOException e) { Bridge.Log("rules: " + e.Message); } }
    static string Clean(string s) { var q = new string(s.Where(c => char.IsAsciiLetterOrDigit(c) || "áéíóúüñÁÉÍÓÚÑ _-.".Contains(c)).Take(14).ToArray()).Trim(); return q.Length == 0 ? "Jugadora" : q; }
    public void Rename(string s) { Name = Clean(s); Save(); }

    /// <summary>Level, points in it and points it asks for.</summary>
    public (int Level, int In, int Of) Level { get { int l = 1, x = Xp, need = 200; while (x >= need && l < 99) { x -= need; l++; need = 200 + (l - 1) * 60; } return (l, x, need); } }

    /// <summary>A match is over. `among`: how many played.</summary>
    public void Played(int place, int among, int kills, int zones, bool won)
    {
        this["partidas"]++; this["derribos"] += kills; this["zonas"] += zones; if (won) this["victorias"]++; if (among >= 20 && place <= 10) this["diez"]++; if (among > 1 && (this["puesto"] == 0 || place < this["puesto"])) this["puesto"] = place;
        var worth = Math.Clamp(among / 50f, .1f, 1); Earned = (int)((20 + Math.Max(0, among - place) * 2 + (won ? 200 : 0)) * worth) + kills * 15; this["fichas"] += Earned; this["xp"] += (int)((40 + Math.Max(0, among - place) * 3 + (won ? 250 : 0)) * worth) + kills * 25; Save();
    }

    int Done(int m) => this[m switch { 0 => "partidas", 1 => "derribos", 2 => "zonas", 3 => "diez", _ => "victorias" }];
    bool Has(int paint) => paint == 0 || (this["pinturas"] >> paint & 1) != 0;
    public void Tell(string s) { Said = s; saidLeft = 2.6f; }
    public void Step(float dt) { if (saidLeft > 0 && (saidLeft -= dt) <= 0) Said = ""; }

    /// <summary>20 buy a paint, 21 put one on (weapon * 10 + paint), 22 collect a mission.</summary>
    public bool Do(int action, int arg)
    {
        if (action == 20) { if (arg <= 0 || arg >= Paints.Length || Has(arg)) return false; if (Coins < Paints[arg].Price) { Tell($"Te faltan {Paints[arg].Price - Coins} fichas"); return false; } this["fichas"] -= Paints[arg].Price; this["pinturas"] |= 1 << arg; Tell($"¡{Paints[arg].Name} es tuya! Ponela en el almacén"); Save(); return true; }
        if (action == 21) { int w = arg / 10, p = arg % 10; if (w < 0 || w >= Items.Knife || p >= Paints.Length || !Has(p)) return false; this["arma" + w] = p; Save(); return true; }
        if (action == 22) { if (arg < 0 || arg >= Missions.Length) return false; var m = Missions[arg]; var t = this["mision" + arg]; if (t >= m.Goals.Length || Done(arg) < m.Goals[t]) return false; this["fichas"] += m.Rewards[t]; this["mision" + arg] = t + 1; Tell($"+{m.Rewards[t]} fichas"); Save(); return true; }
        return false;
    }
    /// <summary>career|name|level|in|of|coins|played|won|felled|best|zones   mission|n|text|now|goal|reward|1 to collect, 2 all done   paint|n|name|price|1 hers   worn|paint of each weapon   said|text</summary>
    public void Write(System.Text.StringBuilder o)
    {
        var (l, a, b) = Level; o.Append($"career|{Name}|{l}|{a}|{b}|{Coins}|{this["partidas"]}|{this["victorias"]}|{this["derribos"]}|{this["puesto"]}|{this["zonas"]}\n");
        for (var i = 0; i < Missions.Length; i++) { var m = Missions[i]; var t = this["mision" + i]; var all = t >= m.Goals.Length; var g = m.Goals[Math.Min(t, m.Goals.Length - 1)]; o.Append($"mission|{i}|{(g == 1 ? m.One : string.Format(m.Says, g))}|{Math.Min(Done(i), g)}|{g}|{m.Rewards[Math.Min(t, m.Goals.Length - 1)]}|{(all ? 2 : Done(i) >= g ? 1 : 0)}\n"); }
        for (var i = 0; i < Paints.Length; i++) o.Append($"paint|{i}|{Paints[i].Name}|{Paints[i].Price}|{(Has(i) ? 1 : 0)}\n"); o.Append("worn"); for (var i = 0; i < Items.Knife; i++) o.Append('|').Append(this["arma" + i]); o.Append('\n'); if (Said != "") o.Append("said|").Append(Said).Append('\n');
    }
}
