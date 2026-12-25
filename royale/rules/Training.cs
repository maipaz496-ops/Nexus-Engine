// The course of the training ground (phase 1): marks to reach in order, each with what it teaches. Places as in src/level.cpp.
namespace Royale;

public sealed record Mark(float X, float Y, float Z, string Teaches);

public sealed class Training
{
    public static readonly Mark Start = new(0, .05f, 26, "");
    public static readonly Mark[] Marks =
    [
        new(0, 0, 14, "Mové el joystick hasta la marca"),
        new(0, 0, -4, "Empujá el joystick a fondo para correr"),
        new(-14, 1.2f, -10, "Subí la rampa"),
        new(-14, 0, -24, "Saltá los cajones"),
        new(0, 0, -30, "Agachate y pasá por el túnel"),
        new(14, 0, -30, "Cuerpo a tierra, por debajo de la viga"),
        new(17, 3.3f, -9, "Entrá a la casa y subí al techo"),
    ];
    const float Reach = 1.5f;

    public int Next { get; private set; }
    public float Seconds { get; private set; }
    public bool Done => Next >= Marks.Length;

    /// <summary>True when this step reached a mark.</summary>
    public bool Move(in In i)
    {
        if (Done) return false;
        if (Next > 0) Seconds += i.Dt;
        var m = Marks[Next]; float dx = i.X - m.X, dz = i.Z - m.Z;
        if (dx * dx + dz * dz > Reach * Reach || MathF.Abs(i.Y - m.Y) > 1.2f) return false;
        Next++; return true;
    }
    public void Restart() { Next = 0; Seconds = 0; }
}
