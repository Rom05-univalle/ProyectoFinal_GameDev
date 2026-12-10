# Auditoría de superficies, refugios y caídas

9 de diciembre de 2026. Referencias MOV-01, AI-01 y QA-01. Ejecutada en Unity 6000.5.6f1 mediante Coplay.

## Método

Se inspeccionaron los colisionadores activos y sólidos de las cinco escenas. Desde `PlayerStart` se recorrió una cuadrícula 3D de 0,32 m con cápsula de radio 0,28 m y alturas de 1,80 m y 1,05 m. El muestreo usó la capa de colisión del mundo y Layer 2, pendientes hasta 45°, margen de apoyo de 0,06 m y resolución de escalón de 0,25 m. En los bordes, se probaron barridos horizontales, saltos con ápice de 1,114 m, posibles apoyos de hasta 1,45 m y encadenamientos de apoyos. El modelo de salto por segmentos aproxima el movimiento de juego.

Se verificó soporte hacia abajo. Las trayectorias sin apoyo o con más de 2,65 m de caída se registraron y se revisaron en su contexto. Para las superficies fuera de NavMesh se buscaron puntos de ataque próximos, a menos de 1,55 m en horizontal y hasta 1,45 m de desnivel, con `Linecast` en Layer 0. Se probó la campaña con las compuertas abiertas y se verificó por separado el puente levantado.

Los resultados finales reúnen 665.433 muestras transitables en cuatro alineaciones de la cuadrícula. Un hallazgo en la tabla agrupa muestras que comparten el nombre del colisionador de apoyo u origen. Los recuentos incluyen refugios a ras del suelo y caídas interiores además de superficies altas y huecos al vacío.

## Resultado por escena

| Escena | Refugios antes y después | Orígenes de caídas antes y después | Cambio persistente |
| --- | --- | --- | --- |
| Mission01 | 11 a 0 | 0 a 0 | Topes sobre barreras, banco, tarima, bombas y generadores. Sellos detrás del vehículo, en los laterales del hangar y detrás de carga del patio. |
| Mission02 | 2 a 0 | 6 a 0 | Sellos a ambos lados de la entrada al metro, detrás del generador del pasaje y junto al contenedor de salida. El segundo refugio apareció en el muestreo desplazado. |
| Mission03 | 0 a 0 | 0 a 0 | Se completó el bloqueo del techo sobre la puerta del vagón. |
| Mission04 | 2 a 0 | 6 a 0 | Guardas sobre las barandas y el mástil, rellenos bajo las escaleras de la torre y continuidad del bloqueo superior del vagón. Los seis orígenes daban al piso inferior, no al vacío. |
| Mission05 | 1 a 0 | 7 a 0 | Guardas en extremos de pasarela y barandas del atrio, rellenos bajo las escaleras y mayor altura de los bloqueos existentes en azotea y helipuerto. Los siete orígenes daban al piso inferior. |

La apertura del vestíbulo del metro conservó acceso a la rampa y al descanso inferior. Los molinetes ya tenían un colisionador continuo entre muros y techo. En las mismas configuraciones de compuertas, los colisionadores de Layer 0 coincidieron antes y después. Los colisionadores añadidos son cajas de Layer 2, sin renderer ni trigger. Se corrigieron únicamente las cinco escenas y se documentó la prueba.

## Navegación y Play Mode

- Se comprobaron cuatro posiciones de jugador en el inicio y en dos checkpoints de cada misión. Las 60 cápsulas quedaron libres, con apoyo en NavMesh.
- Las 15 rutas desde el inicio a checkpoints y evacuación dieron `PathComplete`. Entre los puntos de aparición enemigos se comprobaron 151 de 152 rutas hasta el inicio. El punto `Sp_Vest_4` de Mission03 quedó fuera de ese resultado en el NavMesh existente. El director comprueba la ruta hasta el equipo al elegir puntos para refuerzos.
- En Play Mode, la barrera existente del Viaducto bloqueó tres barridos de cápsula con el puente a −64°. Tras avanzar la fase a evacuación, la barrera se deshabilitó a 0° y los tres barridos cruzaron los 32 m sin colisión. La prueba conservó la geometría, la conexión y la lógica de la barrera.
- Console Unity dio cero errores o advertencias propios. Se vieron cinco avisos preexistentes `NoSubscription` del servicio de generación de Unity.

Queda la prueba manual de campaña con salto, voltereta y combate alrededor de los puntos reportados. El recuento de cero corresponde a los muestreos ejecutados.

## Pase adicional anti-parkour multipaso (9 de diciembre de 2026)

Tras detectarse en playtest de `Mission01` (`03 / PATIO`) que era posible usar props bajos (`Yard_AmmoPallet`, palés, barreras, bidones, escritorios y cajas) como trampolín para encadenar saltos hasta contenedores altos (`HeroContainer_0/2`, `Cargo barricade`, `Cargo barricade (Tank)` y muros perimetrales), se ejecutó una auditoría multipaso BFS (cuadrícula `0,45 m`, hasta `6` saltos encadenados, alcance horizontal `2,75 m` y vertical `+1,45 m`, cápsula agachada `1,05 m`) sobre los `3` sectores de las `5` misiones:

- Se añadieron `127` bloqueadores persistentes orientados (`AntiClimb_ParkourSeals`, Layer 2 `Ignore Raycast`, sin renderers ni voladizos): `Mission01`: `60`, `Mission02`: `21`, `Mission03`: `14` (incluida la baranda inclinada `StairCenterRailCol`), `Mission04`: `9`, `Mission05`: `23`.
- Ajuste anti-labio aplicado a los `127` volúmenes (`+1,5 cm` por lado cubriendo el borde exterior y continuos desde `minY` hasta `topY + 3,40 m` para impedir que la cápsula `r = 0,28 m` se pose en el labio superior al saltar). Verificado con simulación física `CharacterController` (`jumpImpulse = 7`, `gravity = -22`, empuje `5,4 m/s`) contra `AdvanceCoverA` (frente y esquina), `HoldCoverWest`, `Yard_AmmoPallet` y `HeroContainer_0`: `5/5` `finalY = 0,04`, `PERCHED = False`.
- Re-auditoría final en las `5` escenas: `REMAINING_CLIMBABLE = 0`, `blockedSpawns = 0`, `blockedPickups = 0` en `Mission01`–`Mission05`.
- Console Unity: `0` errores y `0` advertencias propias.
