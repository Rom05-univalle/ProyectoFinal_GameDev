# GR-ABILITY-01 · Granada del Granadero

2026-11-19. Primer incremento de CLASS-01A. Unity 6000.5.6f1 con Coplay, Fusion 2.1.3 y Blender 5.2.3 LTS.

## Arte e integración

El modelo se creó para el proyecto. La [fuente Blender](../../ArtSource/Props/Grenade.blend) conserva las piezas y los biseles editables. Blender reportó 2756 triángulos evaluados, sin errores de geometría. Se aceptaron 14 n-gons de caras planas en la fuente editable. El FBX reimportado conservó 2756 triángulos y una altura de 13,4 cm. Se revisaron cuatro ángulos y la malla, y se vio el modelo equipado en Unity. La explosión usa destello, luz, brasas, polvo y un sonido espacial original.

[Modelo](Evidence/GR-ABILITY-01/grenade.png) · [Preparación y arco](Evidence/GR-ABILITY-01/aim.png) · [Explosión](Evidence/GR-ABILITY-01/burst.png) · [Explosión en cliente remoto](Evidence/GR-ABILITY-01/coop-burst.png)

## Comprobaciones ejecutadas

| Caso | Observado |
| --- | --- |
| Reglas y compra | La suite de Granadero pasó. En Play Mode, desde Clases y mejoras, un perfil anterior con 2300 monedas compró 300, 400, 600 y 1000 en orden. Terminó con nivel 4 y saldo cero. El botón de compra quedó inactivo y el saldo de Médico coincidió con el inicial. |
| Lanzamiento individual | Se entró a «Abrir paso» desde MainMenu. Mantener Q mostró la granada y el arco truncado por el escenario. Al soltar Q se observó anticipación, desplazamiento y detonación. El contador pasó de 2 a 1 y el arma volvió a la mano. |
| Daño y nivel 4 | Se colocaron dos infectados inmóviles de 100 HP cerca del punto de detonación sobre NavMesh. El expuesto quedó con 44,82 HP e interrumpido. El de detrás de una cobertura preparada conservó 100 HP. |
| Reposición | Se comprobaron las cargas iniciales de los niveles 0–4. Con el temporizador acortado para la prueba, las cargas subieron de 1 a 2 y de 2 a 3. Al tope el temporizador quedó en cero. |
| Reintento | Se prepararon cargas y tiempo distintos de los del checkpoint y se provocó una derrota. En normal, «Reintentar» restauró una carga y unos 72 s. En difícil inició con dos, unos 120 s y el checkpoint desactivado. |
| Cobro | Se preparó el estado terminal de éxito. Pagó 150 en normal y 225 en difícil, para 375 acumuladas. Volver a aplicar el recibo normal pagó cero. La derrota pagó cero. |
| Cooperativo | Anfitrión Windows y cliente en Play Mode, ambos de la misma revisión funcional en la laptop. Granadero llevó su nivel 4 desde el perfil a la sala. Se preparó y lanzó con la entrada del cliente sin autoridad de estado. El cliente recibió el proyectil, su movimiento y la detonación. El contador pasó de 2 a 1. Ambos jugadores conservaron 100 HP. |
| Regresión | La suite de equipo pasó con 22 casos y 211 comprobaciones. |

La build de diagnóstico para los dos procesos terminó con cero errores y 494 advertencias. Una importación de assets durante una sesión previa vació la tabla de prefabs del cliente. La repetición con procesos nuevos conservó los cuatro prefabs registrados y reprodujo el lanzamiento. Falta un recorrido cooperativo completo con cobro al final y prueba entre equipos físicos separados.

## Prueba jugable del autor

1. Abre MainMenu y entra a Clases y mejoras. Equipa Granadero. Completa misiones para ganar sus monedas y compra un nivel a la vez.
2. Con nivel 1, mantén Q y compara el arco mirando a un espacio abierto y a una pared. Suelta Q. Revisa pose, rebote, visibilidad y mezcla de la explosión con música y armas.
3. Con nivel 3, gasta una carga y comprueba la reposición. Repite desde un checkpoint normal y luego en difícil. Con nivel 4, usa la explosión para cubrir una retirada sin perder al compañero de vista.
4. Comprueba ritmo y recompensas con un recorrido completo. Prueba el efecto en las defensas de galería y patio.
