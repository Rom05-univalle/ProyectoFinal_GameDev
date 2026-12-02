# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-12-02 (`067ce6f`). Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`) + Blender `5.2.3 LTS`. Git y el vault de Obsidian (`Docs/`) permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`CHAR-POLISH-01`), los **tres primeros niveles jugables encadenados** (`Mission01` «Abrir paso», `Mission02` «Avenida cortada», `Mission03` «Línea subterránea»), las mejoras cooperativas (`COOP-FEEDBACK-01/02`), la recarga automática, la estabilización de sprint en escaleras/pendientes (`MISSION03-03`) y el blindaje global anti-pantalla negra en cámara Opción A (`CAMERA-WALL-GUARD-01`) están integrados y validados en Play Mode en `main` (`067ce6f`).

- **Elenco congelado (`CHAR-POLISH-01`):** no modificar mallas/rigs de los 4 operadores jugables, `Player.prefab` ni `WeaponGrip.cs` salvo bug crítico. Para cambios futuros seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md).
- **Campaña jugable actual (capítulos 1–3):**
  - `Mission01.unity` («Abrir paso» — complejo industrial bajo tormenta, `Hero_InsertionHeli`, `IndustrialProps_Kit`, `VP_Industrial`).
  - `Mission02.unity` («Avenida cortada» — calles de la ciudad, `CityStreets_Kit`, `VP_City`, cierre en la persiana `METRO · LÍNEA NORTE`).
  - `Mission03.unity` («Línea subterránea» — vestíbulo, subestación y andén con tren héroe animado, `SubwayMetro_Kit`, `VP_Subway`, `17` muros sellados, escaleras calibradas).
  - Continuación directa `Mission01 -> Mission02 -> Mission03` manteniendo la sesión Photon viva, más selector de misión/dificultad en `MainMenu` y `LobbyRoom`.
- **Siguiente prioridad activa — Nivel 4 (`Mission04`):** diseñar con el autor (usando el borrador [MISSION04-PLAN](Tasks/MISSION04-PLAN.md)) y construir el **cuarto capítulo** continuando diegéticamente desde la salida del tren subterráneo de `Mission03` rumbo al Laboratorio lejano, reutilizando la arquitectura multimisión (`MissionCatalog`, `MissionDirector`, `CinematicPresenter`, `SessionPresenter`, `EnvironmentWearLit.shader`, `ShoulderCamera` blindada y `PlayerMotor` estabilizado).
- **Pendientes globales de validación humana / red:** partida completa jugada por el autor en los capítulos existentes, prueba cooperativa real en `2+` clientes sobre Photon Cloud tras `COOP-FEEDBACK-02` / `Mission03`, y build Windows x64 cuando el autor lo autorice. [MVP_RESUME](MVP_RESUME.md) · [MISSION03-01](Tests/MISSION03-01.md).
- Para nuevas escenas, secuencias, cámaras y colisiones, aplicar las lecciones permanentes de [Revisión de producción](PRODUCTION_REVIEW.md) y [Cinemáticas](CINEMATICS.md).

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

> Retoma `ProyectoFinal_GameDev` en Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`) y Blender `5.2.3 LTS` desde la raíz del repositorio (`c:\Universidad\ProyectoFinal_GameDev`). Lee `AGENTS.md` (Reglas 1–17; usar Caveman y cero emojis), `Docs/STATE.md`, `Docs/DECISIONS.md`, `Docs/PRODUCTION_REVIEW.md`, `Docs/CINEMATICS.md`, `Docs/Tasks/MISSION04-PLAN.md` y `Game/Assets/_Project/Missions/Scripts/MissionCatalog.cs`. Comprueba `git status` y `git log -n 5 --oneline` (parte limpio desde `067ce6f` o el último commit documental) y verifica que Coplay MCP (`unityMCP`) y Blender MCP estén conectados.
>
> **Objetivo: Diseñar (confirmando las decisiones abiertas con el autor en 1 ronda breve) y construir la primera versión completa y jugable del Nivel 4 (`Mission04.unity`),** continuando diegéticamente desde la salida del tren subterráneo de `Mission03` rumbo al Laboratorio lejano. Reutiliza `MissionDirector.cs`, `GameSession.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `EnvironmentWearLit.shader`, `ShoulderCamera.cs` (Opción A ya blindada) y `PlayerMotor.cs` sin modificar personajes jugables, `Player.prefab`, `WeaponGrip.cs` ni el SDK de Photon. Produce kit modular propio en Blender 5.2.3 LTS (`qa_check.py --profile game` `0` errores, modelos no cúbicos, texturas PBR `2048 px` con UV triplanar), monta `Mission04.unity` en trazado L/S con colisionadores al ras de cada pared visual, escaleras/rampas calibradas, `NavMesh`, `Intro`/`Outro` Cinemachine, integración en `EditorBuildSettings`/`MissionCatalog`/`MainMenu`/`LobbyRoom`/`MissionLoading` y continuación directa `Mission03 -> Mission04`. Valida en Play Mode real (incluyendo sprint subida/bajada en rampas y giros `360°` en muros/esquinas) y deja commits limpios y docs actualizadas.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
