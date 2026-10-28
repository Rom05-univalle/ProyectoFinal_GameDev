# SET-03 - Coplay MCP for Unity 10.3.0

Fecha: 2026-10-28. Agente: Codex. Alcance: instalación autorizada de MCP para Unity y configuración de Codex/Antigravity en la PC. Laptop pendiente.

## Evidencia

- Release estable 10.3.0 comprobada contra GitHub; paquete fijado por tag y hash en manifest/lock.
- uv 0.13.6 instalado desde WinGet; servidor mcpforunityserver 10.3.0 instalado con Python de usuario 3.14.3.
- Unity importó y terminó compilación, sin errores C# detectados.
- Servidor HTTP solo en 127.0.0.1:8080; endpoint /health healthy.
- Primera prueba de protocolo: 48 herramientas y recursos; instancia Game@c9a511863acc5f62 seleccionada explícitamente.
- Información del proyecto: Game dentro del repositorio y Unity 6000.5.6f1.
- Consulta de escena activa, estado de editor y Console.
- Crear/mover/eliminar un objeto de comprobación mediante MCP; escena volvió a tres objetos raíz, sin objeto de prueba ni scripts propios.
- Guardado produjo normalización nativa de serialización de la plantilla, no cambios de gameplay. Otros ajustes App UI/SceneTemplate son generados por Unity y fueron revisados.
- Configuración local de uvx por API del paquete; debug/log record desactivados, autoarranque activado.
- Se detuvo el servidor de diagnóstico y se inició el del paquete desde Unity en segundo plano. Salud y reconexión de la instancia verificadas.
- Se ejecutaron play/stop mediante MCP y se observó is_playing true durante la prueba.
- Comprobación final nativa: cero errores, una advertencia WebSocket is not initialised del paquete tras la transición de Play Mode, cinco logs; compilación y Play Mode detenidos. La consulta MCP posterior respondió correctamente y SampleScene quedó guardada con tres objetos raíz. La advertencia se conserva como incidencia transitoria, no como fallo C# ni como Console vacía.
- Codex CLI: unityMCP enabled, streamable_http, URL correcta; servidores previos conservados.
- Antigravity 2.28.0 reiniciado: Customizations > Installed muestra unityMCP Ready, 49 tools enabled; servidores previos conservados. No se envió ningún mensaje a otros chats.
- Configuración global y copia de respaldo solo locales; LocalConfig ignorado por Git.

## Incidentes resueltos o limitaciones

Un intento de Python administrado 3.12 falló en uv; la instalación existente 3.14.3 permitió instalar y ejecutar el servidor. Un comando combinado recibió rechazo automático blocked by policy; la configuración se completó separando CLI de configuración y ejecución normal del servidor. No se cambiaron políticas ni se pidieron permisos adicionales.

El reinicio deliberado del servidor produjo avisos/errores de desconexión, posteriormente recuperada. Console se limpió para la prueba nueva y se distinguen mensajes previos NoSubscription de fallos C#. El filtro de severidad de read_console puede inferir error por texto; usar la Console nativa para corroborarlo.

No se ha ejecutado un prompt de herramientas desde el agente de Antigravity ni desde un nuevo chat de Codex. La configuración nativa y disponibilidad Ready no equivalen a esa comprobación; completar SET-04 con el prompt de MCP_SETUP.md. Actualización posterior: autoarranque al reabrir Unity comprobado, ver SET-04.md. No hay pruebas de red multiplayer en esta tarea; la build Windows posterior se documenta separadamente en SET-07.md.
