# MVP-09A - Reglas puras de dos espacios de equipo

Fecha: 2026-11-03. Responsable: OpenCode. Rama `task/mvp-equipment`, checkout independiente `ProyectoFinal_GameDev_OpenCode`. Estado: módulo y pruebas ejecutadas fuera de Unity; integración, `.meta` y validación en editor pendientes de Codex.

Modelo efectivo: DeepSeek V4.1 Flash Free. La ficha recomendaba DeepSeek High; no se cambió de modelo por iniciativa propia y se registra la diferencia para Codex.

## Alcance entregado

- `Game/Assets/_Project/Equipment/Scripts/LoadoutRules.cs`: namespace `LineaDeRuptura.Equipment`, C# 9, sin `UnityEngine`, sin Fusion, sin paquetes ni ensamblados Unity.
- `Tools/Tests/Equipment/Equipment.Tests.csproj`: consola `net8.0`, `LangVersion 9.0`, sin dependencias externas. Enlaza el archivo de producción con `Compile Include` y `Link`; no lo copia.
- `Tools/Tests/Equipment/Program.cs`: 19 casos de comportamiento con aserciones propias; resumen de suite si todo pasa y fallo accionable con salida distinta de cero.
- `Docs/Tests/MVP-09A.md`: este registro.

No se crearon ni editaron `.meta`, escenas, prefabs, ajustes, contratos, GDD/STATE ni otros scripts. No se abrió Unity ni Blender.

## Reglas implementadas

- `CreateInitial`: espacio 0 pistola 12/48, espacio 1 machete 0/0, equipado 0. Valores provisionales de prueba.
- `TryEquip`: solo 0/1, estado completo válido y arma no vacía. Cualquier otra entrada devuelve false sin mutar.
- `TryReplaceEquipped`: exige índice equipado válido, pickup con enum conocido distinto de `Empty`, munición no negativa y machete sin munición. Sustituye solo el espacio equipado, devuelve el arma anterior con sus balas exactas y deja `dropped = default` al fallar. Permite recoger con espacio equipado vacío y recoger un arma del mismo tipo.
- `TryConsumeRound`: solo pistola o fusil, cargador mayor que cero; resta una bala sin tocar reserva ni el otro espacio.
- `Reload`: solo arma de fuego con `capacity > 0`; transfiere `min(reserva, capacidad - cargador)` sin pérdidas y respeta cargador lleno, reserva vacía y capacidad menor que el cargador. Retorna las balas transferidas.
- El constructor `WeaponState` conserva los datos recibidos; la validación ocurre en las operaciones y nunca sanea estado por su cuenta.

Decisiones dentro del contrato:

- Se valida el estado completo (ambos espacios y `EquippedSlot`) antes de cada operación. Una ranura inválida, incluida munición negativa en el otro espacio, bloquea la operación sin mutar.
- `LoadoutState.Equipped` devuelve `default` si `EquippedSlot` no es 0/1, para no lanzar desde una propiedad de solo lectura ni elegir un espacio arbitrario.
- `Empty` y `Machete` con munición distinta de cero se consideran estado inválido; el pickup solo se rechaza en esa combinación para machete, porque `Empty` ya se rechaza como pickup.

## Entorno y comandos

SDK incluido con Unity 6000.5.6f1 de este equipo, sin instalar nada:

```powershell
& "$env:ProgramFiles\Unity\Hub\Editor\6000.5.6f1\Editor\Data\DotNetSdk\dotnet.exe" --list-sdks
# 8.0.318

& "$env:ProgramFiles\Unity\Hub\Editor\6000.5.6f1\Editor\Data\DotNetSdk\dotnet.exe" run --project Tools/Tests/Equipment/Equipment.Tests.csproj
```

El comando no versiona rutas personales más allá de la instalación estándar de Unity Hub. El proyecto fija `net8.0` y `LangVersion 9.0`; no se añadió NuGet, framework de pruebas ni SDK propio.

## RED/GREEN ejecutado

1. RED: con pruebas y `.csproj` creados y el archivo de producción ausente, `dotnet run` falló con `CS2001: Source file '...LoadoutRules.cs' could not be found` y salida 1.
2. GREEN: tras implementar el módulo, `OK: 19 casos, 184 comprobaciones.` con salida 0.
3. Comprobación de sensibilidad: se mutó temporalmente `equipped.Magazine -= 1` por `-= 2`; la suite falló con `FALLOS: 1 de 19 casos` y salida 1, señalando `disparo consume una bala: pistola tras un disparo: esperado Pistol 11/48, obtenido Pistol 10/48`. Se restauró el código y se repitió `OK: 19 casos, 184 comprobaciones.` con salida 0.

Casos cubiertos: estado inicial; equipar ambos espacios; índices -1, 2 y espacio vacío; sustitución en ambos espacios conservando munición y el otro espacio; mismo tipo; espacio equipado vacío; pickup `Empty`, enum desconocido, cargador/reserva negativos y machete con munición; machete válido; disparo único y cargador agotado; machete sin disparo ni recarga; recarga parcial limitada por reserva, completa, sin reserva, capacidad 0/negativa/menor que cargador; estado inválido sin mutación (índice equipado, munición negativa en cualquier espacio, machete cargado en el otro espacio, arma desconocida); constructor conserva datos; `Equipped` con índice inválido.

## No verificado

- No se compiló ni importó en Unity: sin `.meta`, sin ensamblado, sin Play Mode. Codex debe importar, generar metadatos y compilar antes de integrar.
- No se probaron escenas, controlador, arma visual, red ni partida. El módulo no demuestra gameplay.
- No se probó el SDK de Unity en otro equipo; solo este.
- Skills `clean-code` y `test-driven-development` no existen en `.agents/skills`; no se simula su uso. Se aplicó `unity-developer` y las reglas de AGENTS.
- Los artefactos `bin/` y `obj/` generados por `dotnet` son locales y no se versionaron.

## Pendiente

Codex revisa API y decisiones, integra el módulo con el controlador/equipo de red e importa los assets con Unity. El autor prueba después la función jugable cuando exista consumidor. No se hizo merge a `main`.

## Integración Codex

Fuente 20df3a4 revisada y aplicada por rutas, sin sobrescribir trabajo de sesión en curso. Suite repetida con SDK .NET 8.0.318 de Unity: 19 casos, 184 comprobaciones, salida 0. Importación Unity terminada, compilando/actualizando false y llamada real CreateInitial().Equipped.Id = Pistol. Metadatos generados por Unity. La primera ejecución RED del apoyo fue CS2001 por archivo ausente (compilación, no comportamiento); la mutación con salida 1 fue su comprobación de sensibilidad. No se atribuye prueba jugable/de red al módulo puro. Modelo efectivo reportado DeepSeek V4.1 Flash Free; High no confirmado. Skills globales no presentes en workspace del apoyo, limitación correctamente declarada.
