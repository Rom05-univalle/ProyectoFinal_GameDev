# ART-PROPS-01 · Equipo de «Abrir paso»

2026-11-10, America/La_Paz. Arte propio del proyecto para Mission01. Blender 5.2.3 LTS y Unity 6000.5.6f1.

## Entrega

| Prop | Detalle | Triángulos | Materiales |
| --- | --- | ---: | ---: |
| Pistola | Corredera biselada, miras, estrías, guardamonte y boca hundida | 4 332 | 4 |
| Fusil | Culata, riel, cargador curvo, guardamanos oliva, cierre y boca hundida | 7 444 | 6 |
| Machete | Hoja perfilada con filo pulido, virola y empuñadura estriada | 1 396 | 5 |
| Botiquín | Carcasa roja, junta, cierres, asa, esquineros y placa en relieve | 1 996 | 4 |
| Bate | Madera torneada con veta longitudinal, grip encintado y bandas | 3 708 | 5 |

La [fuente Blender](../../ArtSource/Props/FieldEquipment.blend) conserva una escena editable por objeto y la textura de madera empaquetada. Los FBX estáticos y los materiales compartidos URP/Lit viven en [Art/Props](../../Game/Assets/_Project/Art/Props). La dirección es semirrealista, con detalle de malla, materiales de color, metalicidad y rugosidad y una textura propia para la veta del bate.

`Player.prefab` usa las mallas en mano y conserva los anclajes de cañón y apoyo. `WorldPickup.prefab` reutiliza los mismos FBX con una pose de descanso para las armas. Mission01 apoya sus recogibles fijos en banco o suelo. El bate está en el banco de armas como utilería. El equipo cuerpo a cuerpo del MVP sigue siendo el machete según el GDD.

## Verificación

- Blender se ejecutó en un proceso separado porque el editor abierto tenía una escena sin guardar. Se revisaron vistas lateral, superior y tres cuartos. El control geométrico final pasó en las cinco mallas, con cero bordes abiertos, caras degeneradas o solapamientos coplanares detectados. Los pivotes se conservan en el agarre o centro de montaje. Se comprobaron triángulos, dimensiones y materiales al reimportar los cinco FBX.
- En Play Mode desde MainMenu, se inició Campaña individual. Aparecieron doce recogibles con renderers activos. Se comprobó visualmente el banco, el botiquín y los modelos equipados en la iluminación de la escena.
- Se posicionó al jugador junto a los objetos mediante el controlador de red en Single y se llamó a la interacción existente. Recoger el fusil sustituyó a la pistola y dejó su modelo en el mundo. Recoger el botiquín aumentó el contador a uno. Cambiar al segundo espacio activó el modelo del machete. El fusil conservó el anclaje del cañón en el extremo del modelo.
- Unity importó los modelos con sus materiales remapeados y el editor reportó compilación correcta. La verificación fue dirigida y sin build. Quedan pendientes la partida completa del autor, revisar agarres durante todas las animaciones y la validación cooperativa del conjunto.

[Banco de armas](Evidence/ART-PROPS-01/unity-bench.png) · [Botiquín](Evidence/ART-PROPS-01/unity-medkit.png) · [Fusil equipado](Evidence/ART-PROPS-01/unity-rifle-play.png) · [Machete equipado](Evidence/ART-PROPS-01/unity-machete-play.png) · [QA geométrico](Evidence/ART-PROPS-01/blender-qa.json)

## Prueba del autor

Abre MainMenu y pulsa Play. En Campaña individual, revisa el banco del acceso y pulsa E cerca del fusil y del botiquín. Usa 1 y 2 para alternar las armas. Revisa lectura a distancia y agarres al apuntar, correr y recargar.
