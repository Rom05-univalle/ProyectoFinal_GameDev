# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-24. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity 6000.5.6f1. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) ya están integrados y jugables en `main` bajo el mismo estándar visual y técnico.

- **Elenco y arte actual en `main`:** `Granadero` (`ART-GR-03`), `Médico/Ugeer` (`ART-UG-06`, remodelado integral desde cero en `8316549` con primera valoración visual positiva del autor), `Fusilero` (`ART-RF-02`) y `Bombero` (`ART-FF-03`) están todos unificados con escultura anatómica, botas con tacos/cordones, pesos 360° en cintura, seis mapas PBR `2048 × 2048` y rig `+Z` (`bindHeadYawCorrection = 0`) desempaquetado en `Player.prefab`. `Granadero` cuenta además con 4 niveles de granada lanzable (`GR-ABILITY-01`). Para crear o actualizar cualquier personaje, seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md).
- **Trabajo en curso.** Revisar la integración de la estabilización de cabeza y de los modelos actualizados de Médico y Granadero antes de continuar con los escenarios. [CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md).
- Las cuatro clases tienen cuatro niveles y los mismos precios. Una victoria otorga 200 puntos en ambas dificultades. La interfaz incluye retratos e insignias propios y opciones de audio y cámara. [Progresión](Tests/CLASS-PROGRESSION-02.md) · [Revisión gráfica](Tests/UI-CLASES-03.md).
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

> Retoma el proyecto desde la raíz. Lee AGENTS.md, Docs/STATE.md y Docs/Tasks/CHAR-POLISH-01.md. Comprueba git status y los commits recientes antes de tocar archivos compartidos. H1 sigue activo para la aceptación jugada.
>
> Continúa según el estado de los cambios locales de WeaponGrip, Médico y Granadero. Comprueba qué se integró en Player.prefab y qué pruebas corresponden a esas versiones. La progresión y el rediseño de Clases y Opciones ya están integrados.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
