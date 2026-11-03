# Agentes y uso eficiente de contexto

Actualizado: 2026-11-02. Complementa WORKFLOW.md y CHAT_HANDOFF.md.

## Reparto vigente después de las primeras entregas (2026-11-03)

Sustituye recomendaciones anteriores de Argon como modelo general o de asignar modelado al apoyo. Son preferencias de trabajo basadas en lo reportado por el autor, no una comparación certificada de capacidades. Nombres y disponibilidad de modelos según los clientes del autor; no se verificaron sus catálogos ni límites.

| Cliente / modelo | Uso recomendado por encargo | Nivel |
| --- | --- | --- |
| Codex | Modelado/rigging/animación, operación MCP, autoridad/red, depuración e integración | Se mantiene el modelo seleccionado por el autor. |
| Antigravity / Gemini 3.8 Flash High | Cambios pequeños de código/datos con interfaces cerradas; archivos aislados; sin Unity/Blender/MCP inicialmente | High según selección que comunica el autor. Primera entrega acotada y revisión antes de ampliar. |
| Antigravity / Claude Sonnet 5.5 | Resolver una duda concreta de contrato o revisar un diff difícil y corto, con contexto mínimo y salida limitada | Mantener configuración del autor; no encargar implementación larga por su cuota reducida reportada. |
| Antigravity / Argon | Solo si el autor lo vuelve a elegir o para un encargo expresamente delimitado | No usar automáticamente como alternativa al agotar otra cuota. |
| OpenCode / DeepSeek | Módulos C# aislados, transformaciones de datos y pruebas de comportamiento con contrato concreto | High para el primer módulo real de equipo/stamina; evaluación posterior por calidad y retrabajo. |
| OpenCode / DeepSeek | Rellenar datos con esquema, cambios mecánicos o texto ya especificado | Low; Default si el cliente no ofrece Low o se quiere medir su comportamiento habitual. |
| OpenCode / DeepSeek | Problema acotado que High no resolvió y merece otro intento | Max solo por elección expresa del autor; no predeterminado. |

Cada prompt lleva modelo y nivel exactos recomendados, motivo y alternativa solo si el autor comunica que cambió disponibilidad/cuota. No cambiar automáticamente de proveedor. Default/Low/High/Max se tratan como opciones del cliente, sin asegurar qué modelo interno usan.

No buscar consumir tokens por sí mismo: delegar una porción útil que evite trabajo de implementación a Codex. El próximo candidato OpenCode es el modelo puro de dos espacios de equipo y sus pruebas, sin escenas/red/arte; antes de despachar se fijan firmas y forma real de compilación. `dotnet --list-sdks` en esta revisión no enumeró SDKs; tener ejecutable dotnet no acredita compilador de pruebas. No instalar un SDK por suposición. Antigravity puede recibir datos de armas o un cambio pequeño de presentación tras cerrar esquema; no otra tarea larga Blender/MCP.

Aplicar AGENTS regla 16: mínimo revisable, diagnóstico antes de repetir, dos fallos sin evidencia nueva detienen enfoque; veinte minutos sin entregable requieren reporte y devolución de control si procede. No rehacer modelado/QA completo para pulir un defecto menor aceptable del maniquí. Headless y Python pueden ser apropiados para Blender con skills; el problema es el alcance, los bucles y las comprobaciones declaradas sin ejecutarlas.


Cambio posterior del autor: usar OpenCode de escritorio. Se desinstaló exclusivamente el paquete global npm `opencode-ai`; npm confirmó eliminación de tres paquetes y listado global vacío para ese nombre. Las pruebas CLI descritas abajo son históricas. La captura aportada muestra selección de modelos en escritorio, no prueba MCP ni aplicación de skills. Configuración revisada por OpenCode el 2026-11-02: 29 skills descubiertas y MCP `unityMCP` de lectura contra el proyecto Game correcto; ver [Tests/OPENCODE-01.md](Tests/OPENCODE-01.md). No se reinstaló la CLI.

## Reparto y práctica compartida

El autor solicita incorporar OpenCode como apoyo para reducir consumo en Codex y Antigravity. Codex mantiene coordinación e integración. OpenCode puede recibir inventarios, revisión de enlaces, propuestas documentales o cambios pequeños con contrato definido. Usar la plantilla de CHAT_HANDOFF.md indicando OpenCode como destinatario. No ejecutar encargos automáticamente ni compartir el control de Unity. El ahorro depende de evitar trabajo duplicado y de la calidad de la entrega; otro cliente usando la misma cuota no debe asumirse como cuota independiente.

- Leer reglas, estado e hito activo y después fuentes pertinentes. Buscar fragmentos antes de volcar archivos completos; ampliar cuando sea necesario.
- Responder brevemente conservando decisiones, pruebas, bloqueos y siguiente paso. Evitar narrar cada comando o repetir antecedentes.
- Filtrar salidas extensas antes de incorporarlas al contexto. Preferir CLI/API cuando permitan comprobar lo mismo; usar capturas y árboles de accesibilidad cuando aporten evidencia necesaria.
- Cargar solo las skills pertinentes. Conservar pruebas necesarias y errores accionables. No atribuir porcentajes de ahorro sin medición.

## Herramientas

**Caveman:** añadida por petición posterior del autor a `.agents/skills/caveman/`, desde la copia global revisada, con licencia Apache-2.0 conservada. Fuente: https://github.com/JuliusBrussee/caveman. AGENTS regla 15 exige leerla y usarla por defecto en todos los agentes; el usuario puede pedir más detalle o desactivarla. Ahora hay 29 skills compartidas. Verificados archivo, licencia y regla; descubrimiento y carga dinámica comprobados en OpenCode, pendientes en una sesión nueva de Codex y Antigravity. Orienta respuestas concisas; no comprime imágenes, contexto histórico ni llamadas MCP.

**RTK (Rust Token Killer):** candidato para filtrar salida de comandos. Fuente: https://www.rtk-ai.app/docs/getting-started/installation/. No instalado ni medido. Evaluarlo con comandos representativos conservando acceso a salida original. Confirmar integración antes de habilitar hooks globales. El ahorro de terminal no equivale al de toda una sesión ni comprime automáticamente MCP o capturas.

**OpenCode:** CLI 1.19.5 se instaló históricamente en laptop con `npm.cmd install -g opencode-ai@1.19.5`, según https://opencode.ai/docs/, y se desinstaló después. El uso actual es OpenCode de escritorio abriendo la raíz del repositorio. Elegir explícitamente un modelo gratuito disponible con `/models`. La aplicación abierta no implica que todos sus modelos sean gratuitos; límites, disponibilidad y tratamiento de datos dependen del proveedor: https://opencode.ai/docs/models/. No guardar credenciales en Git ni copiar conexiones secretas. La configuración MCP vive en `~/.config/opencode/opencode.jsonc` y no hereda automáticamente las conexiones de los otros agentes: se añadió solo `unityMCP` remoto en `http://127.0.0.1:8080/mcp`. Blender MCP queda sin configurar hasta una tarea de assets autorizada.

## Pruebas históricas en laptop (CLI)

- `opencode.cmd --version`: 1.19.5; ayuda CLI responde.
- `opencode.cmd debug skill`: 29 entradas totales; 28 ubicadas en este repositorio. Verifica descubrimiento, no lectura o aplicación de cada skill por un modelo.
- `opencode.cmd models opencode`: catálogo consultado; incluyó `opencode/deepseek-v4.1-flash-free`.
- Prueba mínima con ese modelo fuera del repositorio: responder OK sin herramientas ni lectura de archivos; devolvió OK, código 0. Sin envío de código del proyecto ni prueba de implementación Unity.
- npm informó postinstall no autorizado por su configuración; no se cambió esa política. Las comprobaciones anteriores funcionaron con el ejecutable instalado.

Pendiente: primer encargo acotado y revisión de calidad; comprobar lectura de reglas y skills al trabajar; RTK y preparación del otro equipo. No se midió ahorro de tokens. No se modificó Unity para esta preparación.

## Verificación de OpenCode de escritorio (2026-11-02)

- Repositorio correcto en `C:/Universidad/ProyectoFinal_GameDev`, rama `main`, sin cambios locales al iniciar.
- Catálogo de la sesión con las 29 skills compartidas; 29 `SKILL.md` legibles con nombre de frontmatter coincidente. Caveman cargada con la herramienta de skills; las otras 28 no se leyeron completas para no gastar contexto.
- `~/.config/opencode/opencode.jsonc` no tenía servidores MCP. Se añadió solo `unityMCP` remoto (`http://127.0.0.1:8080/mcp`), conservando el resto del archivo y sin credenciales.
- Lectura nativa desde OpenCode: una instancia `Game@c9a511863acc5f62`, proyecto `C:/Universidad/ProyectoFinal_GameDev/Game`, Unity `6000.5.6f1`, `ready_for_tools: true`. Sin Play Mode y sin cambios de escena. Console solo mostró mensajes `NoSubscription` al filtrar errores.
- No se abrió ni modificó Blender; su servidor MCP no se configuró. Evidencia en [Tests/OPENCODE-01.md](Tests/OPENCODE-01.md).
