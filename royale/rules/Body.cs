// What a body can do: speeds of each stance and damage from falls. Metres and seconds.
namespace Royale;

public sealed record Moves(float Run, float Sprint, float Jump)
{
    public static Moves Of(Stance s) => s switch
    {
        Stance.Crouch => new(1.9f, 1.9f, 0),
        Stance.Prone => new(.75f, .75f, 0),
        _ => new(4.5f, 6.4f, 4.6f),
    };
}

public sealed class Body
{
    const float SafeFall = 8.5f, DeadlyFall = 17;      // 3.7 m hurts nobody, 15 m kills

    public float Health { get; private set => field = Math.Clamp(value, 0, 100); } = 100;
    public bool Alive => Health > 0;

    public bool CanSprint(Stance s) => Alive && s == Stance.Stand;      // she never tires

    /// <summary>Damage of a landing at this speed; 0 when it was soft.</summary>
    public float Land(float speed)
    {
        if (speed <= SafeFall) return 0;
        var damage = 100 * MathF.Pow((speed - SafeFall) / (DeadlyFall - SafeFall), 1.35f);
        Health -= damage; return damage;
    }

    /// <summary>True when it killed.</summary>
    public bool Wound(float damage) { var was = Alive; Health -= damage; return was && !Alive; }
    public void Mend(float points, float top) { if (Health < top) Health = Math.Min(top, Health + points); }
    public void Heal() { Health = 100; }
}
