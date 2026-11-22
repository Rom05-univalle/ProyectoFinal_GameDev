# Trabajo entre agentes y equipos

## Memoria compartida

Git transporta código y documentación; los chats pueden conservarse como archivo complementario. No asumir que una conversación local aparece en otro equipo o cliente.

- `AGENTS.md`: reglas estables e instrucciones de lectura.
- `Docs/STATE.md`: estado actual, bloqueos y continuación.
- `Docs/GDD.md`: diseño vigente, separando propuestas; `DESIGN.md` solo enlaza al GDD.
- `Docs/DECISIONS.md`: decisiones aceptadas y motivos.
- `Docs/CHECKLISTS.md`: hitos, IDs y aceptación; `Docs/IDEAS.md` conserva alternativas.
- `Docs/SETUP.md` y `Docs/TOOLS.md`: preparación y versiones por equipo.
- `Docs/BRIEFING.md`: respuestas confirmadas y preguntas abiertas; `Docs/ROADMAP.md`: entrega y objetivos de revisión.

Obsidian usa la raíz del repositorio como vault. Empezar por [README](../README.md) o [estado actual](STATE.md). Git sincroniza los Markdown compartidos. Las preferencias de `.obsidian/` son locales y están ignoradas por Git. Para reproducir el filtro de búsqueda y grafo, seguir [OBS-02](Tests/OBS-02.md). No guardar secretos ni transcripciones sin revisar.

## Inicio de sesión

1. Inspeccionar rama, archivos locales modificados y estado del remoto. No sobrescribir trabajo local ni actualizar automáticamente encima de cambios sin revisar.
2. En un checkout limpio de la rama acordada, traer el estado publicado mediante una actualización sin merge accidental; por ejemplo `git pull --ff-only` cuando corresponda. Si hay divergencia, resolverla antes de continuar.
3. Leer instrucciones, estado y checklist del hito activo. Los agentes abren la raíz del repositorio y Unity abre `Game/`. Verificar que el editor corresponde al proyecto y versión esperados.
4. Identificar la tarea y sus criterios de aceptación. Seleccionar y leer las skills pertinentes según AGENTS regla 13, sin esperar invocación manual. Revisar solo el código y assets relevantes; no reconstruir toda la historia del proyecto.

## Implementación y entrega

1. Implementar una tarea pequeña. Solo un agente controla el editor.
2. Esperar compilación/importación y revisar errores; ejecutar una prueba breve pertinente. Los cambios de networking requieren la verificación de clientes necesaria para el comportamiento modificado.
   Preferencia del autor (2026-11-05): pruebas habituales en Play Mode. No hacer una build Windows por cada prueba o ajuste. Construir para entrega, un defecto propio del ejecutable o una validación de procesos que la requiera; reutilizar una build compatible cuando permita comprobar el cambio.
3. Actualizar estado y decisiones. Registrar las pruebas ejecutadas y las pendientes, sin presentar lo pendiente como aprobado.
4. Revisar el diff y hacer commit de los cambios propios. No crear commits normales de funcionalidades que no compilan.
5. Dar al usuario pasos concretos de prueba. La prueba del usuario ocurre después del commit técnico y puede originar un nuevo commit de corrección.
6. Para cambiar de equipo, publicar en la rama acordada mediante push cuando el repositorio esté configurado y autorizado. Un commit local no sincroniza otro equipo. No hacer force push por rutina.

Si una tarea queda incompleta y no pasa validación, documentar el estado y conservarla explícitamente como trabajo en curso. No presentarla como implementación lista ni ocultar archivos sin guardar. La transferencia de trabajo incompleto necesita un mecanismo explícito antes de pasar a otro equipo.

## Alternancia y paralelismo

Aplicar [AGENT_EFFICIENCY.md](AGENT_EFFICIENCY.md): lecturas dirigidas, salidas breves y encargos sin investigación duplicada, conservando la validación necesaria. Incluye preparación de OpenCode como apoyo.

Reparto elegido por el autor el 2 de noviembre: Codex es agente principal para planificación técnica, requisitos, complejidad e integración; Antigravity recibe tareas más acotadas con contratos/archivos delimitados. El autor conserva decisiones de diseño y prueba humana. Prompts y protocolo de continuación en CHAT_HANDOFF.md. No duplicar investigaciones ni controlar el mismo editor para ahorrar tokens.

Recomendación inicial: alternar equipos y agentes, con una sola línea activa de implementación. No abrir el mismo proyecto Unity sobre una carpeta sincronizada en vivo por dos equipos.

Si se trabaja en paralelo: checkouts/ramas separados, tareas con archivos independientes y un responsable de integrar. Cada editor modifica su propio checkout. Un archivo de estado o una marca de tarea no constituye un bloqueo distribuido confiable.

## Orden de tareas y reparto sin choques

Antes de asignar implementación, publicar un orden topológico: cada tarea declara dependencias por ID y todas deben aparecer antes. Prohibidos ciclos y dependencias hacia tareas posteriores; renumerar/reordenar al cambiar el grafo. El número de presentación y el ID estable pueden ser distintos. Una tarea está lista cuando sus dependencias estén validadas; una rama independiente no depende de otra solo por aparecer debajo.

Ficha mínima: ID, orden, requisito GDD, objetivo y exclusiones, dependencias, entregable, aceptación, prueba, rutas que puede modificar, contratos de entrada/salida, responsable, estado y commit/evidencia. Dividir preparación/contratos, implementación, integración y validación cuando sus dependencias difieran. Al cambiar una dependencia, revisar consumidores y orden antes de seguir.

Las tareas paralelas necesitan checkout/rama separados, rutas sin solapamiento y contratos acordados; designar integrador. Escenas, prefabs, manifest/lock, ProjectSettings y estado compartido tienen un responsable de edición a la vez. Un agente puede preparar código/datos aislados mientras otro usa Unity, pero no controlar la misma instancia ni modificar sus assets simultáneamente. Los responsables anotados no son un bloqueo distribuido. Esta regla no autoriza lanzar agentes sin una tarea solicitada.

La checklist granular del MVP se prepara después de aprobar su alcance; PRE_MVP_REVIEW.md contiene un borrador de bloques, no una implementación autorizada ni calendario garantizado.

## Portabilidad

Versionar fuentes, documentación, ajustes y manifiestos necesarios; preservar `.meta`. Configurar Git LFS para assets pesados cuando se conozca el conjunto real, antes de incorporarlos al historial. Excluir cachés como Library, Temp y Logs cuando exista el proyecto Unity.

Registrar versiones de Unity, paquetes, MCP y skills. Instalar herramientas locales en cada máquina; no copiar rutas, tokens o configuración secreta del equipo anterior.

## Skills y calidad visual

Antes de entregar arte o una secuencia, consultar las observaciones del autor en [Revisión de producción](PRODUCTION_REVIEW.md) y aplicar las comprobaciones pertinentes de [Cinemáticas](CINEMATICS.md).

Hay 28 skills de proyecto en .agents/skills: catorce Unity (siete oficiales adaptadas, cuatro comunitarias y tres propias) y catorce Blender comunitarias. SKILLS.md registra procedencia, licencia, selección y límites. Comprobar catálogo en un chat recargado; no instalar otra colección global ni otro puente de editor para satisfacer sus referencias.

Separar cobertura técnica de UI de dirección artística: definir referencias, tipografía, colores, espaciado, estados de interacción y revisiones en resolución objetivo. Para game feel revisar movimiento, cámara, anticipación, impactos, audio y animaciones dentro del contexto multiplayer.

## Prompt de continuación

> Lee AGENTS.md, Docs/STATE.md y el hito activo de Docs/CHECKLISTS.md. Comprueba la rama y el estado local antes de modificar archivos. Usa Docs/GDD.md como diseño vigente y consulta las decisiones pertinentes. Continúa la tarea indicada y separa lo confirmado de las propuestas. Al terminar, valida, actualiza el estado y registra qué debe probar el usuario.

## Producción de assets asistida

Blender requiere obligatoriamente skills, con independencia de usar MCP o bpy/background (AGENTS regla 14). Para Tripo, Meshy o Hunyuan3D seguir GENERATIVE_ASSETS.md: procedencia/licencia, coste/acceso, fuente editable y validación Blender/Unity. El modelo generado o auto-rig no se considera listo por descarga/exportación.
