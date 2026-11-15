# Próximos incrementos de Línea de Ruptura

## Punto de partida

Base jugable auditada en `541fc0a`. «Abrir paso» tiene ruta completa desde MainMenu, checkpoints, dificultad, combate, presión adaptativa, evacuación sellada y resultados. El entorno incluye portones señalizados, vegetación, fogonazo y 29 entradas fúngicas. Las pruebas dirigidas cubren escenarios individuales y casos concretos con dos jugadores. El recorrido completo, la medición de FPS con horda y la validación cooperativa desde ambos equipos siguen abiertos. [Estado](../STATE.md) · [ENV-04](../Tests/ENV-04.md) · [ENV-05](../Tests/ENV-05.md).

## Orden propuesto

| Prioridad | Trabajo pendiente | Aceptación propuesta |
| --- | --- | --- |
| 1. Validar «Abrir paso» | Una partida individual completa y una con dos jugadores en la misma revisión. Probar éxito, fracaso, checkpoint normal, reinicio difícil y retorno a menú. Medir duración, FPS y enemigos activos, especialmente en patio. | Registrar revisión, equipos, perspectiva de ambos jugadores, tiempos por etapa, incidencias y capturas. Contrastar la duración con la meta de 10–15 minutos. Corregir primero bloqueos, desincronización y regresiones reproducibles. |
| 2. Cerrar el ciclo de progresión | Definir XP o recompensa, a quién se asigna, qué persiste y qué concede la primera mejora. Acordar una especialidad inicial y decidir cuándo ampliar clases y perks. | Completar misión, recibir una recompensa una sola vez, desbloquear o comprar una mejora con efecto comprobable, cerrar y abrir el juego y ver que se conserva. Probar el resultado cooperativo con ambas perspectivas. |
| 3. Completar presentación y cooperación | Participantes y listos en sala, opciones de audio y controles prioritarias, lectura en HUD, mezcla, sincronía de pisadas y acabado del jugador e infectados. Decidir si incluir sangre ligada a impactos. Reanimación queda pendiente de diseño y prueba. | Priorizar según lo observado en la partida completa. Verificar cada ajuste en su contexto, con 720p/1080p y acceso desde los menús existentes donde corresponda. [Revisión de producción](../PRODUCTION_REVIEW.md). |
| 4. Ampliar campaña | Definir el enlace desde el corredor seguro al nivel 2, un objetivo distinto y qué arma o enemigo añadir por su función. Acordar el alcance con el calendario y la rúbrica. | Preparar una ficha de misión, reutilizar el flujo de selección y comprobar el nuevo recorrido con aceptación propia. [GDD](../GDD.md) · [Checklists](../CHECKLISTS.md). |
| 5. Preparar entrega | Empaquetar una build de la revisión validada, revisar créditos y probar instalación, desconexión, salida del host y nueva sala. | Completar la matriz de H6 en la build de entrega, con hardware y requisitos documentados. |

El orden es una propuesta de trabajo. Las decisiones sobre recompensas, perks, sangre y alcance del segundo nivel quedan abiertas.

## Preguntas para el autor

1. Tras jugar «Abrir paso» completo, ¿qué defecto impide presentar la misión y qué ajuste puede esperar?
2. ¿La experiencia pertenece al perfil, a cada clase o a ambos? ¿Qué aporta completar una misión y qué se conserva si el equipo cae?
3. ¿Los perks se desbloquean automáticamente con XP, se compran o combinan ambos pasos? ¿Cuántas clases y perks bastan para probar el sistema?
4. ¿Qué opciones y funciones de sala son necesarias para la próxima prueba con dos jugadores?
5. ¿Qué sucede al salir por el corredor seguro y qué objetivo diferenciaría el nivel 2 de «Abrir paso»?

## Referencia

Saber documenta campaña por episodios y capítulos, selección de mapas y personajes, y perks de clase. Sirve como referencia de separación de pantallas y progresión. El orden exacto de pantallas y los requisitos de desbloqueo para este proyecto quedan por decidir. [Selección](https://support.saber.games/hc/en/world-war-z-aftermath/articles/october-5-2026-patch-notes-75) · [Progresión](https://support.saber.games/hc/en/world-war-z-aftermath/articles/world-war-z-aftermath-faq-1)

## Prompt para otro chat

> Continúa ProyectoFinal_GameDev como agente principal y usa Caveman. Comprueba Git y lee AGENTS.md, Docs/STATE.md, Docs/CHAT_HANDOFF.md, Docs/Tasks/POLISH-NEXT.md y el GDD. Usa las preguntas de POLISH-NEXT para entrevistarme de una en una. Señala los tradeoffs y confirma conmigo el siguiente incremento y su criterio de aceptación antes de implementar. Mantén Abrir paso jugable desde MainMenu. Separa el pulido de Mission01, la progresión de clases/XP/perks y el contenido nuevo. Para el incremento acordado usa las skills del proyecto y Coplay, valida en Play Mode y deja pruebas, documentación y commit.
