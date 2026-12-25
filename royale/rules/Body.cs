// What a body can do: speeds of each stance, stamina and damage from falls. Metres and seconds.
namespace Royale;

public sealed record Moves(float Run, float Sprint, float Jump)
{
    public static Moves Of(Stance s) => s switch
    {
        Stance.Crouch => new(1.9f, 1.9f, 0),
        Stance.Prone => new(.75f, .75f, 0),
        _ => new(3.6f, 5.6f, 4.6f),
    };
}

public sealed class Body
{
    const float SprintSeconds = 9, RestSeconds = 6, SafeFall = 8.5f, DeadlyFall = 17;      // 3.7 m hurts nobody, 15 m kills

    public float Health { get; private set => field = Math.Clamp(value, 0, 100); } = 100;
    public float Stamina { get; private set => field = Math.Clamp(value, 0, 1); } = 1;
    public bool Alive => Health > 0;
    bool spent;                                  // ran out of breath: no sprint until a third is back

    public bool CanSprint(Stance s) => Alive && s == Stance.Stand && !spent;

    public void Move(in In i)
    {
        var sprinting = i.WantsSprint != 0 && CanSprint(i.Stance) && i.Speed > 4;
        Stamina += sprinting ? -i.Dt / SprintSeconds : i.Dt / RestSeconds;
        if (Stamina <= 0) spent = true; else if (Stamina > .33f) spent = false;
    }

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
    public void Heal() { Health = 100; Stamina = 1; spent = false; }
}
