# CLASS-PROGRESSION-02 · Especialidades y puntos

24 de noviembre de 2026. Windows, Unity 6000.5.6f1, Fusion 2.1.3. Pruebas dirigidas en Play Mode mediante Coplay desde MainMenu. Las capturas corresponden al juego renderizado.

## Compra y presentación

Se recorrieron los cuatro árboles con los botones de la escena. Cada compra exigió seleccionar el nivel y confirmar. Un perfil antiguo de Médico con Reserva de emergencia y 1.100 puntos abrió en N1, compró N2–N4 y terminó con 50. Las otras tres clases comenzaron en N0 con 1.200 y terminaron en N4 con saldo cero. Se comprobó la persistencia de la selección y los niveles al volver a entrar en Play Mode. Los estados y el texto se revisaron en [Médico a 1080p](Evidence/CLASS-PROGRESSION-02/medico-1080.png) y [Fusilero a 720p](Evidence/CLASS-PROGRESSION-02/fusilero-720.png).

[Opciones a 720p](Evidence/CLASS-PROGRESSION-02/opciones-720.png) abrió desde portada, mostró cuatro canales del mezclador y aplicó una sensibilidad de prueba de 1,6. Se devolvió al valor previo. El mismo prefab está vinculado al botón de opciones en pausa.

## Misión y resultados

Desde Preparación individual se entró con Fusilero N4. La autoridad inició el fusil con 30/90, dos cajas y multiplicador de duración de recarga 0,75. Una caída provocada en bomba B terminó el intento y abonó 75. Tras reintentar, el estado de victoria dirigido abonó 200 y llevó el saldo a 275. [Derrota](Evidence/CLASS-PROGRESSION-02/derrota-720.png) · [Victoria](Evidence/CLASS-PROGRESSION-02/victoria-720.png).

El Granadero N4 entró con dos cargas. Al mantener Q se activó la puntería y al soltarla quedó una carga, con reposición en marcha. Una instantánea dirigida de Normal conservó esa granada al reintentar desde bomba A. Caer dos veces en bomba B pagó 75 y luego 0. Abandonar el siguiente intento en el patio mantuvo el saldo en 75. En Difícil, reintentar tras caer en la misma etapa devolvió al inicio con 100 de salud, dos granadas y cero puntos reconocidos para el nuevo intento. Detener Play Mode en el patio antes de resultados conservó el saldo en 150. [Puntería del Granadero](Evidence/CLASS-PROGRESSION-02/granadero-720.png).

## Cooperativo con dos procesos

Dos copias aisladas del proyecto en el mismo equipo entraron en una sala de Photon desde MainMenu. El anfitrión eligió Médico N4 y el cliente Bombero N4. Los dos marcaron Listo y llegaron a la misión con su clase y nivel. El Bombero empezó con el hacha equipada. El anfitrión recibió sus golpes y la reducción de su estamina.

Se provocó la caída del Bombero y se sostuvo la entrada E del Médico mediante el proveedor de entrada de Fusion. A 3,6 m siguió caído. A 1,5 m el Médico completó la reanimación y ambos procesos leyeron 35 de salud para el Bombero. La duración configurada en la instancia del Médico fue 2,5 s y en la del Bombero 5 s. Con 20 de salud y un botiquín, el Médico terminó una cura con 90 de salud y cero botiquines. [Médico tras reanimar al compañero](Evidence/CLASS-PROGRESSION-02/cooperativo-medico.png).

En una segunda caída dirigida, el Bombero cayó en el acceso y el Médico en bomba B. Los resultados pagaron respectivamente 10 y 75 en sus propias clases. Ambos usaron «Volver al inicio» y llegaron a MainMenu. La consulta de Console devolvió cero errores en ambos procesos tras esa prueba. Al terminar se restauró el perfil local previo a las compras de prueba.

Las suites existentes de Granadero y equipo pasaron con el SDK incluido en Unity. Equipo ejecutó 23 casos y 218 comprobaciones. La prueba de reglas de Granadero cubrió costes, orden de compra, cargas, reposición, interrupción y límites de nivel.

## Repetir la prueba jugada

1. Abre MainMenu, elige una clase y revisa los cuatro nodos. Compra el siguiente, vuelve a Preparación y comprueba el equipo al iniciar.
2. En Normal, gasta recursos antes y después del checkpoint. Tras una derrota, contrasta la instantánea restaurada y los puntos ya reconocidos. En Difícil revisa la dotación inicial al reiniciar.
3. En sala, elige dos clases distintas y marca Listo en ambos clientes. Con un aliado caído, mantén E cerca de él. Comprueba la interrupción al separarte y la duración que indica el HUD del Médico N4.
4. Contrasta el saldo al abandonar antes de resultados y después de completar una misión. Cierra y abre para comprobar la persistencia.

Queda al autor completar «Abrir paso» sin preparar estados de prueba y valorar el ritmo por clase, la lectura de los iconos, el encuadre y la comodidad de reanimar bajo presión.
