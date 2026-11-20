# Prueba jugable y continuación del MVP

Actualizado el 2026-11-19. H1 sigue activo para aceptación de la base jugable. H2 y H4 tienen avances implementados con verificación parcial. El siguiente encargo de diseño es completar las clases. [STATE](STATE.md) · [CHECKLISTS](CHECKLISTS.md).

## Cómo probar «Abrir paso»

1. Abre `Game/` en Unity 6000.5.6f1 y entra en Play Mode desde MainMenu. En «Clases y mejoras», equipa a Ugeer/Médico o Granadero. Técnica y Explorador usan el maniquí gris. En «Campaña individual», elige «Abrir paso» e inicia desde preparación. En cooperativo, crea o únete por código, elige una clase libre y marca listo. El anfitrión inicia desde la sala.
2. Usa WASD y ratón para moverte. Shift corre, Ctrl agacha, Espacio salta, Alt hace la voltereta, clic derecho apunta y clic izquierdo dispara o ataca. Usa 1 y 2 para equipar, R para recargar, E para recoger o activar, H para usar botiquín, G para desplegar munición y Esc para el menú.
3. En el banco inicial puedes recoger fusil o bate. Empiezas con pistola y machete. Equipa el espacio que quieres sustituir. Si ya llevas fusil, prueba a recoger otro desde el espacio Tier 1. El HUD muestra qué espacio debes elegir y el fusil sigue en el suelo. Equipa tu fusil y repite para cambiarlo. Prueba el bate con y sin stamina y observa el arco, el empuje y la recuperación. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
4. Activa la compuerta y resiste. Cruza a la galería, restablece bomba A, activa bomba B y defiende la sala. En el patio, abre la salida y cruza a evacuación. En cooperativo, espera a que crucen todos los vivos. Comprueba que la persiana se selle y elimina a cualquier infectado que haya entrado en el corredor antes de llegar a resultados. [ENV-04](Tests/ENV-04.md).
5. Usa E cerca de una estación o una caja desplegada para reponer reservas. Si caes en normal, verifica que se restaure el estado al alcanzar el checkpoint. En difícil vuelve al inicio.

## Evidencia y pendientes actuales

- Para una prueba de aceptación, registra revisión, equipo, duración por etapa, FPS en el patio y resultado. En cooperativo, anota lo observado desde cada cliente. Consulta el [orden de continuación](Tasks/POLISH-NEXT.md).

- La elección de clase y la compra persistente de Médico se probaron en individual. El prototipo paga 100 créditos a la clase jugada por éxito. La sala con participantes, clases exclusivas y estado listo se probó con dos procesos en laptop. [UI-CLASS-01](Tests/UI-CLASS-01.md) · [NET-02A](Tests/NET-02A.md).
- UI carmesí y audio cargaron juntos desde MainMenu. En la galería se comprobaron tres variantes PBR y los seis estados del infectado con hasta diez activos en una prueba dirigida. Quedan la escucha, aprobación visual y medición comparativa de rendimiento. [AUDIO-01A](Tests/AUDIO-01A.md) · [INFECTADO-02](Tests/INFECTADO-02.md).
- Etapas, retry del patio y refuerzos probados de forma dirigida. Sigue pendiente cronometrar 10–15 minutos en partidas completas. [NIVEL1-02](Tests/NIVEL1-02.md) y [NIVEL1-04](Tests/NIVEL1-04.md).
- Equipo, cajas, headshots, impactos y checkpoint comprobados en Single. Dos procesos en laptop conectaron para probar reposición desde el host. Quedan por validar ambos puntos de vista y la ruta cooperativa completa. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- En la revisión de MVP-GEAR-03 se observó desde el cliente Windows el aviso y la munición del nuevo fusil. La interacción de la prueba se ejecutó desde el host para el jugador remoto. El bate se comprobó en individual. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Siguen pendientes la aceptación de la misión completa, las pruebas PC/laptop, opciones y la progresión posterior al prototipo. Los registros de personajes indican las poses probadas y las limitaciones de esas pruebas. Las builds locales históricas corresponden a sus propias revisiones. [ART-UG-03](Tests/ART-UG-03.md) · [ART-GR-01](Tests/ART-GR-01.md) · [ART-GR-02](Tests/ART-GR-02.md).
- La sala, las habilidades y la progresión del producto se rigen por [GDD](GDD.md). Para nuevos encargos y criterios, consulta [RECENT_WORK](RECENT_WORK.md) y [CHAT_HANDOFF](CHAT_HANDOFF.md).

## Evidencia histórica del 5 de noviembre

Ver Tests/MVP-FIX-01.md y su evidencia. Normal recupera instantánea al llegar: salud 73, fusil 7/41 y un botiquín. Difícil vuelve al inicio con pistola/salud 100. Éxito preparado -> nueva misión con dos enemigos y tres pickups. Abandonar -> menú -> segundo Single funcionó. Sala inexistente mantiene GameNotFound.

Muestreo por frames en sesión limpia: salto maxY=1.08447, fase aérea y aterrizaje; esquiva activa, stamina mínima72, recarga cancelada y daño reducido10->6. Caminar/correr usan estados diferentes a 3.2/5.4 m/s; carrera libera brazos de capa de apuntado. Muerte muestreada: mínimo de malla jugador 0.0058 m y enemigo 0.0084 m sobre el suelo. Estos datos no aceptan fluidez humana ni balance.

La prueba antigua de aguante completo con enemigos activos permanece en Tests/MVP-PLAY-01.md. No se repite por rutina ni se presenta como una ruta humana nueva. Los nuevos casos usan preparación/entradas simuladas; límites detallados en el registro.

Una build Windows local del gameplay está disponible en Game/Builds/MVP/LineaDeRuptura.exe: 0 errores, 500 advertencias. Arranque gráfico/intro/retorno a personaje observados; dos procesos Host/Client conectados, propiedad/movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se completó cooperación desde ambos lados. La prueba humana del ejecutable quedó al control del autor. Ver registro antes de repetir builds.
