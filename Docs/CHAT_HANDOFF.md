# Continuación en chats nuevos y reparto de agentes

Actualización vigente 2026-11-05: el autor autorizó continuar la implementación y correcciones. Leer primero STATE, MVP_RESUME y Tests/MVP-FIX-01; no reiniciar entrevista de alcance ni seguir la pausa histórica. Probar en Play Mode habitualmente; no generar builds en cada prueba. Los prompts anteriores de preparación conservan contexto histórico, no bloquean trabajo ya autorizado.


Continuación actual: **pausa explícita del autor para apagar el equipo**. Leer Docs/MVP_RESUME.md y STATE antes de tocar nada. Prototipo Single implementado y comprobado parcialmente en editor; faltan build/dos clientes/revisión humana, reinicios y QA. No reenviar encargos MVP-02B/02C/09A: ya entregados e integrados. No continuar automáticamente durante pausa.

Actualizado: 2026-11-02. Abrir la raíz ProyectoFinal_GameDev en el agente; Unity abre Game/. No hace falta arrastrar toda la conversación ni leer todos los archivos del repositorio para cada tarea: empezar por reglas/estado y ampliar solo lo pertinente. Los documentos y commits son la memoria compartida; la configuración local de cuentas no viaja por Git.

## Reparto actualizado, 2026-11-03

Ver AGENT_EFFICIENCY.md: Codex retoma modelado y MCP; Antigravity Gemini 3.8 Flash High para encargos pequeños sin editores, Sonnet 5.5 para análisis difícil corto; OpenCode DeepSeek High para primer módulo puro de código. No usar Argon ni Max automáticamente. MVP-02B/02C ya entregados, no reenviarlos. Cada futuro prompt especifica modelo/nivel y aceptación mínima; aplicar AGENTS regla 16.

## Responsabilidades aceptadas por el autor

OpenCode se incorpora como apoyo para encargos pequeños con esta misma plantilla y límites; preparación y límites en [AGENT_EFFICIENCY.md](AGENT_EFFICIENCY.md). Su MCP `unityMCP` ya se comprobó en lectura contra Game (Tests/OPENCODE-01.md), pero un primer encargo real y la calidad de una implementación siguen sin verificar.

- Codex: agente principal para decisiones técnicas, requisitos, dependencias, integración, networking, depuración compleja y revisión final. El autor aprueba diseño y prueba jugabilidad.
- Antigravity: tareas acotadas que Codex y el autor delimiten: inventarios de assets/licencias, revisión documental, datos/configuración o módulos pequeños con contratos ya acordados. No limitarlo a documentación por regla: puede implementar tareas técnicas con alcance y validación claros.
- Reducir consumo de tokens evitando que ambos agentes investiguen lo mismo o reconstruyan el proyecto entero. Usar entregas concretas, resultados breves y evidencias; no omitir validación para ahorrar tokens.
- Un solo controlador de Unity por instancia. Mientras Codex importa o prueba Fusion, Antigravity no modifica escenas, prefabs, paquetes ni ProjectSettings en ese checkout. Sin tareas delimitadas no hay permiso automático para lanzar agentes o editar en paralelo.

Para trabajo paralelo usar ramas/checkouts separados, archivos sin solapamiento, contratos definidos e integrador. Para trabajo secuencial en la misma raíz, transferir control explícitamente tras guardar, validar y registrar commit/pendientes. No pedir a ambos que actualicen simultáneamente STATE.md.

## Prompt para el siguiente chat principal de Codex

> Continúa ProyectoFinal_GameDev como agente principal. Lee AGENTS.md, Docs/STATE.md, el hito activo de Docs/CHECKLISTS.md y Docs/CHAT_HANDOFF.md. Comprueba Git antes de editar. Consulta Docs/PRE_MVP_REVIEW.md y solo las secciones pertinentes de Docs/GDD.md. Revisa la evidencia actual de instalación Fusion en Docs/Tests/NET-01A.md: no asumas pruebas pendientes como aprobadas. El objetivo deseado es presentar el MVP el martes 3 de noviembre de 2026; primero cerremos conmigo qué entra y qué queda fuera, sin retirar requisitos del juego completo silenciosamente. Después convierte el alcance aceptado en tareas detalladas con dependencias exclusivamente hacia tareas anteriores, aceptación, archivos, responsable y pruebas. Propón tareas pequeñas para Antigravity con contratos claros; yo transmitiré sus encargos. No implementes todo el GDD ni releas el repositorio completo por rutina. Usa automáticamente las skills pertinentes y Coplay como puente. Confirma quién controla Unity, valida, documenta y haz commit de cada tarea propia. No uses emojis.

La referencia NET-01A.md debe leerse por su estado final real, incluido cualquier bloqueo de acceso o prueba de red. No repetir instalación si el SDK ya está importado y comprobado.

## Plantilla de encargo para Antigravity

> Trabaja en ProyectoFinal_GameDev como agente de apoyo. Lee AGENTS.md, Docs/STATE.md y Docs/CHAT_HANDOFF.md; consulta únicamente las fuentes necesarias para la tarea. Comprueba Git y no sobrescribas cambios ajenos. Tarea: [ID y objetivo]. Dependencias ya validadas: [IDs/commits]. Puedes modificar: [rutas exactas]. Contrato de entrada/salida: [datos o interfaz acordada]. No modificar: [rutas que controla Codex]. Unity está controlado por [agente]; no lo uses si no se te transfiere expresamente. Entrega: [archivos y aceptación]. Ejecuta [pruebas concretas] y distingue comprobado de pendiente. Usa las skills pertinentes automáticamente. Revisa tu diff y haz commit solo de tu tarea; comunica commit, archivos, pruebas y bloqueos para integración. No amplíes alcance ni uses emojis.

Sustituir los corchetes antes de asignar trabajo. Una plantilla sin alcance/rutas/aceptación no es una tarea lista para ejecutar. El autor puede copiar el prompt al otro agente; no es necesario que los chats puedan enviarse mensajes directamente.

## Primera conversación del MVP

Cerrar, en este orden, la ruta de primera misión, personaje/enemigo inicial, referencia visual realizable y funciones demostrables en la revisión. Usar propuesta de PRE_MVP_REVIEW.md como base, no como decisión ya aceptada. Registrar exclusiones temporales del MVP por separado de los requisitos confirmados de la entrega final. La sesión debe terminar con un alcance que permita implementar y probar, no con otra lista ilimitada de sistemas.
