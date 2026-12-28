using System.Text.Json;
using System.Text.Json.Serialization;
namespace Ixa;
// Everything that is remembered, in one small file on the phone. Nothing leaves it.
sealed class Episode { public string Uri { get; set; } = ""; public string File { get; set; } = ""; public string Title { get; set; } = ""; public float Number { get; set; } = -1; public double At { get; set; } public double Length { get; set; } public bool Seen { get; set; } public long Last { get; set; }
    [JsonIgnore] public float Part => Seen ? 1 : Length > 0 ? (float)Math.Clamp(At / Length, 0, 1) : 0;
    [JsonIgnore] public string Label => Number < 0 ? "Película" : Number == MathF.Floor(Number) ? $"Capítulo {(int)Number}" : FormattableString.Invariant($"Capítulo {Number:0.#}"); }
sealed class Show { public string Key { get; set; } = ""; public string Name { get; set; } = ""; public int Season { get; set; } = 1; public string? Title { get; set; } public int AniId { get; set; } public string? Cover { get; set; } public string? Banner { get; set; } public uint Tint { get; set; } public int Score { get; set; } public int Year { get; set; } public int Total { get; set; } public string Genres { get; set; } = ""; public string Studio { get; set; } = ""; public string? About { get; set; } public string Source { get; set; } = ""; public List<string> Also { get; set; } = []; public bool Asked { get; set; } public bool Loved { get; set; } public long Added { get; set; } public List<Episode> Episodes { get; set; } = [];
    [JsonIgnore] public string Shown => Title ?? Name; [JsonIgnore] public long Last => Episodes.Count == 0 ? 0 : Episodes.Max(e => e.Last); [JsonIgnore] public int SeenCount => Episodes.Count(e => e.Seen);
    public Episode? Next() { if (Episodes.Count == 0) return null; var l = Episodes.MaxBy(e => e.Last)!; if (l.Last == 0) return Episodes[0]; if (!l.Seen) return l; var i = Episodes.IndexOf(l); return i + 1 < Episodes.Count ? Episodes[i + 1] : Episodes.FirstOrDefault(e => !e.Seen); } }
sealed class Song { public string Uri { get; set; } = ""; public string File { get; set; } = ""; public string Title { get; set; } = ""; public string Artist { get; set; } = ""; public string Anime { get; set; } = ""; public double Length { get; set; } public bool Loved { get; set; } public bool Read { get; set; } }
sealed class Root { public string Uri { get; set; } = ""; public string Name { get; set; } = ""; public int Kind { get; set; } }
sealed class State {
    public string Name { get; set; } = "Mi perfil"; public string Phrase { get; set; } = "Un capítulo más y me duermo"; public string? Avatar { get; set; } public string? Cover { get; set; } public int Frame { get; set; } public long Since { get; set; } public double Watched { get; set; }
    public int Back { get; set; } public int Ink { get; set; } public int Accent { get; set; } public bool UsePhoto { get; set; } public string? Photo { get; set; } public float Fog { get; set; } = .25f; public float Dim { get; set; } = .55f; public uint[]? FromPhoto { get; set; }
    public List<Show> Shows { get; set; } = []; public List<Song> Songs { get; set; } = []; public List<Root> Roots { get; set; } = []; public bool Shuffle { get; set; } public int Repeat { get; set; }
}
[JsonSourceGenerationOptions(DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull)] [JsonSerializable(typeof(State))] partial class StateJson : JsonSerializerContext;
static class Store {
    public static State S = new(); public static string Dir = ""; static bool _dirty; static float _wait;
    static string Path => System.IO.Path.Combine(Dir, "ixa.json");
    public static int Loaded; public static void Load() { foreach (var p in (string[])[Path, Path + ".bak"]) try { if (File.Exists(p) && JsonSerializer.Deserialize(File.ReadAllText(p), StateJson.Default.State) is { } s) { S = s; break; } } catch (JsonException) { } if (S.Since == 0) S.Since = DateTime.UtcNow.Ticks; Loaded = S.Shows.Sum(x => x.Episodes.Count) + S.Songs.Count; }
    public static void Dirty() => _dirty = true;
    public static void Save(bool now, float dt = 0) { _wait += dt; if (!_dirty || !now && _wait < 3) return; _wait = 0; _dirty = false; var t = Path + ".new"; File.WriteAllText(t, JsonSerializer.Serialize(S, StateJson.Default.State)); if (File.Exists(Path)) File.Move(Path, Path + ".bak", true); File.Move(t, Path, true); }
}
