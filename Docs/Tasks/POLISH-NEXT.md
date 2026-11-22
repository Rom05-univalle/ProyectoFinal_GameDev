# Próximos incrementos de Línea de Ruptura

## Punto de partida

Actualizado el 2026-11-22. «Abrir paso» tiene ruta completa desde MainMenu, checkpoints, dificultad, combate, presión adaptativa, evacuación sellada y resultados. Los cuatro operadores (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) son jugables con arte propio en `main` (`Bombero` `ART-FF-03`, `Médico` `ART-UG-04`/`ART-UG-05` y `Fusilero` `ART-RF-02` renovados con escultura PBR 2048 px, botas y rig `+Z`; `Granadero` con cuatro niveles de granada en `GR-ABILITY-01`). El recorrido completo, la medición de FPS con horda y la validación cooperativa desde ambos equipos siguen abiertos. [Estado](../STATE.md) · [ENV-04](../Tests/ENV-04.md) · [ENV-05](../Tests/ENV-05.md).

## Orden propuesto

El elenco base de cuatro clases ya está integrado; el foco inmediato pasa a cerrar habilidades pendientes de Médico/Fusilero/Bombero, la eventual renovación de Granadero y la aceptación completa de «Abrir paso» en H1.

| Prioridad | Trabajo pendiente | Aceptación propuesta |
| --- | --- | --- |
| 1. Cerrar habilidades del elenco | Acordar e implementar los niveles comprables de Médico, Fusilero y Bombero (Granadero ya tiene 4 niveles en `GR-ABILITY-01`) y validar balance de recompensas. | Registrar el diseño acordado, los niveles y las reglas de uso, y comprobar compras/efectos en partida. [CLASS-PROGRESSION-01](CLASS-PROGRESSION-01.md). |
| 2. Validar «Abrir paso» | Una partida individual completa y una con dos jugadores en la misma revisión. Probar éxito, fracaso, checkpoint normal, reinicio difícil y retorno a menú. | Registrar revisión, equipos, ambas perspectivas, tiempos por etapa, FPS y enemigos activos en el patio. Contrastar la meta de 10–15 minutos. Priorizar bloqueos, desincronización y regresiones reproducibles. [MIS-AV-01-QA](../Tests/MIS-AV-01-QA.md). |
| 3. Aceptación y paridad de arte | Confirmar aceptación artística de Bombero, Médico y Fusilero renovados, y decidir si aplicar el mismo estándar PBR 2048 px + botas + `+Z` a Granadero. | Revisión jugada del autor en `Mission01` con todas las armas y poses. [CHARACTER_PIPELINE](../CHARACTER_PIPELINE.md). |
| 4. Completar presentación y cooperación | Opciones, HUD, mezcla, sincronía de pisadas y acabado del infectado. La sala ya muestra participantes, clases y estado listo. Quedan pruebas adicionales, entrada tardía y diseño de reanimación. | Priorizar según lo observado en la partida completa. Verificar cada ajuste en su contexto, con 720p/1080p cuando corresponda. [NET-02A](../Tests/NET-02A.md) · [Revisión de producción](../PRODUCTION_REVIEW.md). |
| 5. Ampliar campaña | Definir el enlace desde el corredor seguro al nivel 2 y un objetivo que cambie la forma de jugar. Acordar el alcance con el calendario y la rúbrica. | Preparar una ficha de misión, reutilizar el flujo de selección y comprobar el nuevo recorrido con aceptación propia. [GDD](../GDD.md) · [Checklists](../CHECKLISTS.md). |
| 6. Preparar entrega | Empaquetar una build de la revisión validada, revisar créditos y probar instalación, desconexión, salida del host y nueva sala. | Completar la matriz de H6 en la build de entrega, con hardware y requisitos documentados. |

El orden es una propuesta de trabajo. Las decisiones sobre recompensas definitivas, perks de Médico/Fusilero/Bombero, sangre y alcance del segundo nivel quedan abiertas.

## Preguntas para el autor

1. ¿Qué habilidades y niveles comprables definitivos llevarán Médico, Fusilero y Bombero, y qué ajustes de balance requiere Granadero (`GR-ABILITY-01`)?
2. ¿Se renueva también a Granadero con el estándar de escultura/botas/`+Z` antes de cerrar la fase de arte?
3. Tras jugar «Abrir paso» completo, ¿qué defecto impide presentar la misión y qué ajuste puede esperar?
4. ¿Qué opciones y funciones de sala son prioritarias tras la prueba con dos jugadores?
5. ¿Qué objetivo del nivel 2 cambia la forma de jugar al salir del corredor seguro?

## Referencia

Saber documenta campaña por episodios y capítulos, selección de mapas y personajes, y perks de clase. Sirve como referencia de separación de pantallas y progresión. El orden exacto de pantallas y los requisitos de desbloqueo para este proyecto quedan por decidir. [Selección](https://support.saber.games/hc/en/world-war-z-aftermath/articles/october-5-2026-patch-notes-75) · [Progresión](https://support.saber.games/hc/en/world-war-z-aftermath/articles/world-war-z-aftermath-faq-1)

## Prompt para otro chat

Usar el [mensaje de continuidad](../CHAT_HANDOFF.md#mensaje-para-un-chat-nuevo).
