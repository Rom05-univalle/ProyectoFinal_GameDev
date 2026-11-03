# OpenCode de escritorio: auditoría de apoyo

Fecha: 2026-11-02, America/La_Paz. Sin tarea de checklist asignada; auditoría pedida por el autor. Alcance: repositorio, skills compartidas, MCP y puente Coplay. No se modificaron escenas, paquetes, gameplay ni Blender, y no se instalaron componentes.

## Repositorio

- `git rev-parse --show-toplevel` devolvió `C:/Universidad/ProyectoFinal_GameDev`.
- `git remote -v`: `origin` es `https://github.com/Rom05-univalle/ProyectoFinal_GameDev.git`; rama `main`.
- `git status --short` estaba vacío al iniciar; no había cambios locales ajenos que conservar.
- `Game/ProjectSettings/ProjectVersion.txt`: `6000.5.6f1 (0e0577a1a2ac)`.
- El editor abierto corre con `-projectPath C:\Universidad\ProyectoFinal_GameDev\Game` (PID 23448).

## Skills compartidas

- `.agents/skills` contiene 29 directorios: 14 Blender, 14 Unity y Caveman.
- El catálogo de esta sesión de OpenCode enumeró las 29 skills y ninguna colección adicional.
- Los 29 `SKILL.md` existen y su frontmatter declara el nombre de la carpeta (29 de 29 legibles con nombre coincidente).
- Caveman se cargó con la herramienta de skills y se aplicó a la comunicación de esta sesión.
- La comprobación de lectura es estática para 28 archivos; no se cargó el cuerpo completo de las otras 28 para no consumir contexto sin necesidad. Descubrimiento y carga no demuestran aplicación correcta en una tarea real.

## MCP disponible y configuración

- Configuración de usuario `~/.config/opencode/opencode.jsonc` contenía solo `$schema`; OpenCode no tenía servidores MCP.
- Se añadió una única entrada remota `unityMCP` con `url` `http://127.0.0.1:8080/mcp` y `enabled: true`, conservando el resto del archivo. No se añadieron credenciales ni otras conexiones.
- No se configuró el servidor Blender: esta auditoría no abre Blender y su entrada corresponde a una tarea de assets posterior.
- La entrada es configuración local del equipo; no se versiona en Git.

## Coplay contra Game/

- `http://127.0.0.1:8080/health` respondió 200 con versión 10.3.0.
- `mcpforunity://instances` (lectura nativa desde OpenCode): una instancia, `Game@c9a511863acc5f62`, Unity `6000.5.6f1`.
- `mcpforunity://project/info`: `projectRoot` `C:/Universidad/ProyectoFinal_GameDev/Game`, `projectName` `Game`, `unityVersion` `6000.5.6f1`, `platform` `StandaloneWindows64`.
- `mcpforunity://editor/state`: `ready_for_tools: true`, compilación terminada, sin Play Mode. Escena activa `Assets/_Project/Tests/Fusion/FusionConnectionCheck.unity`; no se cargó, guardó ni modificó.
- `read_console` con filtro de errores devolvió cinco mensajes `NoSubscription` del servicio generativo de Unity; no hay errores C# en esa consulta. El filtro del paquete infiere severidad por texto, como se registra en MCP_SETUP.md.
- `editor.state.assets.external_changes_dirty` estaba en `true` al consultar; OpenCode no ejecutó refresco ni escritura sobre assets.

## Pendiente

- Primer encargo acotado con contrato de CHAT_HANDOFF.md y revisión de calidad por Codex.
- Revisión humana de si OpenCode debe configurar también el servidor Blender cuando se autorice trabajo de assets.
- Preparación equivalente en el otro equipo; no se asumió sincronización.
- No se midió ahorro de tokens.
