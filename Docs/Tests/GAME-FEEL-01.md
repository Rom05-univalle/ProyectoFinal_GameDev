# GAME-FEEL-01 · Disparos, daño y explosiones

## Comportamiento integrado

El lector envía un número de pulsación y el estado físico mantenido. La autoridad consume una pulsación pendiente al gastar un cartucho. Mantener fuego usa los intervalos de la pistola (0,32 s) o el fusil (0,14 s), cuantizados a ticks de Fusion. El giro comprueba el ángulo después de rotar en el tick. La tolerancia de 4° permite seguir blancos móviles. La mira y el raycast siguen indicando la dirección de tiro.

El fogonazo forma un chorro de seis partículas orientadas desde la boca del arma. La trazadora recorre el segmento de tiro. Luz, humo y casquillo acompañan la salida. Los impactos producen dos chorros de icor, esporas y una marca temporal sobre superficies alcanzables. La animación suma una reacción direccional en columna, pecho y cabeza con recuperación de 0,22 s. Los infectados conservan su locomoción. Al morir, once cuerpos y diez articulaciones simulan localmente la caída. La autoridad replica la muerte y la dirección del golpe.

La granada combina destello, bola de fuego, frente circular de polvo, humo ascendente, brasas con colisión, marca de suelo y pulso de cámara por distancia. F8 reduce los efectos de cámara y el destello. Los marcadores diferencian cuerpo, cabeza y baja por color, escala y duración. Un indicador señala el origen del daño. La textura de sangre del HUD aparece por debajo de 85 de salud, se intensifica hasta 5 y retrocede al sanar. Por debajo o igual a 25 se activa el latido.

El banco incorpora cinco muestras por arma de fuego, cuatro pisadas por grupo de marcha, carrera y enemigo, sonido propio del hacha y confirmación local de impacto. Música y SFX son originales. La música de misión cubre los cuatro capítulos, la primera defensa activa su capa y la mezcla reduce temporalmente la música durante disparos y explosiones.

## Pruebas

- Mission04 en Play Mode. La prueba del primer pase recorrió 514 frames en 3,0 s con 16 infectados al final de la muestra. Medición breve en este equipo.
- Anfitrión del editor y cliente Windows en Photon Cloud. Ambos entraron en Mission04. La prueba automatizó el estado listo de ambos participantes. Confirmados dos jugadores en la simulación.
- Entrada controlada en Fusion con dos procesos. Una pulsación de un tick produjo un disparo de pistola. Mantener el fusil durante el barrido de mira produjo fuego sucesivo y descontó nueve cartuchos. Los últimos disparos observados quedaron separados por nueve ticks a 64 Hz. Se probaron entradas de simulación, no un modelo físico de ratón.
- Impacto de pistola en cuerpo en Play Mode. Un infectado pasó de 90 a 62 de salud y devolvió Body. Una segunda prueba dejó 47. En la prueba previa de muerte por explosión el ragdoll recibió impulso y se desplazó. Se observaron 24 partículas de fuego y 64 en el frente expansivo de una detonación.
- Captura revisada del HUD con 21 de salud, centro despejado y texto de misión legible. [Captura](Evidence/GAME-FEEL-01/Salud21.png).
- Para aceptación humana, probar clic individual y ráfaga mientras se sigue un infectado, acertar en cuerpo y cabeza, lanzar una granada cerca de una pared, recibir daño y curarse. Comparar la respuesta visual con F8 en ambas posiciones. Queda pendiente una campaña completa con jugadores en equipos distintos.

La build final Windows x64 terminó con 0 errores y 485 advertencias de shaders. BuildReport atribuye 460 a ConvGeneric y las 25 restantes a shaders Hidden/Sentis.

Entrega `LineaDeRuptura-20261203.zip`, 255.173.233 bytes, 215 entradas verificadas por CRC. SHA-256 `af859dcc5fc1bae733cd9275c87ddc563690985c273abe7d272475e332ffe1cb`. Se extrajo a una carpeta separada y se arrancó el ejecutable con Mission04 en solitario. Fusion registró al jugador local. La integración de combate corresponde a `24e195f`. La build incluye el estado local de campaña y sala presente al exportar.
