# MVP-GEAR-03 · Un Tier 2 por jugador y ajuste del bate

2026-11-14, America/La_Paz. GEAR-01A, COM-02 y ANIM-01A. Base `4d6eabc`. Unity 6000.5.6f1 y Fusion 2.1.3.

## Cambios

- La recogida autoritativa comprueba el espacio que se conserva. Admite dos Tier 1 y cambiar un Tier 2 por otro en su mismo espacio. Si se intentaría llevar dos Tier 2, el objeto sigue disponible y el aviso del HUD señala si se debe pulsar 1 o 2.
- El bate pasa de 22 a 30 con stamina y de 10 a 15 sin ella. Conserva el clip BatSwing con mezclas de entrada y salida de 0,10 s y 0,19 s. El empuje nominal sigue en 0,9 m con aturdimiento de 0,85 s. Fusion aplica los pasos del empuje con desaceleración y comprueba NavMesh y obstáculos por tick. El machete conserva su daño, aturdimiento y distancia nominal.

## Comprobado

- Suite Equipment. El caso nuevo reprodujo el fallo previo, que aceptaba el segundo fusil. Después pasaron 22 casos y 211 comprobaciones. Se verificó rechazo en ambos espacios, conservación de inventario y munición y sustitución de fusil por fusil.
- Play Mode individual desde MainMenu. Dos fusiles preparados mediante el spawn de recogibles de MissionDirector. Con fusil y pistola, el aviso indicó pulsar 1 para sustituir el fusil. La interacción de MissionDirector devolvió None, el segundo fusil quedó disponible con su munición y el equipo permaneció igual. Al seleccionar el espacio del fusil, el nuevo quedó equipado con 9/19 y el anterior cayó al suelo con 7/23.
- En el acceso, contra un infectado preparado a 1,35 m, un comando de ataque por la ruta de input y el tick de Fusion activó BatSwing, redujo salud de 90 a 60, activó Impact y desplazó al objetivo 0,816 m en el NavMesh del punto de prueba. Se observó la salida de BatSwing. La Console mostró únicamente mensajes NoSubscription de Unity AI.
- GDD exportado con la regla Tier 2 y el daño actualizado. La página 12 se verificó por extracción y render.
- Dos procesos en laptop. Host en el editor y cliente en la build de esta revisión. Ambos conectaron y el cliente mostró el aviso al tener fusil y machete. Desde la autoridad del host se invocó la interacción para el jugador remoto. Con el machete seleccionado devolvió None y el fusil siguió en el suelo. Con el fusil seleccionado devolvió Pickup y el cliente mostró 9/19. El host conservó la pistola. La prueba no confirma las pulsaciones de teclado del cliente ni el bate en red. Build local en `Game/Builds/GearVerify`, con 0 errores y 488 advertencias.

## Prueba del autor

Desde MainMenu, abre Campaña individual. Al encontrar otro fusil, prueba E primero con el Tier 1 equipado y luego con tu fusil equipado. Con el bate, prueba un infectado en suelo libre y cerca de una pared. Revisa anticipación, contacto, empuje, vuelta a la pose de reposo y daño al agotar la stamina. La sensación de fluidez y el balance quedan para aprobación humana.

En cooperativo, repite la recogida con controles desde ambos procesos y observa el golpe y empuje desde la vista del compañero. La prueba PC/laptop y la partida completa siguen abiertas.
