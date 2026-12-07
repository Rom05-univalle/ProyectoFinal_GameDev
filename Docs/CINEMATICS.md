# Revisión de cinemáticas · Línea de Ruptura

Actualizado el 2026-12-02. Todas las secuencias de campaña usan `PlayableDirector` persistentes con planos Cinemachine, subtítulos parametrizados desde `MissionCatalog.cs` y salto manteniendo `Espacio` o `Enter` en `CinematicPresenter.cs` (habilitado también para clientes en cooperativo). Para crear una secuencia nueva (como `Mission04`), consultar el [GDD](GDD.md) y la [guía de Timeline](../.agents/skills/unity-timeline/SKILL.md).

## Secuencias integradas por capítulo

| Misión | Intro (`~8–9 s`, saltable) | Outro (`~5–10 s`) | Continuidad diegética |
| --- | --- | --- | --- |
| `Mission01` · Abrir paso | `Intro.playable` (`8.6 s`, 2 planos): retirada del helicóptero `Hero_InsertionHeli` bajo tormenta sobre el acceso industrial | `Outro.playable`: descenso de la persiana `DESPACHO INDUSTRIAL` y corredor despejado | Enlaza con la salida industrial al inicio de `Mission02` |
| `Mission02` · Avenida cortada | `Mission02_Intro.playable`: salida desde la persiana industrial hacia la avenida cortada bajo lluvia | `Mission02_Outro.playable`: descenso por la boca `METRO · LÍNEA NORTE` y sellado de la persiana | Enlaza directamente con la escalera sellada de `Mission03` |
| `Mission03` · Línea subterránea | `Mission03_Intro.playable` (`8.6 s`, 2 planos): descenso desde la persiana sellada `METRO · LÍNEA NORTE` hacia el vestíbulo en penumbra | `Mission03_Outro.playable` (`9.0 s`): cierre de puertas corredizas, encendido de faros y aceleración real del tren héroe `+80 m` por el túnel norte | Enlaza con la llegada/salida del tren al inicio de `Mission04` |
| `Mission04` · Viaducto roto | `Mission04_Intro.playable` (`8.6 s`, 2 planos): emergencia y frenado real de `Hero_MetroTrain_Assembly` (`Z = -8.50 -> +0.50 m`) saliendo del túnel norte ante el viaducto colapsado y panorámica hacia Torre y Laboratorio | `Mission04_Outro.playable` (`8.2 s`, 2 planos): fachada brutalista sellada `COMPLEJO BIOCONTENCIÓN · LABORATORIO NORTE` y plano interior en esclusa descontaminada ante la compuerta blindada interior | Enlaza directamente con el interior del Laboratorio en `Mission05` |
| `Mission05` · Núcleo del laboratorio | `Mission05_Intro.playable` (`8.6 s`, 2 planos): continuidad desde la esclusa interior descontaminada hacia el ala de triaje y panorámica de la galería de cultivo en dos plantas | `Mission05_Outro.playable` (`9.0 s`, 2 planos + `Mission05_HeliLiftoff.anim`): despegue real de `Hero_ExtractionHeli` desde el helipuerto `H` y retirada sobre el cañón y la ciudad lejana | Cierra el arco de campaña iniciado con la inserción aérea abortada en `Mission01` |

## Criterios obligatorios de revisión

1. Identificar la misión y dar contexto práctico sin redundar el número de nivel en el subtítulo (el número pertenece al selector). Orientar hacia el primer objetivo en la intro y confirmar el cierre físico/narrativo antes de mostrar resultados en el outro. [ENV-04](Tests/ENV-04.md) · [MISSION03-01](Tests/MISSION03-01.md).
2. Usar el entorno jugable real para encuadres representativos. Revisar en Game View primer plano, silueta lejana, continuidad del capítulo anterior, UV sin estiramiento, mallas sin clipping, ausencia de fugas de luz exterior/cielo en interiores y cero elementos sin función diegética. Aplicar [producción](PRODUCTION_REVIEW.md) a todo prop visible en cámara.
3. Revisar textos en `MissionCatalog.cs`, contraste de subtítulos en `1280 × 720` y `1920 × 1080`, y coherencia del audio ambiental (sin lluvia dentro de interiores/metro).
4. Comprobar bindings, salto con `Espacio`/`Enter` y reproducción entrando desde `MainMenu`. Al terminar la intro deben volver limpiamente cámara (`ShoulderCamera`), entrada y HUD (y la malla local del jugador nunca debe quedar oculta tras cinemática). Al terminar el cierre, confirmar resultados centrados (`SessionPresenter.LayoutResultButtons`), `RPC_Retry` (restaurando estado animado como el tren en `Z = 86 m`), `Siguiente misión` manteniendo el `NetworkRunner` activo y retorno limpio a `MainMenu`.

Referencias: [POLISH-01](Tests/POLISH-01.md) · [ENV-02](Tests/ENV-02.md) · [CAMPAIGN-ENV-01-B](Tests/CAMPAIGN-ENV-01-B.md) · [CAMPAIGN-ENV-01-D](Tests/CAMPAIGN-ENV-01-D.md) · [MISSION03-01](Tests/MISSION03-01.md) · [MISSION04-01](Tests/MISSION04-01.md). La verificación cooperativa completa desde ambos clientes en los cuatro capítulos sigue pendiente.
