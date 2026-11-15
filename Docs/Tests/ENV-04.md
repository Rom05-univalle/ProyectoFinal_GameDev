# ENV-04 · Vegetación, disparos y salida sellada

2026-11-15, America/La_Paz. Base `4f2d86d`. ART-01A / FEEL-01 / MIS-AV-01A.

## Implementado

- Helechos, arbustos y hiedra cerca de muros y esquinas en los cuatro sectores, con vegetación de fondo. Mallas sin colisión que reutilizan los tres materiales del distrito. Fuente editable en Blender.
- Fogonazo breve en la boca del fusil y de la pistola. Cada representación del jugador observa el serial de disparo que ya se replica y lo consume una sola vez. El efecto vive 54 o 44 ms, respectivamente. Un disparo bloqueado entre cuerpo y cañón conserva el comportamiento anterior y no muestra el fogonazo al otro lado de la pared.
- La fase de sellado comienza cuando el equipo vivo está del lado seguro y alguien llega al punto de evacuación. Pausa los refuerzos y baja la persiana. Si un jugador vuelve hacia el patio, la hoja vuelve a subir. El cierre requiere el corredor despejado y la persiana asentada. Los infectados que quedan en el patio mantienen su estado y navegación.

## Comprobaciones

- Blender 5.2.3 en segundo plano. Se revisó una lámina del acceso y se comprobó escala unitaria, orientación y aristas manifold. La versión integrada contiene 15 mallas y 82.240 triángulos. El muestreo de integración se hizo con cámaras controladas en Play Mode.
- Play Mode desde Campaña individual. Se preparó el fusil y se avanzó un serial de disparo. Se verificó la activación del fogonazo por 54 ms, su apagado y la supresión en el caso bloqueado. La captura usa una cámara controlada y mantiene activo el destello un fotograma para revisarlo.
- Se colocó un infectado a cada lado de la persiana y se llevó al jugador a la evacuación. La hoja bajó y la partida siguió activa mientras el infectado interior seguía vivo. Al eliminarlo se alcanzó éxito; el infectado del patio siguió vivo con su NavMeshAgent activo.
- Prueba cooperativa dirigida con anfitrión en Play Mode y cliente Windows temporal. Con el cliente en el patio, la persiana siguió abierta. Al cruzar los dos, comenzó el sellado. Retroceder reabrió la persiana y volver a cruzar permitió sellarla y completar la misión. La build temporal tenía la primera variante visual del fogonazo. La revisión del fogonazo definitivo se hizo por separado en Play Mode. Console devolvió cero errores.

[Acceso](Evidence/ENV-04/acceso.png) · [Patio](Evidence/ENV-04/patio.png) · [Salida sellada](Evidence/ENV-04/salida-sellada.png) · [Fogonazo](Evidence/ENV-04/fogonazo.png)

## Pendiente

Medir FPS y revisar la vegetación, el brillo del fogonazo y el desenlace en una partida completa. Probar el tratamiento de sangre y decidir la continuidad narrativa del segundo nivel.
