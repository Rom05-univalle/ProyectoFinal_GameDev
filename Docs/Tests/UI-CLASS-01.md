# UI-CLASS-01 · Operaciones, clases y mejora inicial

2026-11-15, America/La_Paz. Codex. Base `99c8460`. Unity 6000.5.6f1, Coplay 10.3.0 y Fusion 2.1.3. Alcance UI-01A, UI-LOBBY-01, CLASS-01A y primer ciclo parcial de PROG-01A / ECON-01A / SAVE-01A.

## Verificaciones

- Portada, Operaciones, Preparación, Clases y Sala se revisaron en Game View a 1180 × 664. Se revisó Clases y Sala también en Windows en una ventana 4:3. La imagen de la ciudad solo aparece en Portada. El arte del patio se muestra en su ficha. Se alinearon los cuatro botones de Portada y se revisó de nuevo en el editor. [Portada](Evidence/UI-CLASS-01/portada.png) · [Operaciones](Evidence/UI-CLASS-01/operaciones.png) · [Preparación](Evidence/UI-CLASS-01/preparacion.png) · [Sala](Evidence/UI-CLASS-01/sala.png).
- Desde Preparación individual se equiparon las cuatro clases, se volvió con Explorador visible y se conservó Difícil. Médico llegó como clase del jugador a Mission01. En Windows se equipó Explorador, se cerró el proceso y se abrió de nuevo. Clases volvió a mostrarlo como equipado. Se restauró la elección inicial de los perfiles de prueba.
- Se forzó una caída en Play Mode y Médico quedó con 0 créditos. Se preparó la posición de evacuación y se dejó completar el sellado. Resultados mostró +100 a Médico. La segunda llamada de registro conservó 100 en Médico y 0 en Explorador. Fue una prueba dirigida del resultado. [Recompensa](Evidence/UI-CLASS-01/recompensa.png).
- Con 0 créditos se vio el precio y la compra deshabilitada. Tras el éxito, el botón compró «Reserva de emergencia» por 100 y no permitió comprarla otra vez. Al salir y volver a Play Mode se conservó la mejora. Médico inició en difícil con un botiquín y recuperó ese equipo al reintentar la misión. Se retiraron los créditos y la compra temporales del perfil del editor. [Ficha y precio](Evidence/UI-CLASS-01/clases.png) · [Mejora adquirida](Evidence/UI-CLASS-01/mejora-adquirida.png).
- En laptop, anfitrión en Play Mode y cliente Windows de la revisión compartieron la sala, la exclusión de clase y el estado listo. Ambos llegaron a Mission01, con Combatiente y Médico asignados, y volvieron a Portada al salir el anfitrión. La build de diagnóstico `Game/Builds/ClassMenuQA/` registró 0 errores y 488 advertencias. La última alineación de Portada se verificó en el editor.

## Repetición

1. Abre Clases y mejoras desde Portada o Preparación. Selecciona Médico, equipa la clase y entra por Campaña individual, Nivel 1. Completa la operación y vuelve a Clases.
2. Comprueba los 100 créditos de Médico y el saldo independiente de otra clase. Compra «Reserva de emergencia». Reinicia el juego y comprueba «Adquirida» y un botiquín al comenzar la siguiente operación.
3. Abre Campaña cooperativa con otro cliente de la misma revisión. Verifica que una clase reservada aparezca ocupada, marca listo en ambos y comprueba la transición a Mission01.

La prueba de compra y resultado se hizo en Play Mode. Quedan el recorrido completo de «Abrir paso» sin asistencia, el ciclo completo de compra en ejecutable, cuatro jugadores simultáneos y la comparación en equipos separados. Se observó un solapamiento del aviso inferior de controles con el HUD de recursos jugando a 4:3. Las vistas de menú revisadas quedaron legibles a ese formato.
