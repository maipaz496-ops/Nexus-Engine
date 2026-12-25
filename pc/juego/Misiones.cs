// Missions are lists of steps: each one says what to do and which event completes it.
namespace Bloodline;

public abstract record Suceso
{
    public sealed record Compro(string Producto) : Suceso;
    public sealed record Llego(string Lugar) : Suceso;
}

public sealed record Paso(string Texto, Func<Suceso, bool> Cumple);

public sealed record Mision(string Id, string Nombre, long Premio, params Paso[] Pasos)
{
    public const int Cumplida = -1;

    public static readonly Mision[] Todas =
    [
        new("primera_noche", "Primera noche", 300,
            new("Comé algo en la barra de ramen", s => s is Suceso.Compro { Producto: "ramen" }),
            new("Comprá un café en Órbita Market", s => s is Suceso.Compro { Producto: "cafe" }),
            new("Encontrá el auto violeta", s => s is Suceso.Llego { Lugar: "auto" })),
    ];
}
