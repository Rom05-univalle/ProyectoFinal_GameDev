# Próximos incrementos de Línea de Ruptura

## Pendientes confirmados

- Probar detalles de sangre ligados a un impacto confirmado en jugador e infectados. Decidir intensidad, duración y lectura sobre telas o piel en planos de combate. ENV-04 deja este acabado pendiente.
- Definir cómo el corredor seguro de «Abrir paso» conecta con la segunda misión. La salida sellada permite cerrar la persecución actual sin resolver todavía el siguiente capítulo.

Las letras flotantes y las líneas de guía ya fueron sustituidas por un marcador de HUD. El distrito industrial incluye cierres visibles, galería parcialmente abierta y contenedores de distintas formas y acabados. Queda la revisión del autor y una partida completa para ajustar el ritmo de infectados. [UI-OBJECTIVE-01](../Tests/UI-OBJECTIVE-01.md) · [ENV-02](../Tests/ENV-02.md).

- Mission01. Probar si alguien llega a compuerta, bombas y evacuación jugando por primera vez. Validar lectura bajo la nueva iluminación, bordes con salto y esquiva, y rendimiento de una horda en el patio.
- Progresión. Diseñar experiencia, clases y desbloqueo de perks. Definir qué persiste, quién autoriza el resultado cooperativo y cómo se evita entregar dos veces la recompensa. Ver GDD, PROG-01, CLASS-01 y SAVE-01.
- Contenido. Definir qué arma y nivel nuevos se producirán primero. Respetar el límite Tier 2 y usar el selector existente para mostrar contenido disponible.

## Preguntas para el autor

1. ¿Qué debe entrar en la próxima entrega jugable, pulido de Mission01 o una primera progresión persistente?
2. ¿La experiencia pertenece al perfil, a cada clase o a ambos? ¿Qué aporta completar una misión y qué se conserva si el equipo cae?
3. ¿Los perks se desbloquean automáticamente con XP, se compran o combinan ambos pasos? ¿Cuántas clases y perks bastan para probar el sistema?
4. ¿Qué reconocería un jugador para orientarse sin líneas pintadas? ¿Aceptas conservar algún rótulo industrial como parte del escenario?
5. ¿Qué arma aportaría un papel nuevo y qué objetivo diferenciaría el Nivel 2 de Abrir paso?

## Referencia

Saber documenta campaña por episodios y capítulos, selección de mapas y personajes, y perks de clase. Sirve como referencia de separación de pantallas y progresión. El orden exacto de pantallas y los requisitos de desbloqueo para este proyecto quedan por decidir. [Selección](https://support.saber.games/hc/en/world-war-z-aftermath/articles/october-5-2026-patch-notes-75) · [Progresión](https://support.saber.games/hc/en/world-war-z-aftermath/articles/world-war-z-aftermath-faq-1)

## Prompt para otro chat

> Continúa ProyectoFinal_GameDev como agente principal y usa Caveman. Comprueba Git y lee AGENTS.md, Docs/STATE.md, Docs/CHAT_HANDOFF.md, Docs/Tasks/POLISH-NEXT.md y el GDD. Usa las preguntas de POLISH-NEXT para entrevistarme de una en una. Señala los tradeoffs y confirma conmigo el siguiente incremento y su criterio de aceptación antes de implementar. Mantén Abrir paso jugable desde MainMenu. Separa el pulido de Mission01, la progresión de clases/XP/perks y el contenido nuevo. Para el incremento acordado usa las skills del proyecto y Coplay, valida en Play Mode y deja pruebas, documentación y commit.
