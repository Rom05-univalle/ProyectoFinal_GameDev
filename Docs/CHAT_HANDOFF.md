# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-14. La pausa histórica del 3 de noviembre terminó y el alcance del MVP ya fue aceptado. La raíz del agente es ProyectoFinal_GameDev y Unity abre Game/. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

- Para nuevas escenas y secuencias, consultar [Revisión de producción](PRODUCTION_REVIEW.md) y [Cinemáticas](CINEMATICS.md). Incluyen los problemas señalados por el autor y sus pruebas.

- Último flujo de campaña: portada, modo, selección de nivel, preparación e inicio. La pausa usa un velo translúcido y el jugador tiene reacción de torso al daño. [POLISH-01](Tests/POLISH-01.md).
- Para continuar, consulta el orden y el prompt de [POLISH-NEXT](Tasks/POLISH-NEXT.md). La prioridad propuesta es validar «Abrir paso» completo antes de elegir la primera mejora persistente y el alcance del segundo nivel.

- AUDIO-01C ajustó clics, voces, disparos y cadencia de pisadas. Quedan la escucha comparativa y la prueba jugada de sincronía. [AUDIO-01C](Tests/AUDIO-01C.md).

- Jugar desde MainMenu en Unity 6000.5.6f1. El flujo es portada, preparación, MissionLoading y Mission01. La ficha de contrato aparece solo en preparación. [UI-FLOW-01](Tests/UI-FLOW-01.md).
- Mission01 es «Abrir paso». Recorre acceso industrial, galería de bombas y patio de evacuación. El checkpoint normal restaura la instantánea al llegar. En difícil se reinicia la misión. [NIVEL1-02](Tests/NIVEL1-02.md), [NIVEL1-03](Tests/NIVEL1-03.md) y [NIVEL1-04](Tests/NIVEL1-04.md).
- ENV-02 añadió cierres opacos y diferenció acceso, galería y patio. El foco de resultados se activa con navegación. Los refuerzos adaptan grupo, intervalo y cupo a la etapa y la salud del equipo. [ENV-02](Tests/ENV-02.md).
- Los infectados usan ataques alternados. Hay tres variantes PBR con un rig común, verificadas en la galería junto con audio y UI carmesí. [INFECTADO-02](Tests/INFECTADO-02.md).
- Equipo propio de Blender en mano y como recogible. Se inicia con pistola y machete. En el banco se puede recoger el bate. E usa estaciones de munición y G despliega una caja de campaña por jugador. HUD con tiers, zona de cabeza y reacciones de impacto. [ART-PROPS-01](Tests/ART-PROPS-01.md) y [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- La autoridad limita Tier 2 a un arma por jugador. El bate hace 30 con stamina y 15 sin ella. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Priorizar una partida completa del autor. Siguen abiertos el cronometraje de 10–15 min, el balance y el recorrido cooperativo PC/laptop. Usar Play Mode para las pruebas habituales. Consultar el registro de cada build para saber qué revisión contiene.

Los criterios de ejecución, commits y límites de las pruebas recientes están en [RECENT_WORK](RECENT_WORK.md).

## Reparto actualizado

Ver AGENT_EFFICIENCY.md: Codex retoma modelado y MCP; Antigravity Gemini 3.8 Flash High para encargos pequeños sin editores, Sonnet 5.5 para análisis difícil corto; OpenCode DeepSeek High para primer módulo puro de código. No usar Argon ni Max automáticamente. MVP-02B/02C ya entregados, no reenviarlos. Cada futuro prompt especifica modelo/nivel y aceptación mínima; aplicar AGENTS regla 16.

## Responsabilidades aceptadas por el autor

OpenCode ya entregó MVP-02B y MVP-09A. El módulo de equipo se integró en `42e8316` y los maniquíes de Antigravity en MVP-02C se incorporaron al proyecto. Consultar [STATE](STATE.md) antes de asignar de nuevo.

- Codex: agente principal para decisiones técnicas, requisitos, dependencias, integración, networking, depuración compleja y revisión final. El autor aprueba diseño y prueba jugabilidad.
- Antigravity: tareas acotadas que Codex y el autor delimiten: inventarios de assets/licencias, revisión documental, datos/configuración o módulos pequeños con contratos ya acordados. No limitarlo a documentación por regla: puede implementar tareas técnicas con alcance y validación claros.
- Reducir consumo de tokens evitando que ambos agentes investiguen lo mismo o reconstruyan el proyecto entero. Usar entregas concretas, resultados breves y evidencias; no omitir validación para ahorrar tokens.
- Un solo controlador de Unity por instancia. Mientras Codex importa o prueba Fusion, Antigravity no modifica escenas, prefabs, paquetes ni ProjectSettings en ese checkout. Sin tareas delimitadas no hay permiso automático para lanzar agentes o editar en paralelo.

Para trabajo paralelo usar ramas/checkouts separados, archivos sin solapamiento, contratos definidos e integrador. Para trabajo secuencial en la misma raíz, transferir control explícitamente tras guardar, validar y registrar commit/pendientes. No pedir a ambos que actualicen simultáneamente STATE.md.

## Prompt para el siguiente chat principal de Codex

> Continúa ProyectoFinal_GameDev como agente principal. Comprueba Git antes de editar. Lee AGENTS.md, Docs/STATE.md, el hito activo de Docs/CHECKLISTS.md y Docs/CHAT_HANDOFF.md. Aplica Caveman. Lee también Docs/RECENT_WORK.md para ver cómo se implementaron y validaron los cambios recientes. Consulta el GDD y las pruebas pertinentes a mi siguiente encargo. El alcance del MVP ya fue aceptado. MainMenu abre «Abrir paso» y el estado de pruebas está en los enlaces del traspaso. Usa Coplay para Unity y las guías Blender para assets. Valida habitualmente en Play Mode y deja documentación y commit de tus cambios. Si hace falta delegar, prepara un encargo acotado con modelo, rutas, aceptación y pruebas.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
