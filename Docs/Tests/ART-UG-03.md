# ART-UG-03 · Poses de Ugeer y botones del menú

2026-11-16. Pruebas en Unity 6000.5.6f1 con Coplay. Se cargó Mission01 desde MainMenu y se compararon el maniquí gris y Ugeer en el mismo punto del acceso. Las comparaciones usaron equipo y entradas controladas en memoria. Las capturas de detalle usan una cámara temporal de diagnóstico.

## Poses

El FBX incluía Chest entre Spine y Neck. El autoasignado del Avatar Humanoid de Ugeer omitía Chest. Se añadió al mapa del importador y se verificó que Unity conservó un Avatar válido. La postura de fusil usa el centro real de la cantonera como referencia, adelanta el hombro de apoyo y comprueba el alcance de los dos brazos. El agachado estático mezcla el clip con su espejo y apoya ambas botas mediante IK sobre el suelo. Los golpes de Ugeer usan la capa superior con el clip existente y la postura de locomoción en la capa base.

| Prueba dirigida | Resultado |
| --- | --- |
| Fusil de pie, avance de la boca respecto al hombro derecho | Ugeer 78,6 → 88,5 cm. Maniquí gris 88,9 cm. La palma de apoyo llegó al punto de la empuñadura en la posición medida. |
| Fusil agachado, avance de la boca | Ugeer 69,7 → 87,7 cm. Palma en el guardamanos y dirección de boca alineada con el objetivo en la toma. |
| Agachado quieto | La inclinación lateral pasó de 15,2° a 5,5° en valor absoluto. Ambos tobillos quedaron a 12,2 cm de altura en el punto plano probado y las plantas quedaron paralelas al suelo. |
| Fotograma del golpe | La inclinación del eje pelvis–hombros pasó de unos 11° hacia delante a unos 3° en las tomas del machete y del bate. La capa base siguió en reposo en las tomas. |

[Agachado anterior](Evidence/ART-UG-03/antes-ugeer-agachado-frente.png) · [Agachado revisado](Evidence/ART-UG-03/revision-ugeer-agachado-frente.png) · [Fusil de pie](Evidence/ART-UG-03/revision-ugeer-fusil-perfil.png) · [Maniquí gris](Evidence/ART-UG-03/revision-gris-fusil-perfil.png) · [Fusil en cuclillas](Evidence/ART-UG-03/revision-ugeer-agachado-fusil-perfil.png).

[Machete](Evidence/ART-UG-03/revision-ugeer-machete-perfil.png) · [Bate](Evidence/ART-UG-03/revision-ugeer-bate-perfil.png).

El barrido de apuntado evaluó ocho combinaciones de postura, giro e inclinación. Incluyó hasta 20° hacia arriba, 35° hacia abajo y un giro de 30°. Una vez asentada la cámara, la separación de la palma fue de 0 a 5 mm. La alineación del cañón con su objetivo redondeó a 1,000 en las ocho muestras.

## Combate del acceso

Dos recorridos desde MainMenu con entradas dirigidas por el lector de juego. Se mantuvieron las oleadas normales. Fusil y bate se recogieron en el banco con E. Pistola y machete se probaron con el equipo inicial. En ambos recorridos se observó `CrouchWalk`, se disparó desde cuclillas, se recargó y se volvió a estar de pie para el golpe.

- Fusil, impacto al cuerpo a 7,4 m y cargador de 30 → 29 → 30. El bate golpeó al infectado con `BatSwingUpper` activo y `Idle` en la base. [Disparo de fusil](Evidence/ART-UG-03/juego-final3-fusil-impacto.png) · [Bate](Evidence/ART-UG-03/juego-final3-bate-impacto.png).
- Pistola, impacto al cuerpo a 7,5 m y cargador de 12 → 11 → 12. El machete golpeó al infectado con `MeleeUpper` activo y `Idle` en la base. [Disparo de pistola](Evidence/ART-UG-03/juego-machete3-pistola-impacto.png) · [Machete](Evidence/ART-UG-03/juego-machete3-machete-impacto.png).
- Se revisó la transición a caminar agachada. La corrección de botas actúa sobre el agachado en reposo. [CrouchWalk](Evidence/ART-UG-03/juego-final3-caminar-agachada.png).

## Menú

Los cuatro botones de portada midieron 514,56 × 63,72 unidades de Canvas y compartieron el mismo color normal. Un evento Abajo desde Campaña cooperativa llevó el foco a Clases y mejoras. Equipar, Comprar y Volver midieron 416,64 × 76,69 en Clases. Iniciar misión, Volver y Ver clases y mejoras tuvieron esa misma medida en Preparación. Se probó abrir Clases, volver, entrar a Preparación y cargar la misión.

[Portada](Evidence/ART-UG-03/ui3-portada.png) · [Clases](Evidence/ART-UG-03/ui3-clases.png) · [Preparación](Evidence/ART-UG-03/ui3-preparacion.png).

Console devolvió cero errores en la consulta de la prueba final. Quedan la aceptación jugada del autor, el deslizamiento de pies en movimiento y la comprobación cooperativa.
