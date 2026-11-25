# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-25. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity 6000.5.6f1. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) y su estabilización de cabeza en carrera (`CHAR-POLISH-01`) están cerrados y subidos a `main` para esta etapa.

- **Elenco cerrado (`CHAR-POLISH-01`, 2026-11-25):** `WeaponGrip.StabilizeHead` validado en los 4 operadores y todas las armas (`yawSwing 0.95°–1.44°` a `5.40 m/s`); Médico (`v4`) y Granadero (`v3`) horneados a 2048 px (`0` errores QA, `51` huesos + `Chest`, `0` huesos nulos en `Player.prefab`) y aprobados para congelar en esta etapa. No reabrir modelos de personajes salvo bugs críticos; para cualquier cambio futuro seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md). [Evidencia](Tests/CHAR-POLISH-01.md).
- **Siguiente prioridad activa (`CAMPAIGN-ENV-01`):** integrar la mejora visual/atmosférica en `Mission01` (aplicar `EnvironmentWearLit.shader`, `VP_Industrial.asset`, lluvia ligera, `Hero_InsertionHeli` + `IndustrialProps_Kit`, nueva intro y **retirar el arco con luz verde sin sentido del final de Nivel 1**), implementar la base multimisión (`MissionCatalog`, `MissionLaunch`, `FrontEnd`, `LobbyRoom`, director y `CinematicPresenter` reutilizables) y construir **Nivel 2 (`Mission02` · «Avenida cortada»)** jugable con lluvia, shaders y una biblioteca reutilizable de assets FBX/texturas propios creados en Blender (autos, edificios, calzada/aceras/cemento, mobiliario urbano y boca de metro) cuidando FPS estables con 10 infectados. [Plan maestro](Tasks/CAMPAIGN-ENV-01.md).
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

> Retoma ProyectoFinal_GameDev en Unity 6000.5.6f1 (URP 17.5.0, Photon Fusion 2.1.3) y Blender 5.2.3 LTS desde la raíz del repositorio. Lee AGENTS.md, Docs/STATE.md, Docs/DECISIONS.md, Docs/Tasks/CAMPAIGN-ENV-01.md y Docs/PRODUCTION_REVIEW.md. Comprueba git status y git log -n 5 --oneline antes de editar. CHAR-POLISH-01 ya está cerrado; no reabras modelos de personajes.
>
> Ejecuta CAMPAIGN-ENV-01 por incrementos comprobables hasta dejar Nivel 1 mejorado y Nivel 2 («Avenida cortada», ciudad) completamente jugable: (1) integra EnvironmentWearLit.shader, VP_Industrial, lluvia ligera, Hero_InsertionHeli + IndustrialProps_Kit, nueva intro y retira el arco con luz verde sin sentido del final de Mission01; (2) implementa base multimisión limpia (MissionCatalog, MissionLaunch, FrontEnd, LobbyRoom, director y CinematicPresenter parametrizados); (3) construye en Blender una biblioteca modular reutilizable de FBX y texturas PBR propias (autos/vehículos, edificios/fachadas, calles/cemento, mobiliario urbano y boca del metro) con QA 0 errores y monta Mission02.unity jugable con lluvia, cierres físicos + colliders >= 4.5 m, NavMesh y FPS estables con 10 infectados. Valida cada hito en Play Mode y haz commit limpio con documentación actualizada.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
