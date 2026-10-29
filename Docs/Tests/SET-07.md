# SET-07 - Primera build Windows

Fecha: 2026-10-28. PC actual, Unity 6000.5.6f1. SampleScene de la plantilla, sin gameplay propio. Destino StandaloneWindows64, backend Mono2x, BuildOptions.None. No se instalaron módulos ni se cambió backend.

## Resultado comprobado

BuildReport.GetLatestReport: Succeeded; cero errores, 487 advertencias, 131964187 bytes, 203.112102 segundos. Archivo generado: Game/Builds/Windows/Game.exe, junto a sus dependencias. Builds está excluido de Git.

El player se ejecutó fuera del editor. Primero se comprobó proceso vivo y log de arranque con Unity, Mono, PhysX e Input System inicializados; después se abrió una ventana visible y se inspeccionó su captura: cielo/horizonte y fondo de la plantilla URP, sin ventana de error. Se cerró con Alt+F4. Esto prueba arranque y render básico, no controles, multiplayer ni rendimiento de un juego que todavía no está implementado.

## Advertencias e incidencias

El informe agrupa dos advertencias en Compile scripts: desconexión WebSocket de Coplay durante la recarga. Las otras 485 pertenecen a Packaging assets - resources.assets; las muestras inspeccionadas son shaders Hidden/Sentis de com.unity.ai.inference con advertencias sobre módulo entero y rendimiento en d3d11. No se modificaron paquetes de Unity AI para silenciarlas.

El log de arranque contiene d3d12: failed to query info queue interface (0x80004002), seguido de inicialización correcta de Direct3D y render visible. No se presenta como ejecución sin advertencias.

La llamada MCP de build perdió respuesta durante la recarga/bloqueo del editor. Se corroboró el resultado final con el BuildReport persistido y el ejecutable, no con el resultado de esa llamada. La consulta posterior de MCP respondió. La primera programación por delayCall dejó estado Pending; ese indicador no se usa como evidencia de éxito.

Unity serializó cambios de migración del perfil URP, prefiltrado de shaders, runtime settings y ajustes de player al construir. Diff revisado. Se conservó UnityConnectSettings deshabilitado como estaba antes de la tarea; no se habilitaron servicios cloud.

## Evidencia en laptop (Antigravity, 2026-10-28)

- Equipo: Laptop Windows 11 Core 64-bit (`10.0.22621`), NVIDIA GeForce RTX 3050 6GB Laptop GPU, Unity `6000.5.6f1 (0e0577a1a2ac)`.
- Generación mediante herramienta nativa `manage_build(action="build", target="windows64", output_path="Builds/Windows/Game.exe")` (`job_id: build-84dc5121fb`), seguida de `manage_build(action="status", job_id="build-84dc5121fb")`.
- Resultado del informe de build en laptop: `result: succeeded`, `errors: 0`, `warnings: 485`, `total_size_mb: 125.85` (`Game.exe` de `671032` bytes junto con `Game_Data/`, `MonoBleedingEdge/`, `UnityPlayer.dll` y `UnityCrashHandler64.exe`), `duration_seconds: 245.269338`.
- Las 485 advertencias corresponden a los mismos shaders `Hidden/Sentis` de `com.unity.ai.inference` en `d3d11` observados en la PC (sin las 2 advertencias de desconexión WebSocket en compilación de scripts).
- Ejecución fuera del editor en laptop: se lanzó `Game/Builds/Windows/Game.exe` en modo ventana (`1280x720`), comprobando proceso activo (`PID 19560`, `MainWindowHandle` válido y `Responding: True`) y cierre limpio con `CloseMainWindow()`.
- El registro `%USERPROFILE%\AppData\LocalLow\DefaultCompany\Game\Player.log` confirmó la inicialización de Direct3D 12 en `NVIDIA GeForce RTX 3050 6GB Laptop GPU`, Mono, PhysX `4.1.2` e Input System, con el mismo aviso `d3d12: failed to query info queue interface (0x80004002)` previo al render normal.
- Los cambios transitorios escritos por Unity en `ProjectSettings.asset` y `UnityConnectSettings.asset` al construir fueron revertidos tras la prueba para conservar la configuración versionada sin habilitar servicios cloud.

## Repetición manual

Abrir `Game/Builds/Windows/Game.exe` en PC o laptop y confirmar la ventana renderizada de `SampleScene`. Las advertencias de shaders de `com.unity.ai.inference` se revisarán cuando se decida qué paquetes de plantilla se conservan.
