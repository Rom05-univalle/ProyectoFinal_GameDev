# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-23. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity 6000.5.6f1. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Los cuatro personajes (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) ya están integrados y jugables en `main` bajo el mismo estándar visual y técnico.

- **Elenco y arte actual en `main`:** `Granadero` (`ART-GR-03`), `Médico/Ugeer` (`ART-UG-06`, remodelado integral desde cero en `8316549` con primera valoración visual positiva del autor), `Fusilero` (`ART-RF-02`) y `Bombero` (`ART-FF-03`) están todos unificados con escultura anatómica, botas con tacos/cordones, pesos 360° en cintura, seis mapas PBR `2048 × 2048` y rig `+Z` (`bindHeadYawCorrection = 0`) desempaquetado en `Player.prefab`. `Granadero` cuenta además con 4 niveles de granada lanzable (`GR-ABILITY-01`). Para crear o actualizar cualquier personaje, seguir [CHARACTER_PIPELINE](CHARACTER_PIPELINE.md).
- **Siguiente encargo prioritario (árboles de habilidades y rediseño UI WWZ):** completar los árboles de habilidades de las cuatro clases (`Granadero`, `Médico`, `Fusilero`, `Bombero`), fijar precios definitivos y economía de monedas por clase, y hacer una remodelación visual/funcional de Clases y mejoras, menú y opciones tomando como referencia los nodos circulares con icono de World War Z ([REF-09](References/Visual/REF-09-wwz-clases.png), [REF-11](References/Visual/REF-11-wwz-compra-perks.png), [REF-08](References/Visual/REF-08-wwz-opciones.png), [REF-06..REF-13](References/Visual/README.md)), creando iconos propios coherentes con la paleta del proyecto. [CLASS-PROGRESSION-01](Tasks/CLASS-PROGRESSION-01.md) · [GR-ABILITY-01](Tests/GR-ABILITY-01.md).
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

> Retoma ProyectoFinal_GameDev desde la raíz del repositorio. Antes de editar, ejecuta `git status` y revisa los commits recientes (`git pull --ff-only`). Lee `AGENTS.md` y aplica Caveman. Ponte al día con `Docs/STATE.md`, `Docs/CHAT_HANDOFF.md`, `Docs/RECENT_WORK.md`, el hito activo (`H3`/`CLASS-01A`/`UI-01A`) en `Docs/CHECKLISTS.md`, las secciones 6.2, 8 y 11 de `Docs/GDD.md`, `Docs/Tasks/CLASS-PROGRESSION-01.md`, `Docs/Tasks/CLASS-RIFLEMAN-DRAFT.md`, `Docs/Tasks/CLASS-FIREFIGHTER-01.md` y las capturas de referencia en `Docs/References/Visual/` (`REF-09-wwz-clases.png`, `REF-11-wwz-compra-perks.png`, `REF-08-wwz-opciones.png`, `REF-06..REF-13`).
>
> Los cuatro personajes (`Granadero` `ART-GR-03`, `Médico/Ugeer` `ART-UG-06`, `Fusilero` `ART-RF-02`, `Bombero` `ART-FF-03`) ya son jugables en `main` bajo el estándar PBR 2048 px + botas esculpidas + rig `+Z`, con `Granadero` en 4 niveles de granada (`GR-ABILITY-01`, pagos provisionales 150 normal / 225 difícil) y Médico con «Reserva de emergencia». Mi próximo objetivo es completar los árboles de habilidades de las cuatro clases, fijar precios definitivos y monedas por clase, y hacer una remodelación importante de la UI de Clases/Mejoras, menú y opciones inspirada en los nodos circulares con icono de World War Z (usando iconos propios). Sigue `Docs/WORKFLOW.md`, acuerda diseño/precios antes de tocar escenas y deja constancia de lo probado y lo pendiente.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
