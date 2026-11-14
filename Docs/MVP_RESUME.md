# Prueba jugable y continuación del MVP

Actualizado el 2026-11-13. H1 sigue activo para aceptación de la base jugable. H2 y H4 tienen avances implementados con verificación parcial. Consulta [STATE](STATE.md) y [CHECKLISTS](CHECKLISTS.md).

## Cómo probar «Abrir paso»

1. Abre Game en Unity 6000.5.6f1. En MainMenu pulsa Play, elige Campaña individual e inicia la misión desde preparación.
2. Usa WASD y ratón para moverte. Shift corre, Ctrl agacha, Espacio salta, Alt hace la voltereta, clic derecho apunta y clic izquierdo dispara o ataca. Usa 1 y 2 para equipar, R para recargar, E para recoger o activar, H para usar botiquín, G para desplegar munición y Esc para el menú.
3. En el banco inicial puedes recoger fusil o bate. Empiezas con pistola y machete. Equipa el espacio que quieres sustituir y revisa el aviso del HUD. Recupera el arma soltada si la necesitas.
4. Activa la compuerta y resiste. Cruza a la galería, restablece bomba A, activa bomba B y defiende la sala. En el patio, abre la salida y cruza a evacuación. Comprueba refuerzos en los últimos segundos de las bombas.
5. Usa E cerca de una estación o una caja desplegada para reponer reservas. Si caes en normal, verifica que se restaure el estado al alcanzar el checkpoint. En difícil vuelve al inicio.

## Evidencia y pendientes actuales

- Flujo de interfaz probado en individual. Preparación cooperativa y aviso de sala inexistente comprobados. [UI-FLOW-01](Tests/UI-FLOW-01.md).
- Etapas, retry del patio y refuerzos probados de forma dirigida. Sigue pendiente cronometrar 10–15 minutos en partidas completas. [NIVEL1-02](Tests/NIVEL1-02.md) y [NIVEL1-04](Tests/NIVEL1-04.md).
- Equipo, cajas, headshots, impactos y checkpoint comprobados en Single. Dos procesos en laptop conectaron para probar reposición desde el host. Quedan por validar ambos puntos de vista y la ruta cooperativa completa. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- Siguen pendientes la aceptación del autor de cámara, animaciones, agarres, dificultad y balance. Opciones, participantes/listos, progreso por modo y selección completa de personajes siguen abiertos. Las builds locales históricas corresponden a sus propias revisiones.
- La sala, las habilidades y la progresión del producto se rigen por [GDD](GDD.md). Para nuevos encargos y criterios, consulta [RECENT_WORK](RECENT_WORK.md) y [CHAT_HANDOFF](CHAT_HANDOFF.md).

## Evidencia histórica del 5 de noviembre

Ver Tests/MVP-FIX-01.md y su evidencia. Normal recupera instantánea al llegar: salud 73, fusil 7/41 y un botiquín. Difícil vuelve al inicio con pistola/salud 100. Éxito preparado -> nueva misión con dos enemigos y tres pickups. Abandonar -> menú -> segundo Single funcionó. Sala inexistente mantiene GameNotFound.

Muestreo por frames en sesión limpia: salto maxY=1.08447, fase aérea y aterrizaje; esquiva activa, stamina mínima72, recarga cancelada y daño reducido10->6. Caminar/correr usan estados diferentes a 3.2/5.4 m/s; carrera libera brazos de capa de apuntado. Muerte muestreada: mínimo de malla jugador 0.0058 m y enemigo 0.0084 m sobre el suelo. Estos datos no aceptan fluidez humana ni balance.

La prueba antigua de aguante completo con enemigos activos permanece en Tests/MVP-PLAY-01.md. No se repite por rutina ni se presenta como una ruta humana nueva. Los nuevos casos usan preparación/entradas simuladas; límites detallados en el registro.

Una build Windows local del gameplay está disponible en Game/Builds/MVP/LineaDeRuptura.exe: 0 errores, 500 advertencias. Arranque gráfico/intro/retorno a personaje observados; dos procesos Host/Client conectados, propiedad/movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se completó cooperación desde ambos lados. La prueba humana del ejecutable quedó al control del autor. Ver registro antes de repetir builds.
