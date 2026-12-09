# Refugios, aparición y espectadores

8 de diciembre de 2026. Referencias NET-02, MOV-01 y AI-01.

## Refugios y aparición

- Avenida cortada. Se sellaron los extremos del hueco entre el autobús y la barrera. Se cerró el espacio detrás del generador del pasaje y se corrigieron las superficies de apoyo sobre los equipos del paso y la plaza del metro.
- Viaducto roto y Línea subterránea. Se ajustó la altura de los bloqueos sobre los vagones para despejar sus interiores y se revisaron los equipos cercanos. La cuarta posición del Viaducto antes coincidía con un bloqueo sobre los asientos. Ahora las cuatro quedan del lado transitable y tienen ruta al andén.
- Núcleo de laboratorio. Se cerraron los refugios sobre los servidores, detrás de la torre de ventilación y en los bordes de azotea y helipuerto. En Abrir paso se revisó también el generador de acceso.
- Un infectado que queda cerca con un obstáculo de por medio sigue buscando un camino de ataque. Los golpes conservan la comprobación de línea de visión.

En Unity se verificaron 40 posiciones mediante NavMesh y cápsula en las escenas. Esto cubre el inicio y el checkpoint del segundo sector de cada misión, con sus cuatro plazas. En una partida con cuatro clientes, el Viaducto colocó los cuatro personajes dentro del vagón, con cápsulas libres y ruta completa al andén. El cuarto apareció en `(6.49, 0.16, 0.50)`. Queda intentar saltar y rodar en cada sitio reportado durante las oleadas y recorrer a pie la salida del vagón.

## Entrada durante la misión

Un anfitrión en Play Mode inició el Viaducto y un cliente Windows se conectó después con el código de la sala. Se verificaron dos conexiones, un único personaje y la sala abierta. Se simuló el éxito y se ejecutó la acción de siguiente misión. La misma sesión volvió a la sala con Núcleo de laboratorio seleccionado, dos clases distintas y ambos jugadores por confirmar. Se comprobó que una clase duplicada bloquea la confirmación de listo y el inicio. Tras confirmar la preparación por diagnóstico de prueba, se inició Núcleo de laboratorio y se verificó que los dos jugadores tenían personaje.

La vista se revisó en Play Mode a 1920 × 1080 en estado de espectador, siguiendo al otro cliente con el mensaje de espera visible y los paneles de salud y arma ocultos. Queda comprobar el cambio de cámara con varios compañeros desde un cliente con imagen y el recorrido completo de una misión en dos equipos.

Para probarlo, inicia el Viaducto desde una sala con una plaza libre. Después conecta otro cliente con el mismo código. El nuevo cliente debe seguir a un operador sin controlar personaje. Al elegir la siguiente misión desde los resultados, los dos deben volver a la misma sala. El nuevo jugador puede elegir su clase y marcar listo. Si el anfitrión reintenta la misión actual, el recién llegado sigue como espectador.
