// The bridge to the engine (C++20). Nothing else in this folder touches pointers.
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace Bloodline;

[StructLayout(LayoutKind.Sequential)]
public struct Entrada { public float Dt, X, Y, Z, Giro, Hora; public int Usar; }      // must match src/juego.h

[StructLayout(LayoutKind.Sequential)]
unsafe struct Funciones
{
    public int Version, Tamano;
    public delegate* unmanaged[Cdecl]<byte*, void> Log;
    public delegate* unmanaged[Cdecl]<float, void> Hora;
    public delegate* unmanaged[Cdecl]<float, void> Lluvia;
}

/// <summary>What the rules of the game may ask of the engine.</summary>
public static unsafe class Motor
{
    const int Version = 1;
    static Funciones f;
    static Juego? juego;

    public static void Log(string texto) { if (f.Log == null) return; fixed (byte* p = Encoding.UTF8.GetBytes(texto + '\0')) f.Log(p); }
    public static float Hora { get; set { field = value; if (f.Hora != null) f.Hora(value); } }
    public static float Lluvia { get; set { field = value; if (f.Lluvia != null) f.Lluvia(value); } }

    [UnmanagedCallersOnly(EntryPoint = "juego_iniciar", CallConvs = [typeof(CallConvCdecl)])]
    static int Iniciar(Funciones* funciones, byte* carpeta)
    {
        try
        {
            if (funciones->Version != Version || funciones->Tamano != sizeof(Funciones)) return -1;
            f = *funciones;
            juego = new Juego(Marshal.PtrToStringUTF8((nint)carpeta) ?? ".");
            Log($"reglas del juego: C# 14 con .NET {Environment.Version}, código nativo");
            return Version;
        }
        catch (Exception e) { Log("ERROR en las reglas: " + e); return -2; }
    }

    // An error in the rules is written down and the game goes on: it must never close the engine.
    [UnmanagedCallersOnly(EntryPoint = "juego_paso", CallConvs = [typeof(CallConvCdecl)])]
    static int Paso(Entrada* entrada, byte* salida, int lugar)
    {
        try
        {
            if (juego?.Paso(*entrada) is not { Length: > 0 } texto) return 0;
            Encoding.UTF8.GetEncoder().Convert(texto, new Span<byte>(salida, lugar), true, out _, out var usados, out _);
            return usados;
        }
        catch (Exception e) { if (errores++ < 5) Log("ERROR en las reglas: " + e); return 0; }
    }
    static int errores;

    [UnmanagedCallersOnly(EntryPoint = "juego_cerrar", CallConvs = [typeof(CallConvCdecl)])]
    static void Cerrar() { try { juego?.Guardar(); } catch (Exception e) { Log("ERROR al guardar: " + e.Message); } juego = null; }
}
