// What is saved: money, things and how far the missions went. One file, partida.json, next to the game.
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Bloodline;

public sealed class Partida
{
    public long Cyberbits { get; set => field = Math.Max(0, value); } = 500;
    public Dictionary<string, int> Mochila { get; set; } = [];
    public Dictionary<string, int> Misiones { get; set; } = [];      // mission -> step; Mision.Cumplida when it is done
    public double Segundos { get; set; }

    public bool Pagar(long precio) { if (precio < 0 || Cyberbits < precio) return false; Cyberbits -= precio; return true; }

    static string Ruta(string carpeta) => Path.Combine(carpeta, "partida.json");

    public static Partida Abrir(string carpeta)
    {
        var ruta = Ruta(carpeta);
        if (!File.Exists(ruta)) return new();
        try { return JsonSerializer.Deserialize(File.ReadAllText(ruta), Json.Default.Partida) ?? new(); }
        catch (Exception e) when (e is JsonException or IOException or UnauthorizedAccessException)
        {
            Motor.Log("la partida estaba dañada, queda como partida_rota.json: " + e.Message);
            try { File.Copy(ruta, Path.Combine(carpeta, "partida_rota.json"), true); } catch (IOException) { }
            return new();
        }
    }

    // First to another file and then changed over: if the light goes out in the middle, the old one is still there.
    public void Guardar(string carpeta)
    {
        var nueva = Ruta(carpeta) + ".nueva";
        File.WriteAllText(nueva, JsonSerializer.Serialize(this, Json.Default.Partida));
        File.Move(nueva, Ruta(carpeta), true);
    }
}

[JsonSourceGenerationOptions(WriteIndented = true)]
[JsonSerializable(typeof(Partida))]
partial class Json : JsonSerializerContext;

public static class Dinero
{
    extension(long cantidad)
    {
        /// <summary>1250 -> "Ƀ 1.250"</summary>
        public string EnBits => "Ƀ " + cantidad.ToString("#,0", Formato);
    }
    static readonly System.Globalization.NumberFormatInfo Formato = new() { NumberGroupSeparator = "." };
}
