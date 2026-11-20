# Continuación en chats nuevos y reparto de agentes

Actualizado el 2026-11-19. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity 6000.5.6f1. Git y estos documentos permiten retomar el trabajo sin copiar el chat anterior.

## Punto de partida

El estado más reciente se registra en [STATE](STATE.md). Bombero tiene modelo y hacha jugables en `task/firefighter`, con prueba individual y de dos clientes. El trabajo del Fusilero se gestiona en paralelo. Consultar [CLASS-FIREFIGHTER-01](Tasks/CLASS-FIREFIGHTER-01.md) y [ART-FF-01](Tests/ART-FF-01.md) antes de integrar los cambios compartidos.

- El siguiente encargo es definir con el autor las dos plazas restantes y las habilidades de los cuatro personajes. Los niveles se compran en orden con monedas del personaje. La propuesta de cuatro niveles para Granadero está en [CLASS-PROGRESSION-01](Tasks/CLASS-PROGRESSION-01.md).
- Granadero (`Combatant = 0`) y Ugeer/Médico (`Medic = 1`) tienen modelos propios. Técnica y Explorador son plazas provisionales con maniquí gris. Revisar las correcciones de silueta, cuello y agarres antes de crear más personajes. [ART-UG-03](Tests/ART-UG-03.md) · [ART-GR-01](Tests/ART-GR-01.md) · [ART-GR-02](Tests/ART-GR-02.md).
- La portada abre Clases y mejoras, campaña individual o cooperativa. La elección individual se guarda. La sala admite de uno a cuatro jugadores, clase exclusiva y estado listo. El prototipo individual paga 100 créditos por éxito y ofrece «Reserva de emergencia» de Médico. [UI-CLASS-01](Tests/UI-CLASS-01.md) · [NET-02A](Tests/NET-02A.md).
- «Abrir paso» sigue jugable y conserva su aceptación propia en H1. Faltan la partida jugada completa, duración de 10–15 minutos, rendimiento con horda y recorrido cooperativo desde ambas perspectivas. [MVP_RESUME](MVP_RESUME.md) · [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md) · [POLISH-NEXT](Tasks/POLISH-NEXT.md).
- Para nuevas escenas y secuencias, consultar [Revisión de producción](PRODUCTION_REVIEW.md) y [Cinemáticas](CINEMATICS.md). Incluyen los problemas señalados por el autor y sus pruebas.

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

> Retoma ProyectoFinal_GameDev desde la raíz del repositorio. Antes de editar, ejecuta `git status` y revisa los commits recientes. Lee `AGENTS.md` y aplica Caveman. Ponte al día con `Docs/STATE.md`, `Docs/CHAT_HANDOFF.md`, `Docs/RECENT_WORK.md`, el hito activo y CLASS-01A en `Docs/CHECKLISTS.md`, las secciones 6.2 y 8 de `Docs/GDD.md` y `Docs/Tasks/CLASS-PROGRESSION-01.md`. Si no tienes acceso a la raíz, pídeme estos archivos.
>
> Mi próximo objetivo es definir contigo las dos clases que faltan y las habilidades de los cuatro personajes. Granadero y Ugeer/Médico ya son jugables. Técnica y Explorador son plazas provisionales. Ya tengo ideas para el elenco, así que empecemos por recogerlas y acordar los efectos antes de implementar. Cada personaje gana y gasta solo sus propias monedas. Los niveles se compran en orden y difícil debe pagar más que normal.
>
> Mi borrador para Granadero tiene cuatro niveles. Nivel 1, una granada por partida o nivel. Nivel 2, dos. Nivel 3, recuperar una aproximadamente cada dos minutos, hasta tres. El cuarto efecto, la recarga inicial y las reglas de reintento quedan abiertos. Toma los números como provisionales. Revisa el prototipo actual y los registros ART-UG-03 y ART-GR-01/02 antes de proponer cambios. Cerremos el diseño y registremos las decisiones. Si después te encargo implementarlo, sigue `Docs/WORKFLOW.md` y deja constancia de lo probado y lo pendiente.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Referencia histórica de la primera conversación del MVP

La propuesta inicial quedó en PRE_MVP_REVIEW.md. El alcance acordado y sus contratos están en MVP_PLAN.md, MVP_RESUME.md y el GDD. Consultarlos para recuperar decisiones de diseño que sigan vigentes.
