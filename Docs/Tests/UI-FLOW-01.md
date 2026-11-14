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

## Revisión carmesí · UI-03A / UI-01A / UI-01B

2026-11-13. Base limpia `e6e258f` en un worktree independiente debido a cambios locales de infectados y audio en la rama principal. La portada usa arte original de ciudad invadida por vegetación. Preparación mantiene la captura del sector industrial. El HUD presenta dos espacios con iconos renderizados del equipo y destaca el espacio activo con corchetes y color.

La portada enfoca la primera campaña y recupera el botón de origen al volver. Unirse requiere código. Crear sala con el campo vacío conserva el código predeterminado `AbrirPaso`. Un código inexistente tiene un mensaje de recuperación. Salir solicita cerrar el ejecutable en Windows y detiene Play Mode en el editor. Los resultados enfocan Reintentar o Volver al inicio según la autoridad, y bloquean las acciones durante el cierre de sesión.

### Comprobación

- Abrir MainMenu en Play Mode y elegir resoluciones fijas de 1920 × 1080 y 1280 × 720. Comprobar el encuadre de portada, preparación individual, preparación cooperativa y MissionLoading.
- Probar Campaña individual, Campaña cooperativa, Volver, Esc, las dos casillas, Iniciar misión, Crear sala y jugar, Unirse con un código válido, vacío e inexistente, y Salir.
- En Mission01, alternar pistola y machete. Recoger el fusil y el bate con E y revisar ambos espacios, tier, munición, resistencia, salud, avisos y foco de Continuar. Probar el menú con Esc y Abandonar misión.
- Desde resultados, comprobar Reintentar o Jugar de nuevo como anfitrión y Volver al inicio en ambos clientes. El cliente debe ver el motivo del botón deshabilitado. Probar Salir también en un ejecutable de esta revisión.

### Resultado · 2026-11-14

- Unity 6000.5.6f1 compiló sin errores C#. En Play Mode se capturaron portada, preparación individual y cooperativa y HUD a 1920 × 1080 y 1280 × 720.
- Eventos de clic de uGUI desde Coplay comprobaron las dos campañas, Volver con restauración del foco, las dos casillas, Unirse deshabilitado con código vacío e Iniciar misión hasta Mission01. La transición incluyó MissionLoading. Falta revisar por separado el fotograma y la barra de carga a ambas resoluciones.
- En partida individual se comprobó Continuar, Abandonar misión y Salir. Salir terminó Play Mode. Para probar Reintentar se forzó el estado de derrota y se observó el retorno a la etapa inicial. Se alternaron los espacios mediante estado controlado y se cargaron fusil y bate por `RestoreLoadout` para revisar sus iconos. Queda probar la recogida e intercambio con teclado.
- Pendiente comprobar Esc, Volver al inicio en resultados, éxito y Jugar de nuevo, cooperativo con dos clientes (crear, unirse y errores), y Salir en build de Windows. Las capturas se presentan al autor para aprobación visual.

### Ajuste de paleta · 2026-11-14

El título de pausa pasa de naranja a blanco. Continuar usa rojo oscuro y Abandonar misión usa gris en reposo. Portada, preparación, carga, HUD y resultados usan la misma combinación de rojo, gris neutro y blanco. La barra de resistencia usa gris claro y el equipo activo conserva los corchetes.

Se revisó el diff de las tres escenas y del color de selección del HUD. Coplay dejó de responder a las consultas del editor tras importar los cambios. Quedan pendientes la confirmación de compilación y la revisión visual en Play Mode de esta revisión.

### Integración con AUDIO-01A · 2026-11-14

Se integró la rama carmesí con el audio de 20001ee. FrontEnd conserva foco, validación de sala y bloqueo durante carga, con señales de error y regreso por Esc. La revisión estática confirmó un prefab de audio y un AudioListener por escena, sin IDs locales duplicados. Falta repetir el recorrido combinado en Play Mode.

Prueba posterior de la integración. MainMenu, preparación individual y la transición a Mission01 funcionaron con GameAudio activo. Se comprobó también el aviso de límite Tier 2 durante la misión. Quedan los flujos de pausa, resultados y sala de esta revisión. [INFECTADO-02](INFECTADO-02.md) · [MVP-GEAR-03](MVP-GEAR-03.md).
