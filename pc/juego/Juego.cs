// The rules of the game: every picture the engine says where the player is and this answers with the text to show.
using System.Text;

namespace Bloodline;

public sealed class Juego(string carpeta)
{
    readonly Partida partida = Partida.Abrir(carpeta);
    readonly StringBuilder texto = new();
    Lugar? cerca;
    int elegido;
    string aviso = "";
    float quedaAviso, sinGuardar;

    public string Paso(in Entrada e)
    {
        partida.Segundos += e.Dt; quedaAviso -= e.Dt; sinGuardar += e.Dt;
        if (sinGuardar > 60) Guardar();

        var antes = cerca;
        cerca = null; var menor = float.MaxValue;
        foreach (var l in Calle.Lugares) if (l.Distancia(e) is var d && d < l.Radio && d < menor) { cerca = l; menor = d; }
        if (cerca != antes) { elegido = 0; if (cerca is not null) { quedaAviso = 0; Avisar(new Suceso.Llego(cerca.Id)); } }

        if (cerca is { Vende.Length: > 0 })
        {
            if (e.Usar == 2) elegido = (elegido + 1) % cerca.Vende.Length;
            else if (e.Usar == 1) Comprar(cerca.Vende[elegido]);
        }
        return Pantalla();
    }

    void Comprar(Producto p)
    {
        if (!partida.Pagar(p.Precio)) { Decir($"No te alcanza: cuesta {p.Precio.EnBits}"); return; }
        partida.Mochila[p.Id] = partida.Mochila.GetValueOrDefault(p.Id) + 1;
        Decir(p.Dicho); Motor.Log($"compra: {p.Nombre}, quedan {partida.Cyberbits.EnBits}");
        Avisar(new Suceso.Compro(p.Id)); Guardar();
    }

    void Avisar(Suceso s)
    {
        foreach (var m in Mision.Todas)
        {
            var paso = partida.Misiones.GetValueOrDefault(m.Id);
            if (paso == Mision.Cumplida || paso >= m.Pasos.Length || !m.Pasos[paso].Cumple(s)) continue;
            if (++paso < m.Pasos.Length) partida.Misiones[m.Id] = paso;
            else { partida.Misiones[m.Id] = Mision.Cumplida; partida.Cyberbits += m.Premio; Decir($"Misión cumplida: {m.Nombre}  +{m.Premio.EnBits}", 7); }
            Motor.Log($"misión {m.Id}: {partida.Misiones[m.Id]}"); Guardar();
        }
    }

    void Decir(string s, float segundos = 3.5f) { aviso = s; quedaAviso = segundos; }

    string Pantalla()
    {
        texto.Clear().Append('*').Append(partida.Cyberbits.EnBits);
        if (Array.Find(Mision.Todas, m => partida.Misiones.GetValueOrDefault(m.Id) != Mision.Cumplida) is { } m)
            texto.Append('\n').Append(m.Pasos[Math.Min(partida.Misiones.GetValueOrDefault(m.Id), m.Pasos.Length - 1)].Texto);
        texto.Append('\f');
        if (quedaAviso > 0) texto.Append('+').Append(aviso).Append('\n');
        if (cerca is null) return texto.ToString();
        texto.Append('*').Append(cerca.Nombre).Append('\n').Append(cerca.Saludo);
        if (cerca.Vende is [_, ..] vende)
        {
            var p = vende[elegido]; texto.Append("\n[E] Comprar ").Append(p.Nombre).Append("  ").Append(p.Precio.EnBits);
            if (partida.Mochila.GetValueOrDefault(p.Id) is > 0 and var n) texto.Append("  · tenés ").Append(n);
            if (vende.Length > 1) texto.Append("\n[Q] Ver otro producto");
        }
        return texto.ToString();
    }

    public void Guardar() { sinGuardar = 0; partida.Guardar(carpeta); }
}
