// Where things are in the first street and what each place offers. Metres, as in tools/calle.py.
namespace Bloodline;

public sealed record Producto(string Id, string Nombre, long Precio, string Dicho);

public sealed record Lugar(string Id, string Nombre, float X, float Z, float Radio, string Saludo, params Producto[] Vende)
{
    public float Distancia(in Entrada e) => MathF.Sqrt((e.X - X) * (e.X - X) + (e.Z - Z) * (e.Z - Z));
}

public static class Calle
{
    public static readonly Lugar[] Lugares =
    [
        new("ramen", "Barra de ramen", -4.2f, -2.6f, 2.4f, "Pasá, que está recién hecho.",
            new Producto("ramen", "Ramen picante", 45, "Cuidado que quema.")),
        new("market", "Órbita Market", 7.2f, -3.4f, 3.4f, "Abierto las 24 horas.",
            new Producto("cafe", "Café en lata", 12, "Gracias por su compra."), new Producto("pila", "Pila de mano", 60, "Dura un mes entero.")),
        new("maquina", "Máquina de bebidas", -4.0f, 2.7f, 1.6f, "Elegí y retirá abajo.",
            new Producto("gaseosa", "Gaseosa de lima", 8, "Clonc.")),
        new("auto", "Flecha, único en la ciudad", -1.35f, -28.5f, 3.6f, "Vale 25 millones. Por ahora, solo mirar."),
    ];
}
