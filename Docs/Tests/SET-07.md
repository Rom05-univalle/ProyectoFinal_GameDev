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

## Repetición manual

Abrir Game/Builds/Windows/Game.exe en esta PC y confirmar la misma imagen. Para laptop generar otra build local; no copiar este resultado como prueba de ese equipo. Las advertencias de shaders deberán revisarse al decidir qué paquetes de la plantilla se utilizarán realmente.
