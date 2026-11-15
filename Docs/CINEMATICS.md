# Revisión de cinemáticas · Línea de Ruptura

La introducción y el cierre de «Abrir paso» se reproducen en Mission01 con `Intro.playable`, `Outro.playable` y `CinematicPresenter`. Para otra secuencia, consultar el [GDD](GDD.md) y la [guía de Timeline](../.agents/skills/unity-timeline/SKILL.md).

1. Identificar la misión y dar contexto práctico. La intro actual usa «Abrir paso» como título. El número de nivel pertenece al selector. En la intro, orientar hacia la compuerta y su panel. En el cierre, confirmar que bajó la persiana y que el corredor quedó despejado antes de dar paso a resultados. [ENV-04](Tests/ENV-04.md).
2. Usar el entorno jugable para encuadres representativos. Revisar en Game View el primer plano y la silueta lejana. Buscar diagonales impresas, UV estiradas, brillos plásticos, mallas que atraviesan objetos, huecos hacia el exterior y guía flotante. Aplicar el diagnóstico de [producción](PRODUCTION_REVIEW.md) a todo prop visible en cámara.
3. Revisar el nombre de la misión, subtítulos y contraste a la resolución objetivo. Escuchar objetivos, recogida o éxito si se oyen al pasar entre cinemática y juego. Mantener el ambiente ligado al espacio y comprobar que las fuentes audibles encajan con el plano.
4. Comprobar bindings y reproducción desde MainMenu. Al terminar la intro deben volver la cámara, la entrada y el HUD del jugador. Al terminar el cierre, comprobar resultados con botones en estado normal hasta pasar el puntero o navegar. Revisar reintento y retorno al menú. La comprobación cooperativa debe observar la transición desde ambos jugadores.

Referencias de las revisiones dirigidas de presentación y cierre: [POLISH-01](Tests/POLISH-01.md) · [ENV-02](Tests/ENV-02.md). La partida cooperativa completa sigue pendiente.
