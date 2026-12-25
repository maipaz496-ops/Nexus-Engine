// One call per picture: what the body did goes in, what it may do and the lines for the screen come out.
// Lines: "kind|text". Kinds: goal, note, big.
using System.Globalization;

namespace Royale;

public sealed class Game
{
    readonly Body body = new();
    readonly Training course = new();
    readonly string record;
    float best = float.PositiveInfinity, noteLeft, deadFor;
    string note = "";

    public Game(string saveDir)
    {
        record = Path.Combine(saveDir, "training.txt");
        if (File.Exists(record) && float.TryParse(File.ReadAllText(record), CultureInfo.InvariantCulture, out var t) && t > 0) best = t;
    }

    public string Step(in In i, out Out o)
    {
        o = default; noteLeft -= i.Dt;
        if (i.Restart != 0) { course.Restart(); Respawn(ref o); Say("De nuevo desde el principio"); }
        if (body.Alive)
        {
            body.Move(i);
            if (i.Landed > 0 && body.Land(i.Landed) is > 0 and var d) Say(body.Alive ? $"Caída: -{d:0}" : "Caíste de muy alto");
            if (body.Alive && course.Move(i)) Reached();
        }
        else if ((deadFor += i.Dt) > 2.5f) Respawn(ref o);

        var m = Moves.Of(i.Stance); var sprint = body.CanSprint(i.Stance);
        o.CanSprint = sprint ? 1 : 0; o.MaxSpeed = !body.Alive ? 0 : sprint && i.WantsSprint != 0 ? m.Sprint : m.Run; o.JumpSpeed = body.Alive ? m.Jump : 0;
        o.Health = body.Health; o.Stamina = body.Stamina; o.Alive = body.Alive ? 1 : 0; o.Checkpoint = course.Next;
        if (!course.Done) { var k = Training.Marks[course.Next]; (o.MarkX, o.MarkY, o.MarkZ, o.HasMark) = (k.X, k.Y, k.Z, 1); }
        return Screen();
    }

    void Reached()
    {
        if (!course.Done) { Say("Bien"); return; }
        var t = course.Seconds;
        if (t >= best) { Say($"Recorrido completo: {t:0.0} s. Récord: {best:0.0} s", 8); return; }
        best = t; Say($"Recorrido completo: {t:0.0} s. ¡Nuevo récord!", 8); Save();
    }

    void Respawn(ref Out o)
    {
        body.Heal(); deadFor = 0; o.Respawn = 1;
        var at = course.Next == 0 ? Training.Start : Training.Marks[course.Next - 1];
        (o.SpawnX, o.SpawnY, o.SpawnZ) = (at.X, at.Y + .05f, at.Z);
    }

    void Say(string s, float seconds = 3) { note = s; noteLeft = seconds; }

    string Screen()
    {
        var goal = course.Done ? "goal|Entrenamiento terminado" : $"goal|{course.Next + 1}/{Training.Marks.Length}  {Training.Marks[course.Next].Teaches}";
        if (!body.Alive) return goal + "\nbig|Eliminada";
        return noteLeft > 0 ? goal + "\nnote|" + note : goal;
    }

    public void Save() { if (float.IsFinite(best)) File.WriteAllText(record, best.ToString(CultureInfo.InvariantCulture)); }
}
