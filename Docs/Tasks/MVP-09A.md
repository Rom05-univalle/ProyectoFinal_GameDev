# MVP-09A - Reglas puras de dos espacios de equipo

Responsable: OpenCode, DeepSeek **High**. Motivo: módulo real de lógica y pruebas, acotado y sin MCP. Dependencias: decisiones de equipo y contrato de esta ficha, anteriores a implementación. No depende del controlador ni del arma visual. No cambies de modelo automáticamente.

Lee AGENTS, Caveman, Docs/STATE.md, Docs/Contracts/MVP.md y esta ficha. Usa unity-developer, clean-code y test-driven-development pertinentes. Trabaja solo en checkout independiente indicado por Codex: no abras Unity ni Blender. No edites la raíz de trabajo de Codex. No instales SDK/paquetes; el SDK .NET de Unity ya existe. Encuéntralo desde la instalación de Unity 6000.5.6f1 de este equipo, sin versionar rutas personales.

## Rutas permitidas

- Game/Assets/_Project/Equipment/Scripts/LoadoutRules.cs
- Tools/Tests/Equipment/Equipment.Tests.csproj
- Tools/Tests/Equipment/Program.cs
- Docs/Tests/MVP-09A.md

No crear ni editar .meta sin Unity: Codex importará y generará metadatos al integrar. No modificar otros scripts, escenas, ajustes, GDD/STATE ni contratos. No introducir ensamblados Unity, Fusion, NuGet o frameworks.

## API exacta

Todo bajo namespace `LineaDeRuptura.Equipment`, C# 9 compatible y sin UnityEngine. Tipos públicos en el archivo permitido:

```csharp
public enum WeaponId { Empty = 0, Pistol = 1, Rifle = 2, Machete = 3 }
public struct WeaponState {
    public WeaponId Id;
    public int Magazine;
    public int Reserve;
    public WeaponState(WeaponId id, int magazine, int reserve);
}
public struct LoadoutState {
    public WeaponState Slot0;
    public WeaponState Slot1;
    public int EquippedSlot;
    public WeaponState Equipped { get; }
}
public static class LoadoutRules {
    public static LoadoutState CreateInitial();
    public static bool TryEquip(ref LoadoutState state, int slot);
    public static bool TryReplaceEquipped(ref LoadoutState state,
        WeaponState pickup, out WeaponState dropped);
    public static bool TryConsumeRound(ref LoadoutState state);
    public static int Reload(ref LoadoutState state, int capacity);
}
```

CreateInitial: Slot0 pistola (12 cargador/48 reserva), Slot1 machete (0/0), EquippedSlot=0. Son valores provisionales de prueba, no balance aprobado. No añadir catálogo, eventos, IDs de pickup, economía, guardado, UI ni red. Codex valida unicidad del pickup en autoridad y crea el objeto caído fuera de este módulo.

TryEquip acepta únicamente 0/1 con arma no vacía y retorna false sin mutar para demás entradas/estado inválido. TryReplaceEquipped valida índice, pickup con enum conocido/no Empty, munición no negativa y machete sin munición; entrega arma anterior con sus balas exactas y la sustituye sin tocar otro espacio. Fallo deja estado intacto y dropped=default. Si estado equipado está vacío pero índice válido puede recoger; no puede equipar un Empty mediante TryEquip. No aceptar estado fuente con munición negativa. TryConsumeRound solo dispara pistola/fusil con cargador >0; decrementa una bala, no toca reserva/otra ranura. Reload retorna balas transferidas, solo arma de fuego/capacity positivo; respeta cargador lleno, sin reserva y sin pérdidas. Estado/entradas inválidas no mutan ni arrojan por flujo normal. Constructor WeaponState conserva datos recibidos; validación en operaciones. No sanitizar estado silenciosamente ni bloquear recoger un arma del mismo tipo.

## Pruebas y entrega

Proyecto consola sin dependencias externas que compila enlazando LoadoutRules.cs, sin copiarlo; usar target compatible con SDK de Unity y LangVersion 9, sin SDK propio/nuevo. Tests de comportamiento mediante aserciones que fallan con código de salida distinto de cero: inicial, ambos cambios válidos, índice inválido, sustituir conservando munición y otra ranura, pickup Empty/desconocido/negativo, machete inválido, disparo agotado y disparo único, machete sin disparo/recarga, recarga parcial/completa/sin reserva/capacity inválido, estado inválido sin mutación. No imprimir éxito por caso; solo resumen de suite o fallo accionable.

Ejecuta RED/GREEN si el harness permite; registra qué se ejecutó realmente, comando portable y limitaciones. No afirmar compilación Unity o prueba de red. Si SDK falla, informa causa exacta y devuelve avances sin inventar ejecución. Evita prolongar investigación más allá de AGENTS 16. Revisa diff, commit solo de tus rutas; devuelve hash/resumen/pruebas. Codex revisa e integra, no hagas merge hacia main.
