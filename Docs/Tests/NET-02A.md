# NET-02A · Sala previa a «Abrir paso»

2026-11-15, America/La_Paz. Codex. Unity 6000.5.6f1, Fusion 2.1.3 y Coplay 10.3.0. Anfitrión en Play Mode y cliente Windows Mono en la misma laptop. La build de diagnóstico de la prueba de red quedó en `Game/Builds/LobbyVerify/`, con 0 errores y 488 advertencias.

## Comprobado

- Desde MainMenu se crea una sala por código y se permanece en menú. El segundo proceso entra con el mismo código. Los dos muestran participantes, clase, estado listo y plazas libres. La capacidad anunciada por Fusion es cuatro.
- El cliente cambió de clase y marcó listo con los botones. La autoridad rechazó el intento del anfitrión de seleccionar Técnica, que ya ocupaba el cliente. Cambiar de clase tras marcar listo devolvió al participante a «Preparando». Solo el anfitrión pudo iniciar cuando todos estuvieron listos.
- Salir liberó el cupo y la clase. La primera iteración quedaba esperando al volver a entrar porque reutilizaba el objeto de escena de la sesión anterior. Se recargó MainMenu al salir y se conservó el código. Tras la corrección, el mismo cliente volvió a entrar sin cerrar el proceso y vio al anfitrión y su clase.
- El lanzamiento llevó a ambos a Mission01. Se observó el acceso desde ambas cámaras y la autoridad conservó Combatiente y Técnica para sus respectivos jugadores. Un tercer proceso recibió `GameClosed` al intentar unirse con la misión en curso. El texto en español para ese caso se comprobó luego en el editor.
- Se repitió el lanzamiento con el anfitrión actualizado y el mismo cliente compatible. La autoridad colocó al Explorador y al Médico en posiciones iniciales distintas (`x = -2,4 m` y `x = 1,2 m`).
- Al salir el anfitrión de la misión, el cliente volvió a MainMenu. Una sala con un solo integrante permitió elegir Explorador, marcarse listo y jugar en difícil. Mission01 conservó la clase y la dificultad. La entrada por Campaña individual continuó cargando Mission01 con un jugador.
- Revisión visual en el editor a 1180 × 664 y en la ventana del cliente a dos tamaños. Se comprobó la separación del estado de conexión respecto de la última plaza, los nombres de clase y el contraste con blanco y carmesí. [Captura de la sala](Evidence/NET-02A/lobby.png).

## Repetición y pendientes

En la misma revisión, abre Campaña cooperativa, elige Nivel 1 y crea una sala con código. Únete desde otro proceso. Verifica que la clase reservada quede ocupada, cambia de clase al estar listo y exige que todos se preparen antes de iniciar. Repite salida y vuelta a entrar sin cerrar el proceso. Después prueba el lanzamiento y la salida del anfitrión.

Quedan cuatro jugadores conectados a la vez, la conexión PC/laptop y la partida completa de aceptación de «Abrir paso». La clase se conserva como estado de misión, con el maniquí y equipo provisionales del MVP. Las apariencias, habilidades, moneda y perks quedan para sus tareas de diseño e implementación.
