# Próximos incrementos de Línea de Ruptura

## Punto de partida

Actualizado el 2026-11-23. «Abrir paso» tiene ruta completa desde MainMenu, checkpoints, dificultad, combate, presión adaptativa, evacuación sellada y resultados. Los cuatro operadores (`Granadero` `ART-GR-03`, `Médico/Ugeer` `ART-UG-06` con primera valoración visual positiva del autor, `Fusilero` `ART-RF-02` y `Bombero` `ART-FF-03`) están integrados bajo el mismo estándar desde cero de escultura PBR 2048 px, botas reales y rig `+Z` (`Granadero` conserva cuatro niveles de granada en `GR-ABILITY-01`). El recorrido completo, la medición de FPS con horda y la validación cooperativa desde ambos equipos siguen abiertos. [Estado](../STATE.md) · [ENV-04](../Tests/ENV-04.md) · [ENV-05](../Tests/ENV-05.md).

## Orden propuesto

Los cuatro personajes jugables ya quedaron unificados en arte PBR 2048 px y rig `+Z`; por dirección del autor, el foco inmediato pasa a completar los árboles de habilidades de las cuatro clases, fijar precios/monedas por clase y remodelar la UI de Clases/Mejoras y menús inspirada en World War Z (nodos circulares con icono), seguido por la aceptación completa de «Abrir paso» en H1.

| Prioridad | Trabajo pendiente | Aceptación propuesta |
| --- | --- | --- |
| 1. Árboles de habilidades y rediseño UI WWZ | Acordar e implementar los árboles de habilidades completos de las cuatro clases (`Granadero`, `Médico`, `Fusilero`, `Bombero`), fijar precios definitivos y monedas por clase, y rediseñar Clases/Mejoras, menú y opciones con nodos circulares con icono (referencia estructural en `REF-09`, `REF-11`, `REF-08`). | Registrar el árbol completo, precios y economía acordados en el GDD, validar UI responsiva con iconos propios y comprobar compras, guardado y efectos reales en partida. [CLASS-PROGRESSION-01](CLASS-PROGRESSION-01.md) · [REF-09](../References/Visual/REF-09-wwz-clases.png). |
| 2. Validar «Abrir paso» | Una partida individual completa y una con dos jugadores en la misma revisión. Probar éxito, fracaso, checkpoint normal, reinicio difícil y retorno a menú. | Registrar revisión, equipos, ambas perspectivas, tiempos por etapa, FPS y enemigos activos en el patio. Contrastar la meta de 10–15 minutos. Priorizar bloqueos, desincronización y regresiones reproducibles. [MIS-AV-01-QA](../Tests/MIS-AV-01-QA.md). |
| 3. Aceptación jugable del elenco unificado | Confirmar aceptación artística y jugable en misión de los cuatro operadores ya unificados en PBR 2048 px, botas y `+Z` (`ART-GR-03`, `ART-UG-06`, `ART-RF-02`, `ART-FF-03`). | Revisión jugada del autor en `Mission01` con todas las armas, poses y habilidades. [CHARACTER_PIPELINE](../CHARACTER_PIPELINE.md). |
| 4. Completar presentación y cooperación | Opciones, HUD, mezcla, sincronía de pisadas y acabado del infectado. La sala ya muestra participantes, clases y estado listo. Quedan pruebas adicionales, entrada tardía y diseño de reanimación. | Priorizar según lo observado en la partida completa. Verificar cada ajuste en su contexto, con 720p/1080p cuando corresponda. [NET-02A](../Tests/NET-02A.md) · [Revisión de producción](../PRODUCTION_REVIEW.md). |
| 5. Ampliar campaña | Definir el enlace desde el corredor seguro al nivel 2 y un objetivo que cambie la forma de jugar. Acordar el alcance con el calendario y la rúbrica. | Preparar una ficha de misión, reutilizar el flujo de selección y comprobar el nuevo recorrido con aceptación propia. [GDD](../GDD.md) · [Checklists](../CHECKLISTS.md). |
| 6. Preparar entrega | Empaquetar una build de la revisión validada, revisar créditos y probar instalación, desconexión, salida del host y nueva sala. | Completar la matriz de H6 en la build de entrega, con hardware y requisitos documentados. |

El orden es una propuesta de trabajo. Las decisiones sobre árboles completos, recompensas definitivas, alcances del rediseño de menú/opciones, sangre y segundo nivel quedan abiertas para acuerdo con el autor.

## Preguntas para el autor

1. ¿Qué nodos, ramas y efectos definitivos conformarán los árboles completos de `Granadero`, `Médico`, `Fusilero` y `Bombero`, y qué precios e ingresos por misión (`Normal`/`Difícil`) se fijarán por clase?
2. Dentro del rediseño visual inspirado en World War Z (nodos circulares con icono en Clases/Mejoras), ¿qué mejoras exactas de menú principal, preparación y pantalla de Opciones entran en este incremento?
3. Tras jugar «Abrir paso» completo, ¿qué defecto impide presentar la misión y qué ajuste puede esperar?
4. ¿Qué opciones y funciones de sala son prioritarias tras la prueba con dos jugadores?
5. ¿Qué objetivo del nivel 2 cambia la forma de jugar al salir del corredor seguro?

## Referencia

Saber documenta campaña por episodios y capítulos, selección de mapas y personajes, y perks de clase. Sirve como referencia de separación de pantallas y progresión. El orden exacto de pantallas y los requisitos de desbloqueo para este proyecto quedan por decidir. [Selección](https://support.saber.games/hc/en/world-war-z-aftermath/articles/october-5-2026-patch-notes-75) · [Progresión](https://support.saber.games/hc/en/world-war-z-aftermath/articles/world-war-z-aftermath-faq-1)

## Prompt para otro chat

Usar el [mensaje de continuidad](../CHAT_HANDOFF.md#mensaje-para-un-chat-nuevo).
