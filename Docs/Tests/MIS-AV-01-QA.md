# MIS-AV-01 · Validación de «Abrir paso»

2026-11-15, America/La_Paz. Codex. Base `601514f` con ENV-04 y ENV-05. Unity 6000.5.6f1, Fusion 2.1.3 y Coplay 10.3.0. Alcance MIS-AV-01A, CHECK-01, NET-01B y PERF-01A.

## Equipo

Laptop Windows 11, Core i5-12450HX, RTX 3050 Laptop GPU de 6 GB y 16 GB de RAM. Play Mode en DX12 con Game View de 1180 × 664. La meta de PERF-01 es provisional y se mide a 1080p.

## Individual en Play Mode

- Coplay inició Play Mode en MainMenu. Con la interfaz se abrió Campaña individual, se eligió Nivel 1 y se inició en normal. La ficha enumeró acceso, bombas y evacuación. La intro señaló el panel de la compuerta. El HUD mostró objetivo, distancia, checkpoint y acción de interacción.
- Se colocó al jugador cerca del panel con 73 de salud y un botiquín antes de registrar el checkpoint. La interacción con la compuerta inició el aguante de 45 s. Sin combate del jugador, los infectados provocaron el fracaso. «Reintentar» devolvió al panel con el objetivo inicial, 73 de salud, un botiquín y pistola 12/48.
- Se comprobó por separado que el temporizador del acceso lleva a la salida y esta activa el checkpoint de galería. En ese intento se acortó el temporizador y el jugador volvió a caer antes de activar la bomba A.
- Desde el checkpoint de galería, la interacción con A y B inició la defensa de 105 s. El patio abrió la evacuación después de aguantar otros 85 s. Tras posicionar al jugador en evacuación y despejar los infectados del lado seguro mediante Coplay, se selló la persiana y apareció «Misión completada». «Volver al inicio» devolvió a MainMenu.
- En difícil se inició desde la casilla de preparación, se registró un checkpoint y se provocó la caída. «Reintentar» devolvió al acceso (`z = -4`) en `Advance`, con salud 100, pistola 12/48 y el checkpoint limpio. El texto de fracaso dice «Repite la etapa o vuelve al inicio» también en difícil. El reinicio completo sí coincide con la ficha de preparación.
- Muestra dirigida del patio: 20.709 fotogramas en 85,0 s (aprox. 244 FPS medios), 10 infectados vivos en las 690 muestras. Cámara frente al panel, jugador quieto, salud restaurada mediante Coplay y sin disparos. Es una referencia de esa vista a 1180 × 664, sin percentiles.
- Se usaron teletransportes, restauración de salud e interacciones dirigidas durante Play Mode. Los 190,5 s de galería a éxito incluyen dos defensas completas. Falta el cronometraje jugado de la ruta, la aceptación de objetivos bajo combate y el perfilado comparable a 1080p.

## Cooperativo con dos procesos de la misma revisión

- Anfitrión en Play Mode y cliente Windows Mono en la misma laptop. La build de diagnóstico está en `Game/Builds/Level1QA/`, excluida de Git. Coplay informó 0 errores y 488 advertencias de build. El cliente mostró MainMenu, eligió Nivel 1 y se unió con el código creado por el anfitrión. Fusion asignó autoridades de entrada distintas a los dos jugadores.
- En acceso se vio el aviso del panel en el cliente y el checkpoint compartido. La E simulada no activó el panel, el cambio de arma no se observó y Escape simulado no abrió la pausa en ninguna ventana. Como control, el evento Escape inyectado en Input System del editor sí soltó la captura. El log del cliente acumuló 44 avisos de búfer de entrada lleno al revisar el cierre de la prueba. Falta repetir con teclado físico y dos equipos para aislar la causa e impacto.
- Se activaron los paneles desde la autoridad con Coplay, se colocaron ambos jugadores cerca de los objetivos y se restauró salud. Los dos HUD mostraron las defensas del acceso, la galería y el patio. Se dejaron correr los temporizadores de 45, 105 y 85 s, respectivamente. Quedan por medir los trayectos y la evacuación en una partida sin asistencia.
- Patio cooperativo, anfitrión a 1180 × 664 y cliente Windows en ventana en el mismo equipo. Se contaron 10.990 fotogramas del anfitrión en 85,0 s (aprox. 129 FPS medios) y 10 infectados vivos en las 366 muestras. La prueba alternó qué ventana tenía el foco. El cliente disparó en el patio y su cargador bajó de 11 a 10. El anfitrión conservó 12 y registró el serial 2 del cliente. El FPS del cliente queda pendiente.
- Con el anfitrión en el punto seguro y el cliente en el patio, la persiana siguió arriba en `Evacuate`. Al cruzar el cliente, bajó y pasó a `SealExit`. Con diez infectados vivos del lado seguro no hubo éxito prematuro. Se despejó el corredor mediante Coplay. Escape físico detuvo el control de ventanas antes de observar resultados y vuelta a MainMenu desde ambos procesos.

## Estado

Validación técnica parcial. El editor no registró errores C# ni excepciones durante los casos observados. Ningún defecto de código quedó aislado como causa de bloqueo. Sigue abierta la verificación de teclado remoto, cierre cooperativo en ambas pantallas, recorrido cronometrado de 10–15 min en ambos modos y rendimiento comparable en PC y laptop. La prueba con dos procesos locales comparte CPU y GPU y no sustituye la de NET-01B.

## Protocolo de aceptación

1. Usa el mismo commit en ambas máquinas. En Play Mode inicia desde MainMenu. En cooperativo el anfitrión crea una sala con código propio y el segundo jugador se une con ese código. Prueba primero con la laptop como anfitrión y luego intercambia roles para comparar el coste del host.
2. Cronometra acceso, galería, patio y evacuación desde que aparece cada objetivo hasta que cambia. Separa el tiempo de reintentos y cinemáticas. Contrasta el total de una partida completa con los 10–15 min del GDD.
3. En el patio registra resolución, calidad, FPS y enemigos vivos para cada perspectiva. Mide ambos equipos a 1080p con la misma calidad y anota si cada proceso corre en Editor o build. Toma una muestra sostenida durante la defensa, con pico de enemigos, y señala cuándo baja la presión por salud.
4. En cooperativo compara objetivo, cuenta atrás y estado de la persiana. Deja un jugador vivo en el patio, cruza con ambos y verifica cierre, corredor despejado, resultado y regreso a MainMenu en ambos. Registra cualquier objetivo que el jugador no pudo deducir sin ayuda.
5. En partidas separadas, cae después de guardar una instantánea. En normal comprueba etapa, posición, salud, munición y recursos restaurados. En difícil comprueba nueva partida en el acceso con el equipo inicial. Tras una corrección, repite la ruta afectada en ambos clientes si toca red.
6. Antes de mover al grupo, usa Escape, cambia de arma y activa el primer panel con E desde el cliente remoto. Si se pierde una entrada con teclado físico, anota etapa, foco, hora y RTT, y conserva el log de ambos procesos para contrastarlo con los avisos de Fusion.
