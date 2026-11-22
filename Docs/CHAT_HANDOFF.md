# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-22. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity 6000.5.6f1. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) ya están integrados y jugables en `main`.

- **Elenco y arte actual en `main`:** `Bombero` (`ART-FF-03`), `Médico/Ugeer` (`ART-UG-04`/`ART-UG-05`) y `Fusilero` (`ART-RF-02`) están renovados con escultura, botas con tacos/cordones, pesos 360° en cintura, PBR `2048 × 2048` y rig `+Z` (`bindHeadYawCorrection = 0`) desempaquetado en `Player.prefab`. `Granadero` (`ART-GR-01`/`ART-GR-02`) usa rig `-Z` (`180`) y ya cuenta con 4 niveles de granada lanzable (`GR-ABILITY-01`). Para crear o actualizar cualquier personaje, seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md).
- **Siguiente encargo de clases y progresión:** cerrar con el autor las habilidades y mejoras de `Médico`, `Fusilero` y `Bombero` (los niveles se compran en orden con monedas del personaje; el ciclo actual paga 150 monedas en normal y 225 en difícil), decidir si se renueva escultura/botas/`+Z` de `Granadero` y recoger aceptación jugable. [CLASS-PROGRESSION-01](Tasks/CLASS-PROGRESSION-01.md) · [GR-ABILITY-01](Tests/GR-ABILITY-01.md).
- La portada abre Clases y mejoras, campaña individual o cooperativa. La elección individual se guarda. La sala admite de uno a cuatro jugadores, clase exclusiva y estado listo. Médico conserva «Reserva de emergencia» y Granadero ofrece cuatro niveles comprables de granada (`Q`). [UI-CLASS-01](Tests/UI-CLASS-01.md) · [NET-02A](Tests/NET-02A.md).
- «Abrir paso» sigue jugable y conserva su aceptación propia en H1. Faltan la partida jugada completa, duración de 10–15 minutos, rendimiento con horda y recorrido cooperativo desde ambas perspectivas. [MVP_RESUME](MVP_RESUME.md) · [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md) · [POLISH-NEXT](Tasks/POLISH-NEXT.md).
- Para nuevas escenas, secuencias y regresiones de producción, consultar [Revisión de producción](PRODUCTION_REVIEW.md) y [Cinemáticas](CINEMATICS.md).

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

## Mensaje para un chat nuevo

> Retoma ProyectoFinal_GameDev desde la raíz del repositorio. Antes de editar, ejecuta `git status` y revisa los commits recientes. Lee `AGENTS.md` y aplica Caveman. Ponte al día con `Docs/STATE.md`, `Docs/CHAT_HANDOFF.md`, `Docs/RECENT_WORK.md`, el hito activo y `CLASS-01A` en `Docs/CHECKLISTS.md`, `Docs/CHARACTER_PIPELINE.md`, las secciones 6.2 y 8 de `Docs/GDD.md` y `Docs/Tasks/CLASS-PROGRESSION-01.md`. Si no tienes acceso a la raíz, pídeme estos archivos.
>
> Los cuatro personajes (`Granadero`, `Médico/Ugeer`, `Fusilero`, `Bombero`) ya son jugables en `main`: `Bombero` (`ART-FF-03`), `Médico` (`ART-UG-04`/`ART-UG-05`) y `Fusilero` (`ART-RF-02`) están bajo el estándar PBR 2048 px + botas + rig `+Z`, y `Granadero` ya tiene sus 4 niveles de granada (`GR-ABILITY-01`, pagos 150 normal / 225 difícil). Mi próximo objetivo es [elegir: cerrar habilidades de Médico/Fusilero/Bombero | renovar arte/botas/`+Z` de Granadero | validar «Abrir paso» completo en individual y cooperativo]. Sigue `Docs/WORKFLOW.md` y deja constancia de lo probado y lo pendiente.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
