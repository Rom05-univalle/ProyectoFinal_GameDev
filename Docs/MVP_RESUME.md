# Prueba jugable y continuación de campaña

Actualizado el 2026-12-02 (`067ce6f`). La campaña cuenta con **tres capítulos jugables encadenados** (`Mission01` «Abrir paso», `Mission02` «Avenida cortada» y `Mission03` «Línea subterránea»), los cuatro operadores con árboles de 4 niveles, mejoras cooperativas (`COOP-FEEDBACK-01/02`), recarga automática, física estable en escaleras/rampas (`MISSION03-03`) y cámara blindada anti-pantalla negra Opción A (`CAMERA-WALL-GUARD-01`). Siguiente foco: **Nivel 4 (`Mission04`)** ([MISSION04-PLAN](Tasks/MISSION04-PLAN.md)). Siguen abiertas las pruebas humanas completas y la validación cooperativa de `2+` clientes sobre Photon Cloud tras las últimas revisiones. [STATE](STATE.md) · [CHECKLISTS](CHECKLISTS.md).

## Cómo probar la campaña actual (`Mission01`, `Mission02` y `Mission03`)

1. Abre `Game/` en Unity `6000.5.6f1` y entra en Play Mode desde `MainMenu.unity`. Arriba a la derecha puedes editar tu nombre de operador. En «Clases y mejoras» puedes equipar y subir cualquiera de las cuatro clases (`Granadero`, `Médico/Ugeer`, `Fusilero`, `Bombero`). En «Campaña individual» elige **01 Abrir paso**, **02 Avenida cortada** o **03 Línea subterránea** y dificultad (`Normal` con checkpoints o `Difícil` reinicio completo). En cooperativo, el anfitrión crea sala, selecciona misión y dificultad en vivo y lanza cuando todos están listos.
2. Controles vigentes (`ControlsKeyboardMap.png`): `WASD` moverse, `Shift` correr, `Ctrl` agacharse, `Espacio` saltar, `Alt` voltereta, clic derecho apuntar, clic izquierdo disparar/golpear, `1`/`2` cambiar arma, `R` recarga manual (con recarga automática al vaciar cargador), `E` interactuar/reanimar aliado caído, `H` botiquín propio (o a aliado cercano si tienes `100` HP), `F` curar directamente a un aliado herido, `G` desplegar caja de munición (Fusilero), `Q` granada (Granadero) y `Esc` pausa/opciones/controles. Al caer o morir (`60 s` desangrado), clic izquierdo/derecho alterna cámara espectador sobre aliados vivos.
3. En `Mission01` -> `Mission02` -> `Mission03`, al completar un capítulo puedes usar **«Siguiente misión»** para pasar directamente al capítulo siguiente manteniendo la misma sesión Photon sin salir de sala.
4. Al probar `Mission03`, verifica especialmente: subida y bajada corriendo con `Shift` por las escaleras `METRO · LÍNEA NORTE` (sin pose falsa de salto), salto real con `Espacio`, apertura limpia de `Gate1` y de las puertas corredizas del vagón del tren (`Gate3` sin puerta de garaje), y giros rápidos `360°` pegado a paredes o rincones de `90°` sin pantalla negra en ninguno de los 3 niveles. [MISSION03-01](Tests/MISSION03-01.md).

## Evidencia y pendientes actuales

- Para una prueba de aceptación, registra revisión, equipo, duración por etapa, FPS en el patio y resultado. En cooperativo, anota lo observado desde cada cliente. Consulta el [orden de continuación](Tasks/POLISH-NEXT.md).

- La elección de clase, los cuatro niveles de granada de Granadero (`GR-ABILITY-01`, 150 monedas normal / 225 difícil) y «Reserva de emergencia» de Médico se probaron en individual. La sala con participantes, clases exclusivas y estado listo se probó con dos procesos en laptop. [UI-CLASS-01](Tests/UI-CLASS-01.md) · [GR-ABILITY-01](Tests/GR-ABILITY-01.md) · [NET-02A](Tests/NET-02A.md).
- UI carmesí y audio cargaron juntos desde MainMenu. En la galería se comprobaron tres variantes PBR y los seis estados del infectado con hasta diez activos en una prueba dirigida. Quedan la escucha, aprobación visual y medición comparativa de rendimiento. [AUDIO-01A](Tests/AUDIO-01A.md) · [INFECTADO-02](Tests/INFECTADO-02.md).
- Etapas, retry del patio y refuerzos probados de forma dirigida. Sigue pendiente cronometrar 10–15 minutos en partidas completas. [NIVEL1-02](Tests/NIVEL1-02.md) y [NIVEL1-04](Tests/NIVEL1-04.md).
- Equipo, cajas, headshots, impactos y checkpoint comprobados en Single. Dos procesos en laptop conectaron para probar reposición desde el host. Quedan por validar ambos puntos de vista y la ruta cooperativa completa. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- En la revisión de MVP-GEAR-03 se observó desde el cliente Windows el aviso y la munición del nuevo fusil. La interacción de la prueba se ejecutó desde el host para el jugador remoto. El bate se comprobó en individual. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Quedan la aceptación de la misión completa, la regresión de los cuatro operadores tras [CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md) y la prueba entre PC y laptop. Los árboles, precios y opciones ya tienen [pruebas de progresión](Tests/CLASS-PROGRESSION-02.md) y [revisión gráfica](Tests/UI-CLASES-03.md).
- La sala, las habilidades y la progresión del producto se rigen por [GDD](GDD.md). Para nuevos encargos y criterios, consulta [RECENT_WORK](RECENT_WORK.md) y [CHAT_HANDOFF](CHAT_HANDOFF.md).

## Evidencia histórica del 5 de noviembre

Ver Tests/MVP-FIX-01.md y su evidencia. Normal recupera instantánea al llegar: salud 73, fusil 7/41 y un botiquín. Difícil vuelve al inicio con pistola/salud 100. Éxito preparado -> nueva misión con dos enemigos y tres pickups. Abandonar -> menú -> segundo Single funcionó. Sala inexistente mantiene GameNotFound.

Muestreo por frames en sesión limpia: salto maxY=1.08447, fase aérea y aterrizaje; esquiva activa, stamina mínima72, recarga cancelada y daño reducido10->6. Caminar/correr usan estados diferentes a 3.2/5.4 m/s; carrera libera brazos de capa de apuntado. Muerte muestreada: mínimo de malla jugador 0.0058 m y enemigo 0.0084 m sobre el suelo. Estos datos no aceptan fluidez humana ni balance.

La prueba antigua de aguante completo con enemigos activos permanece en Tests/MVP-PLAY-01.md. No se repite por rutina ni se presenta como una ruta humana nueva. Los nuevos casos usan preparación/entradas simuladas; límites detallados en el registro.

Una build Windows local del gameplay está disponible en Game/Builds/MVP/LineaDeRuptura.exe: 0 errores, 500 advertencias. Arranque gráfico/intro/retorno a personaje observados; dos procesos Host/Client conectados, propiedad/movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se completó cooperación desde ambos lados. La prueba humana del ejecutable quedó al control del autor. Ver registro antes de repetir builds.
