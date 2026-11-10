# MVP-GEAR-02 · Munición, tiers e impacto

2026-11-10. Unity 6000.5.6f1, Blender 5.2.3 LTS, Photon Fusion 2.1.3. Mission01 «Abrir paso».

## Reglas del primer ajuste

- Inicio con pistola y machete. En el banco inicial, E recoge el bate o el fusil cercano y sustituye el arma activa. El arma anterior queda recuperable. 1 y 2 eligen qué espacio se sustituye. Pistola, machete y bate son Tier 1. Fusil es Tier 2. Tier 3 sigue por confirmar.
- Tres estaciones tienen cuatro cargas cada una. Con G se coloca una caja portátil por jugador. Tiene dos cargas compartidas y desaparece al agotarlas. E añade munición a la reserva de las armas de fuego en ambos espacios. La estación da hasta 36 balas de pistola y 60 de fusil por carga, y la caja da hasta 18 y 30. Límites de reserva de 72 y 150 respectivamente. Cargadores y cargas se conservan cuando la reposición no aporta munición. El checkpoint incluye las cajas disponibles del jugador y las cargas en el mapa.
- La cabeza tiene un collider en el hueso humanoide. Su impacto autorizado hace el doble de daño del arma de fuego. El machete hace 34 puntos con stamina y el bate 22. Aturdimiento de 0,42 y 0,85 s, con empuje nominal de 0,24 y 0,9 m respectivamente. El empuje depende del espacio libre y del NavMesh. Ambos cortan la preparación del ataque enemigo. La reacción usa Hit_Chest del paquete Quaternius ya acreditado en el proyecto.
- El HUD muestra silueta, arma activa, tier, cargador y reserva, dos espacios y controles de recursos. El texto de recogida indica cuál será el arma sustituida. La preparación indica el equipo de inicio.

## Comprobaciones

- La suite de equipo pasó con 21 casos y 195 comprobaciones tras verificar que las pruebas nuevas fallaban por las APIs aún ausentes. Incluye reemplazo por bate, tier y recarga de ambas reservas con límites.
- Dos props originales en [AmmunitionSupply.blend](../../ArtSource/Props/AmmunitionSupply.blend). Estación de 3 456 triángulos y caja de 2 012. QA geométrico sin errores. Imágenes revisadas en tres cuartos y materiales remapeados a URP en Unity.
- En Single se vieron las tres estaciones y el bate desde el inicio del tramo. Se comprobó el HUD con la pistola, y se cambió el machete por el bate conservando la pistola en el otro espacio y el machete recuperable en el mapa.
- En Single, usar una estación pasó de cuatro a tres cargas, con reserva de pistola de 8 a 44 y cargador de 12. Un comando de despliegue real en Fusion consumió la caja del jugador y generó dos cargas. Dos usos desde reserva 5 la subieron a 23 y 41 y la caja se retiró al agotarse.
- En el mismo infectado, la ruta de disparo autorizada produjo 28 de daño al cuerpo y 56 a la cabeza. Se disparó contra colliders reales con el punto de mira fijado para controlar la comparación.
- Un comando real de ataque activó Melee con machete y BatSwing con bate. El infectado entró en Impact con ambas armas. En suelo despejado se midieron 0,239 m de desplazamiento con machete y 0,895 m con bate. Se observó el aturdimiento activo durante el desplazamiento. La versión final mantiene visible la reacción al recibir varios ticks en un mismo cuadro.
- Un reintento desde una instantánea de prueba restauró el bate equipado, cero cajas transportadas y las dos cargas de una estación, tras alterar esos recursos.
- En laptop se conectaron el host en Unity y un cliente de una build Windows de verificación. Se observaron dos objetos con autoridades de entrada distintas. El host desplegó una caja. Al invocar la interacción del segundo jugador desde la autoridad del servidor, bajó a una carga, la reserva del segundo jugador pasó de 48 a 66 y la del host permaneció en 48. La build de red terminó con cero errores y advertencias. El ajuste visual final de Impact se verificó en Play Mode; el esquema de red se conservó.

## Evidencia y pendientes

[HUD inicial](Evidence/MVP-GEAR-02/hud-equipment.png) · [HUD con bate](Evidence/MVP-GEAR-02/hud-bat.png) · [Estación](Evidence/MVP-GEAR-02/SM_Prop_AmmoStation_three_quarter.png) · [Caja desplegable](Evidence/MVP-GEAR-02/SM_Prop_AmmoField_three_quarter.png)

Queda por jugar la misión completa con dos personas, observar desde ambos clientes y ajustar el balance de suministros y aturdimiento con el autor.
