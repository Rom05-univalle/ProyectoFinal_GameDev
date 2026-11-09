# UI-FLOW-01 · Menú, carga y HUD de Mission01

2026-11-09. Unity 6000.5.6f1, Play Mode desde MainMenu. Incremento de UI-03A y UI-01A.

## Incremento

- MainMenu reúne inicio y preparación. Muestra el modo arriba a la derecha, navegación a la izquierda y ficha de Abrir paso a la derecha. La ficha usa una captura propia del patio, con menús sin modelos de personajes.
- MissionLoading presenta la misión y el avance de carga asíncrono. Mission01 conserva HUD, pausa, conexión y resultados.
- El HUD ubica el objetivo arriba a la izquierda, las acciones abajo al centro y el bloque de salud, resistencia, equipo y botiquines abajo a la derecha.
- Archivos TTF originales de [Barlow](https://github.com/google/fonts/tree/main/ofl/barlow) y [Barlow Condensed](https://github.com/google/fonts/tree/main/ofl/barlowcondensed), de Jeremy Tribby y colaboradores. La licencia SIL OFL 1.1 acompaña los archivos en la carpeta Fonts.

## Comprobado

- Compilación sin errores reportados por Unity. Se inspeccionó el tramo del log del editor para errores de compilación y excepciones del flujo.
- La preparación cooperativa muestra el campo de sala, la individual lo oculta y el foco pasa al botón de inicio. Prueba mediante los botones de uGUI desde Coplay.
- Al iniciar en individual se observó la carga de MissionLoading y Mission01, la aparición del jugador y el HUD tras la intro. El HUD mostró 100 de salud, 100 de resistencia, pistola 12/48 y 0 botiquines.
- Al liberar la captura se mostró la pausa. Abandonar volvió a MainMenu. La unión a un código inexistente regresó a MainMenu con el aviso GameNotFound.
- Se revisaron capturas de menú, preparación, carga y HUD en Game View. Se corrigió el anclaje del progreso y se comprobó que al 50 % llena exactamente la mitad del carril desde la izquierda.

## Prueba del autor

Abre MainMenu, pulsa Play y elige Campaña individual. Inicia Abrir paso, revisa los textos tras la intro, corre para bajar la resistencia y dispara para comprobar el contador. Pulsa Esc y prueba reanudar y abandonar.

Quedan pendientes el recorrido completo con dos clientes, QA específico a 720p y 1080p, opciones, indicadores de grupo y progreso por modo, y aprobación visual de la muestra. Esta prueba se hizo en el editor.

## Segunda revisión visual

- Se reprodujo MainMenu en Play Mode con cero cámaras activas. El Canvas superpuesto seguía visible. MainMenu y MissionLoading ahora tienen una cámara que cubre Display 1 y deja el dibujo de la interfaz al Canvas.
- La portada cubre todo el viewport con la imagen industrial y un degradado oscuro. La ficha de «Abrir paso» se muestra solo en preparación. La pantalla de carga usa una composición a pantalla completa con avance real.
- A 1920 × 1080 se revisaron capturas de portada, preparación cooperativa, carga y HUD. A 1534 × 664 se verificó la cobertura del fondo panorámico, la ficha oculta en portada y el HUD tras la intro.
- El flujo individual entró por MissionLoading y llegó a Mission01 con una cámara activa en cada escena. El botón Volver salió de preparación a portada y el botón de salida de Mission01 regresó a MainMenu. Al abrir el menú de misión el HUD quedó oculto y Continuar recibió el foco. Continuar restauró el HUD.
- Unity no reportó errores de compilación. La comprobación fue en Play Mode, con la preparación cooperativa revisada visualmente. La sesión cooperativa con dos clientes y la aprobación del autor siguen pendientes.
