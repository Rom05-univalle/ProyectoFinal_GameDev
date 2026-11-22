# MCP for Unity: configuración y comprobación

Fecha: 2026-10-28. Alcance: PC y laptop preparadas y verificadas. Hito H0, tareas SET-03 y SET-04. No se instalaron Photon, skills adicionales ni dependencias opcionales de herramientas.

## Componentes fijados

- Paquete Unity: `com.coplaydev.unity-mcp`, versión 10.3.0.
- URL en manifest: `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#v10.3.0`.
- Commit resuelto en packages-lock: `aa5fc638d623f56178d50329d9ad8c541a57fe66`.
- Servidor Python: `mcpforunityserver==10.3.0`.
- uv en PC: 0.13.6, instalado desde WinGet. Python de usuario en PC: 3.14.3.
- uv en laptop: 0.13.1, instalado en directorio local de usuario (`.local/bin`). Python de usuario en laptop: 3.12.10.
- Transporte: HTTP local, servidor `http://127.0.0.1:8080`, endpoint MCP `http://127.0.0.1:8080/mcp`.

No se expuso el servidor en LAN, no se abrió un puerto del router y no se añadió un servicio remoto de terceros. Cada computadora tendrá su propio servidor local. Que ambos clientes estén configurados no autoriza dos agentes escribiendo al mismo editor.

## Preparación en la PC

Se añadió el paquete al manifest existente conservando las dependencias. Unity lo resolvió, importó y terminó la compilación. El servidor se instaló con uv usando Python de usuario. Un intento de instalar Python administrado 3.12 falló por un enlace de versión de uv; se usó la instalación existente 3.14.3 y se comprobó funcionamiento.

Se configuró en las preferencias locales de Unity la ruta real de uvx. Esa ruta es propia de la PC y no se copia a la laptop. Se dejó habilitado Auto-Start Server on Editor Load, con Debug Logging y Log Record desactivados. Las preferencias se escribieron por la API del propio paquete a través de MCP, sin generar scripts de escena o inicializadores propios.

Después del arranque inicial de comprobación se probó el arranque gestionado por el paquete Unity: servidor en segundo plano, sin ventana de terminal, y sesión activa del proyecto Game. El servidor de comprobación independiente se detuvo; el que queda en uso lo gestiona Unity. El inicio automático se comprobó después: cierre del editor, apertura del mismo Game y respuesta healthy 10.3.0 con nueva sesión, instancia seleccionada y lectura de SampleScene guardada con tres objetos raíz.

## Codex

Se registró globalmente con la CLI instalada, conservando los servidores anteriores:

```powershell
codex mcp add unityMCP --url http://127.0.0.1:8080/mcp
codex mcp get unityMCP
```

Configuración equivalente en el archivo local `~/.codex/config.toml`:

```toml
[mcp_servers.unityMCP]
url = "http://127.0.0.1:8080/mcp"
```

La CLI confirmó `enabled: true` y `transport: streamable_http`. Este chat ya estaba en ejecución al añadir el servidor: la entrada configurada no garantiza que aparezcan herramientas nuevas dentro de una sesión antigua. Probar un chat nuevo y, si no aparecen, reiniciar el cliente Codex manteniendo abierto Unity. No añadir una segunda entrada duplicada ni cambiar a otro editor para resolverlo.

## Antigravity 2.28.0

Se añadió `unityMCP` al archivo local `~/.gemini/config/mcp_config.json`, conservando los otros servidores:

```json
{
  "mcpServers": {
    "unityMCP": {
      "serverUrl": "http://127.0.0.1:8080/mcp",
      "disabled": false
    }
  }
}
```

El ejemplo es solo la entrada nueva: no reemplazar un archivo existente por este fragmento ni eliminar otras conexiones. Se guardó una copia previa en LocalConfig, excluida de Git. Se reinició Antigravity para cargar el cambio. Comprobar en Customizations > Installed > MCP Servers y luego con el prompt de lectura del final. No se envió un mensaje a ningún chat de Antigravity durante la configuración.

Resultado observado después de reiniciar: unityMCP en estado Ready y 49 tools enabled. La prueba de protocolo inicial descubrió 48 herramientas; el número visible en el cliente se registra como evidencia, no como requisito fijo. La ejecución del prompt por el agente de Antigravity queda pendiente del autor.

Antes del reinicio se observó un error previo de brave_devtools; tras recargar apareció Ready, sin modificar esa conexión. Es una integración distinta de Unity MCP.

## Pruebas ejecutadas

- Endpoint `/health` respondió healthy.
- Cliente MCP de diagnóstico descubrió 48 herramientas y los recursos del paquete.
- Se encontró una instancia Game y se seleccionó explícitamente antes de usar herramientas.
- Recursos de proyecto confirmaron la ruta Game y Unity 6000.5.6f1.
- Lectura de escena activa y jerarquía disponibles; SampleScene tenía tres objetos raíz.
- Creación, movimiento y eliminación de un único objeto de comprobación mediante herramientas MCP. El objeto fue retirado; no queda contenido de prueba ni script temporal.
- Guardado de la escena y nueva comprobación de tres objetos raíz.
- Entrada y salida de Play Mode por MCP, con estado de ejecución observado y reconexión de editor.
- Console nativa final: cero errores y una advertencia del paquete WebSocket is not initialised tras Play Mode; una consulta posterior funcionó. Se conserva la incidencia y no se declara Console vacía.
- Preferencias comprobadas: uvx configurado, debug desactivado, autoarranque activado.

Estas pruebas demuestran el servidor y el puente del editor. La llamada desde el agente de cada cliente después de recargar se debe distinguir de la prueba de protocolo. No afirmar que un chat usó herramientas si solo existe su configuración.

El guardado normalizó la serialización de cámara, luz y ajustes de iluminación de la plantilla al formato actual del editor, manteniendo sus tres objetos originales. Unity también actualizó ajustes estándar de App UI y plantillas de escena. Revisar ese diff junto al manifest; no se añadieron mecánicas de juego.

## Console y diagnóstico

El reinicio deliberado del servidor produjo mensajes de desconexión/reintento; se conservaron como explicación de la prueba y luego se limpió Console para observar mensajes nuevos. No hubo errores C# detectados en la compilación del paquete. El servicio generativo de Unity puede emitir NoSubscription, independiente de Coplay.

El filtro de read_console del paquete puede inferir severidad por el texto del mensaje; un texto que empieza por Error reason puede aparecer como error en esa herramienta aunque la Console nativa lo trate como log. Distinguirlo de un fallo C# o de conexión real. No borrar mensajes para simular una comprobación correcta.

El paquete de terceros puede emitir sus propios mensajes de inicio y diagnóstico. Las reglas sin logs rutinarios/coloreados siguen aplicándose al código propio. Debug Logging y Log Record del MCP quedan apagados.

## Preparación y verificación en laptop

El procedimiento de [LAPTOP_HANDOFF.md](LAPTOP_HANDOFF.md) se ejecutó en la laptop el 2026-10-28:

1. Se verificó el clon limpio en `main`, Git 2.53.0.windows.1, Git LFS 3.7.1 y Unity 6000.5.6f1 (`0e0577a1a2ac`) con soporte `windowsstandalonesupport` Mono.
2. Unity importó `Game/` y resolvió `com.coplaydev.unity-mcp@da7b9ae4aeeb` (10.3.0) sin errores C#.
3. Se comprobó Python 3.12.10 y `uv 0.13.1`, y se instaló `mcpforunityserver==10.3.0` mediante `uv tool install --python python mcpforunityserver==10.3.0`.
4. Se configuraron las preferencias locales de `EditorPrefs` para la ruta local de `uvx.exe`, transporte HTTP local `http://127.0.0.1:8080`, `AutoStartOnLoad` activado y `DebugLogs` / `LogRecordEnabled` desactivados. Se comprobó que al iniciar Unity sin servidor externo previo, el propio editor lanza el proceso local en segundo plano y conecta la sesión `Game@c9a511863acc5f62`.
5. Se registró `unityMCP` en Codex (`26.1023.6621.0` / CLI `0.165.0-alpha.1.2`) con `codex mcp add unityMCP --url http://127.0.0.1:8080/mcp`, conservando `codex_app`, `cua_repl` y `node_repl`, y guardando respaldo local en `LocalConfig/` (ignorado por Git).
6. En Antigravity 2.28.1 se verificó `unityMCP` activo en `~/.gemini/config/mcp_config.json` (con respaldo en `LocalConfig/`) y el agente ejecutó directamente recursos y herramientas nativas: enumeración y selección de `Game@c9a511863acc5f62`, lectura de `mcpforunity://project/info` y `mcpforunity://editor/state`, inspección de `SampleScene` (`Main Camera`, `Directional Light`, `Global Volume`), lectura de Console, prueba reversible en escena (`McpLaptopCheck` creado, movido y eliminado, escena guardada limpia con `rootCount: 3`), entrada/salida de Play Mode y build Windows `StandaloneWindows64` Mono.

Pasos de referencia para futuras reinstalaciones:

1. Clonar/actualizar el repositorio y abrir Game con Unity 6000.5.6f1.
2. Dejar que Package Manager resuelva exactamente el paquete fijado.
3. Instalar Git, Python compatible y uv; comprobar sus versiones y rutas locales.
4. Abrir el panel del paquete con Ctrl+Shift+M o desde Window > MCP for Unity.
5. En Advanced, seleccionar el uvx real del equipo si no se detecta. No copiar la ruta de usuario de otro equipo.
6. Usar HTTP Local, 127.0.0.1:8080. Arrancar servidor, conectar y comprobar Session Active (Game).
7. Configurar solo Codex y Antigravity, conservando sus conexiones existentes. Evitar Configure All Detected Clients si no se desea modificar otros clientes.
8. Recargar cada cliente y ejecutar el prompt de lectura. Activar autoarranque cuando la comprobación funcione.
9. Actualizar TOOLS.md y SET-04 con la evidencia de ese equipo. La instalación local no viaja por Git.

## Local Checkout y modelo

Usar Local Checkout para esta etapa: corresponde a la raíz del repositorio que contiene el Game abierto en Unity. New Worktree crea otro checkout; necesitaría su propio editor abierto y seleccionar su instancia MCP para no modificar el proyecto equivocado. No aporta una ventaja para alternar un solo implementador entre clientes.

Para comprobar conexión y leer documentación, se puede usar un modelo con esfuerzo Medium disponible. High es una opción para problemas de arquitectura/red o depuración compleja; no es requisito del MCP. En la captura del autor, el modelo seleccionado se llama Gemini 4 Argon High. No se cambió el modelo ni el preset de permisos del cliente.

## Prompt para iniciar en Antigravity o un chat nuevo de Codex

> Lee AGENTS.md, Docs/STATE.md, Docs/MCP_SETUP.md y el hito H0 de Docs/CHECKLISTS.md. Trabaja en Local Checkout de ProyectoFinal_GameDev. Por ahora verifica la conexión sin implementar gameplay: encuentra el servidor unityMCP, enumera las instancias y selecciona la que corresponda a Game dentro de este repositorio. Usa MCP para consultar información del proyecto, escena activa, jerarquía y Console. Confirma la versión de Unity y distingue errores de compilación, conexión y mensajes NoSubscription. No crees scripts temporales ni modifiques la escena. Si no tienes las herramientas, informa exactamente qué falta; no simules resultados ni reinstales todo. No uses emojis. Resume la evidencia y espera la siguiente tarea.

## Fuentes

- [Coplay, código y releases](https://github.com/CoplayDev/unity-mcp/releases/tag/v10.3.0).
- [OpenAI, MCP en Codex](https://developers.openai.com/codex/mcp/).
- [Antigravity, MCP](https://antigravity.google/docs/mcp/).
- [Antigravity, modelos](https://antigravity.google/docs/models/).
- [uv, instalación](https://docs.astral.sh/uv/getting-started/installation/).

## Actualización de seguimiento (2026-10-29)

Codex seleccionó la instancia y leyó el proyecto, la escena, la jerarquía, Console y el informe de build en laptop. Queda pendiente la enumeración explícita del recurso de instancias en SET-04. [H0-LAPTOP-REVIEW](Tests/H0-LAPTOP-REVIEW.md).

## Seguimiento del 2026-11-22

Durante ART-UG-05 se cerró el WebSocket hacia el editor en Play Mode mientras `/health` seguía respondiendo. Al salir de Play Mode, el panel recuperó la sesión y Coplay volvió a consultar el editor y Console. La disponibilidad se comprobó durante esa prueba. [ART-UG-05](Tests/ART-UG-05.md).
