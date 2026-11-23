# Prueba jugable y continuación del MVP

Actualizado el 2026-11-23. H1 sigue activo para aceptación de la base jugable. H2, H3 y H4 tienen avances implementados con verificación parcial (los cuatro operadores ya son jugables en `main` bajo el estándar PBR 2048 px + `+Z` y Granadero integra granadas en `GR-ABILITY-01`). [STATE](STATE.md) · [CHECKLISTS](CHECKLISTS.md).

## Cómo probar «Abrir paso»

1. Abre `Game/` en Unity 6000.5.6f1 y entra en Play Mode desde MainMenu. En «Clases y mejoras», equipa a cualquiera de los cuatro personajes jugables: `Granadero` (`Combatant`), `Médico/Ugeer` (`Medic`), `Fusilero` (`Technician`) o `Bombero` (`Scout`). En «Campaña individual», elige «Abrir paso» e inicia desde preparación. En cooperativo, crea o únete por código, elige una clase libre y marca listo. El anfitrión inicia desde la sala.
2. Usa WASD y ratón para moverte. Shift corre, Ctrl agacha, Espacio salta, Alt hace la voltereta, clic derecho apunta y clic izquierdo dispara o ataca. Usa 1 y 2 para equipar, R para recargar, E para recoger o activar, H para usar botiquín, G para desplegar munición, Q para preparar/lanzar granada con Granadero (desde nivel 1) y Esc para el menú.
3. En el banco inicial puedes recoger fusil o bate. Granadero, Médico y Fusilero empiezan con pistola y machete; Bombero empieza con pistola y hacha de rescate equipada. Equipa el espacio que quieres sustituir. Si ya llevas fusil, prueba a recoger otro desde el espacio Tier 1. El HUD muestra qué espacio debes elegir y el fusil sigue en el suelo. Equipa tu fusil y repite para cambiarlo. Prueba el bate con y sin stamina y observa el arco, el empuje y la recuperación. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
4. Activa la compuerta y resiste. Cruza a la galería, restablece bomba A, activa bomba B y defiende la sala. En el patio, abre la salida y cruza a evacuación. En cooperativo, espera a que crucen todos los vivos. Comprueba que la persiana se selle y elimina a cualquier infectado que haya entrado en el corredor antes de llegar a resultados. [ENV-04](Tests/ENV-04.md).
5. Usa E cerca de una estación o una caja desplegada para reponer reservas. Si caes en normal, verifica que se restaure el estado al alcanzar el checkpoint. En difícil vuelve al inicio.

## Evidencia y pendientes actuales

- Para una prueba de aceptación, registra revisión, equipo, duración por etapa, FPS en el patio y resultado. En cooperativo, anota lo observado desde cada cliente. Consulta el [orden de continuación](Tasks/POLISH-NEXT.md).

- La elección de clase, los cuatro niveles de granada de Granadero (`GR-ABILITY-01`, 150 monedas normal / 225 difícil) y «Reserva de emergencia» de Médico se probaron en individual. La sala con participantes, clases exclusivas y estado listo se probó con dos procesos en laptop. [UI-CLASS-01](Tests/UI-CLASS-01.md) · [GR-ABILITY-01](Tests/GR-ABILITY-01.md) · [NET-02A](Tests/NET-02A.md).
- UI carmesí y audio cargaron juntos desde MainMenu. En la galería se comprobaron tres variantes PBR y los seis estados del infectado con hasta diez activos en una prueba dirigida. Quedan la escucha, aprobación visual y medición comparativa de rendimiento. [AUDIO-01A](Tests/AUDIO-01A.md) · [INFECTADO-02](Tests/INFECTADO-02.md).
- Etapas, retry del patio y refuerzos probados de forma dirigida. Sigue pendiente cronometrar 10–15 minutos en partidas completas. [NIVEL1-02](Tests/NIVEL1-02.md) y [NIVEL1-04](Tests/NIVEL1-04.md).
- Equipo, cajas, headshots, impactos y checkpoint comprobados en Single. Dos procesos en laptop conectaron para probar reposición desde el host. Quedan por validar ambos puntos de vista y la ruta cooperativa completa. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- En la revisión de MVP-GEAR-03 se observó desde el cliente Windows el aviso y la munición del nuevo fusil. La interacción de la prueba se ejecutó desde el host para el jugador remoto. El bate se comprobó en individual. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Siguen pendientes la aceptación de la misión completa, la aprobación jugable en partida de los cuatro personajes ya unificados bajo PBR 2048 px + `+Z`, cerrar los árboles de habilidades completos de las cuatro clases junto con precios definitivos y rediseño UI estilo World War Z, las pruebas PC/laptop y opciones. Las builds locales históricas corresponden a sus propias revisiones. [ART-GR-03](Tests/ART-GR-03.md) · [ART-UG-06](Tests/ART-UG-06.md) · [ART-RF-02](Tests/ART-RF-02.md) · [ART-FF-03](Tests/ART-FF-03.md).
- La sala, las habilidades y la progresión del producto se rigen por [GDD](GDD.md). Para nuevos encargos y criterios, consulta [RECENT_WORK](RECENT_WORK.md) y [CHAT_HANDOFF](CHAT_HANDOFF.md).

## Evidencia histórica del 5 de noviembre

Ver Tests/MVP-FIX-01.md y su evidencia. Normal recupera instantánea al llegar: salud 73, fusil 7/41 y un botiquín. Difícil vuelve al inicio con pistola/salud 100. Éxito preparado -> nueva misión con dos enemigos y tres pickups. Abandonar -> menú -> segundo Single funcionó. Sala inexistente mantiene GameNotFound.

Muestreo por frames en sesión limpia: salto maxY=1.08447, fase aérea y aterrizaje; esquiva activa, stamina mínima72, recarga cancelada y daño reducido10->6. Caminar/correr usan estados diferentes a 3.2/5.4 m/s; carrera libera brazos de capa de apuntado. Muerte muestreada: mínimo de malla jugador 0.0058 m y enemigo 0.0084 m sobre el suelo. Estos datos no aceptan fluidez humana ni balance.

La prueba antigua de aguante completo con enemigos activos permanece en Tests/MVP-PLAY-01.md. No se repite por rutina ni se presenta como una ruta humana nueva. Los nuevos casos usan preparación/entradas simuladas; límites detallados en el registro.

Una build Windows local del gameplay está disponible en Game/Builds/MVP/LineaDeRuptura.exe: 0 errores, 500 advertencias. Arranque gráfico/intro/retorno a personaje observados; dos procesos Host/Client conectados, propiedad/movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se completó cooperación desde ambos lados. La prueba humana del ejecutable quedó al control del autor. Ver registro antes de repetir builds.
