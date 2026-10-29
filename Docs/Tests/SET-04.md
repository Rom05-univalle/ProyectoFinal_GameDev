# SET-04 - Lectura MCP desde agentes

Fecha: 2026-10-28. Estado: parcial (Antigravity verificado en PC y laptop; Codex configurado en PC y laptop, pendiente llamada nativa desde un chat nuevo de Codex).

## Antigravity en PC: evidencia aportada por el autor

El autor compartió la respuesta del agente tras ejecutar el prompt de comprobación. No es una nueva ejecución realizada por Codex en esta sesión.

- Leyó AGENTS.md, STATE.md, MCP_SETUP.md y H0.
- Enumeró una instancia Game@c9a511863acc5f62 y la seleccionó explícitamente.
- Consultó proyecto y estado: Unity 6000.5.6f1, Windows, editor idle, sin Play Mode ni compilación pendientes.
- Consultó SampleScene guardada, tres objetos raíz: Main Camera, Directional Light y Global Volume.
- Console: cero fallos C#; un aviso WebSocket del paquete y cinco mensajes NoSubscription del servicio Unity AI, separados en su informe.
- Informó que no modificó escenas, paquetes ni archivos.

## Antigravity en laptop: ejecución nativa directa (2026-10-28)

Durante la preparación de la laptop en Antigravity 2.28.1, el agente invocó directamente los recursos y herramientas nativas de `unityMCP`:

- `list_resources` y `read_resource(uri="mcpforunity://instances")`: detectó `Game@c9a511863acc5f62` (`unity_version: 6000.5.6f1`).
- `call_mcp_tool(ToolName="set_active_instance", Arguments={"instance": "Game@c9a511863acc5f62"})`: seleccionó explícitamente la instancia activa.
- `read_resource(uri="mcpforunity://project/info")` y `read_resource(uri="mcpforunity://editor/state")`: confirmó `projectRoot: C:/Universidad/ProyectoFinal_GameDev/Game`, `unityVersion: 6000.5.6f1`, `platform: StandaloneWindows64`, `ready_for_tools: true`, `phase: idle`.
- `manage_scene(action="get_active")` y `manage_scene(action="get_hierarchy")`: verificó `SampleScene` (`Assets/Scenes/SampleScene.unity`, `isDirty: false`, `rootCount: 3`: `Main Camera`, `Directional Light` y `Global Volume`).
- `read_console`: cero errores C# y cero advertencias de compilación; distinguió dos mensajes informativos de conexión MCP, un mensaje de AI Toolkit y cinco mensajes `NoSubscription` del servicio generativo de Unity AI.
- `manage_gameobject`: creó un cubo temporal `McpLaptopCheck` en `(0, 1, 0)`, modificó su posición a `(0, 2, 0)`, lo eliminó y guardó la escena con `manage_scene(action="save")`, verificando `rootCount: 3` e `isDirty: false`.
- `manage_editor(action="play")` y `manage_editor(action="stop")`: comprobó entrada (`is_playing: true`) y salida (`is_playing: false`) de Play Mode.
- Autoarranque en laptop comprobado: al iniciar Unity sin servidor externo previo, Unity lanzó en segundo plano su servidor HTTP en `127.0.0.1:8080` y conectó `Game@c9a511863acc5f62` (`session_id: e23cf709-8842-4e69-80e7-7bc5a736491b`).

## Pendientes

- Ejecutar la comprobación nativa desde un chat nuevo de Codex (en PC o laptop, donde `codex mcp get unityMCP` ya confirma `enabled: true` y `url: http://127.0.0.1:8080/mcp`) manteniendo Unity abierto.
- Autoarranque comprobado tanto en PC (`session_id: e1f1660a-3497-48a1-bfe5-24686f2bef25`) como en laptop (`session_id: e23cf709-8842-4e69-80e7-7bc5a736491b`). Esta prueba demuestra el puente y el servidor gestionado por Unity, pero no sustituye la llamada nativa desde un chat de Codex.

## Comprobación previa en Codex (PC)

El catálogo de herramientas de aquel chat previo de PC no expuso `unityMCP` y `/health` no respondió en ese momento porque Unity estaba cerrado. En laptop, Codex CLI (`0.165.0-alpha.1.2`) dejó registrado `unityMCP` (`enabled: true`, `transport: streamable_http`, `url: http://127.0.0.1:8080/mcp`) conservando `codex_app`, `cua_repl` y `node_repl`.

## Actualización de seguimiento (2026-10-29)

Codex ya realizó selección de instancia y lectura nativa del proyecto, escena, jerarquía, Console e informe de build en laptop; evidencia en Tests/H0-LAPTOP-REVIEW.md (desde Tests, H0-LAPTOP-REVIEW.md). El pendiente anterior de llamada nativa queda superado por esa evidencia. El prompt completo aún requiere enumeración explícita del recurso de instancias; no se repitió en esta revisión documental. El turno actual no expone herramientas Unity MCP; no se verificó nuevamente el estado vivo del servidor.
