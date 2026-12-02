# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-12-02. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`) + Blender `5.2.3 LTS`. Git y el vault de Obsidian (`Docs/`) permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`CHAR-POLISH-01`), los **cuatro capítulos jugables encadenados** (`Mission01` «Abrir paso», `Mission02` «Avenida cortada», `Mission03` «Línea subterránea» y `Mission04` «Viaducto roto»), las mejoras cooperativas (`COOP-FEEDBACK-01/02`), la recarga automática, la estabilización de sprint en escaleras/pendientes (`MISSION03-03`) y el blindaje global anti-pantalla negra en cámara Opción A (`CAMERA-WALL-GUARD-01`) están integrados y validados en Play Mode en `main`.

- **Elenco congelado (`CHAR-POLISH-01`):** no modificar mallas/rigs de los 4 operadores jugables, `Player.prefab` ni `WeaponGrip.cs` salvo bug crítico. Para cambios futuros seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md).
- **Campaña jugable actual (capítulos 1–4):**
  - `Mission01.unity` («Abrir paso» — complejo industrial bajo tormenta, `Hero_InsertionHeli`, `IndustrialProps_Kit`, `VP_Industrial`).
  - `Mission02.unity` («Avenida cortada» — calles de la ciudad, `CityStreets_Kit`, `VP_City`, cierre en la persiana `METRO · LÍNEA NORTE`).
  - `Mission03.unity` («Línea subterránea» — vestíbulo, subestación y andén con tren héroe animado, `SubwayMetro_Kit`, `VP_Subway`, `17` muros sellados, escaleras calibradas).
  - `Mission04.unity` («Viaducto roto» — tren emergiendo del túnel norte al amanecer neblinoso con llovizna ocluida, `ViaductLab_Kit`, `VP_Mission04`, Torre de Señalización de 2 plantas `+3.60 m`, puente basculante `26 m` con `ViaductSequence.cs` hacia la Esclusa Blindada exterior del Laboratorio).
  - Continuación directa `Mission01 -> Mission02 -> Mission03 -> Mission04` manteniendo la sesión Photon viva, más selector de misión/dificultad en `MainMenu` y `LobbyRoom`.
- **Siguiente paso tras prueba humana de `Mission04`:** recoger feedback jugable del autor, validar cooperativo en `2+` clientes sobre Photon Cloud y, cuando el autor apruebe, planificar y construir **`Mission05`** (interior del Laboratorio continuando desde la compuerta blindada interior de la esclusa de `Mission04`) o generar build Windows x64. [MISSION04-01](Tests/MISSION04-01.md) · [MVP_RESUME](MVP_RESUME.md).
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

> Retoma `ProyectoFinal_GameDev` en Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`) y Blender `5.2.3 LTS` desde la raíz del repositorio (`c:\Universidad\ProyectoFinal_GameDev`). Lee `AGENTS.md` (Reglas 1–17; usar Caveman y cero emojis), `Docs/STATE.md`, `Docs/DECISIONS.md`, `Docs/PRODUCTION_REVIEW.md`, `Docs/CINEMATICS.md`, `Docs/Tests/MISSION04-01.md` y `Game/Assets/_Project/Missions/Scripts/MissionCatalog.cs`. Comprueba `git status` y `git log -n 5 --oneline` y verifica que Coplay MCP (`unityMCP`) y Blender MCP estén conectados.
>
> **Estado de partida:** `Mission01` («Abrir paso»), `Mission02` («Avenida cortada»), `Mission03` («Línea subterránea») y `Mission04` («Viaducto roto») están jugables y validados en Play Mode con continuación directa `Mission01 -> Mission02 -> Mission03 -> Mission04`. Siguiente bloque a decidir con el autor: aplicar feedback del playtest humano de `Mission04`, ejecutar validación cooperativa en `2+` clientes sobre Photon Cloud o diseñar y producir **`Mission05`** (interior del Laboratorio partiendo desde la compuerta blindada interior de la esclusa de `Mission04`), sin modificar personajes jugables, `Player.prefab`, `WeaponGrip.cs` ni el SDK de Photon.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
