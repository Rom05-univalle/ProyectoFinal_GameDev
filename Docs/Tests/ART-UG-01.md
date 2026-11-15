# ART-UG-01 · Ugeer en Blender y Mission01

2026-11-15. Validación dirigida en laptop con Blender 5.2.3 LTS y Unity 6000.5.6f1. Trabajo en la ventana visible de Blender mediante Blender MCP. Importación y Play Mode mediante Coplay.

## Modelo, materiales y deformación

- Fuente editable [Ugeer_Medic.blend](../../ArtSource/Characters/Ugeer/Ugeer_Medic.blend) y [FBX](../../ArtSource/Exports/Ugeer_Medic.fbx). La fuente conserva las tres hojas del autor, los objetos de construcción, el rig, los mapas empaquetados y la acción `Ugeer_QA_extremos`. Unity importa una copia del mismo FBX.
- Se revisaron mandíbula, pómulos, nariz, párpados y labios. El cuello entra en la cabeza y comparte peso con ella en la unión. Los muslos y pantorrillas ganaron volumen. La camiseta entra en la cintura del pantalón y la parte alta de ambas prendas sigue la pelvis. Se elevó el cinturón con el equipo que depende de él.
- Cycles volvió a hornear Albedo, Normal, Roughness y AO a 2048 × 2048. Unity usa URP/Lit, suavidad en alfa derivada de Roughness y un material translúcido para el visor.
- La malla de cuerpo y equipo tiene 72.436 triángulos y el visor 368. Se revisaron 223 piezas cerradas sin normales invertidas, aristas no manifold, caras degeneradas, UV de área cero ni vértices sin peso. Máximo dos pesos por vértice y suma unitaria con tolerancia de 0,000001. Este muestreo no mide todos los solapes de UV.
- El FBX reimportado en Blender conservó los dos meshes, 52 huesos y escala unitaria. Unity lo importó con Avatar Humanoid válido. Se revisaron pose neutra, hombros elevados y flexión de cadera y rodilla en los fotogramas 1, 12 y 24. Se cerró la abertura visible de la cintura. El acabado sigue estilizado y aún hay pliegues rígidos en algunas poses extremas.

## Play Mode

En MainMenu, entrar a campaña individual, abrir «Abrir paso» y equipar Médico en Clases. Iniciar y comprobar que el jugador usa `Visual Ugeer`. Para la secuencia dirigida se mantuvo la simulación de Mission01 y se enviaron los comandos por la entrada que lee Fusion, con oleadas aplazadas y equipo preparado en memoria.

- El control conserva los estados de `MannequinGameplay.controller` y los parámetros `MoveRate`, `ActionRate` y `ReloadRate`. Medic activa Ugeer y sus anclajes visuales. La guía general del juego está en [MVP_RESUME](../MVP_RESUME.md).
- Con el fusil, la pose calcula un alcance compartido entre las muñecas, orienta la palma de apoyo y alinea la boca con el objetivo. Al recargar, baja el fusil y lleva la mano izquierda hacia el cargador y la cartuchera. Se corrigió la orientación neutra de la cabeza de Ugeer al apuntar y al agacharse.
- Prueba de alcance estática con apuntado recto, ±20° y ±45° de pie, y recto y ±20° en cuclillas. La muñeca de apoyo terminó a menos de 1 mm de su anclaje en los ocho casos, frente a separaciones de hasta 21,3 cm con la primera solución solo axial. El producto escalar entre el cañón y el vector al objetivo fue de 0,999 a 1,000. Se revisaron las tomas sobre el hombro en recto y en inclinación. La medida de muñeca no garantiza el contacto de todos los dedos.
- La pistola bajó de 11 a 10 balas y volvió a 12 al recargar. El fusil bajó de 29 a 28 y volvió a 30. Se observaron `Fire`, `Reload`, `Melee`, `BatSwing`, `Heal`, `HitReaction`, `Down` y `Dodge`. El botiquín consumió una unidad y subió la salud de 53 a 98. Cambiar al machete canceló la recarga del fusil. Recibir daño durante la cura ocultó el prop y conservó el botiquín.
- La secuencia de locomoción observó `Idle`, `Walk`, `Run`, `Crouch`, `CrouchWalk`, `JumpStart`, `Jump` y `Land`, con un máximo de Y de 1,084 m en el salto probado. Al cambiar temporalmente la clase a Combatiente en memoria se activó el maniquí y quedó oculto Ugeer.
- Console devolvió cinco errores de suscripción del servicio Unity AI y cero errores del juego en la consulta final. La suite externa de equipo no se pudo iniciar por falta del SDK de .NET. Munición, recarga y cambio de equipo se comprobaron en Play Mode.
- Para repetir a mano, probar caminar, correr, agacharse, saltar y usar Alt. Disparar con pistola y fusil y recargar con R. Probar el fusil de pie y en cuclillas mirando arriba, recto y abajo. Cambiar a machete con 2 durante la recarga, recoger el bate, golpear con cada arma y usar H tras perder salud. Recibir daño al curarse y comprobar que vuelve el arma y queda el botiquín.

## Evidencia

- [Frente](Evidence/ART-UG-01/blender-frente.png) · [Perfil](Evidence/ART-UG-01/blender-perfil.png) · [Espalda](Evidence/ART-UG-01/blender-espalda.png) · [Equipo](Evidence/ART-UG-01/blender-detalle.png).
- [Rostro tres cuartos](Evidence/ART-UG-01/blender-rostro.png) · [Mandíbula de perfil](Evidence/ART-UG-01/blender-mandibula.png) · [Hombros](Evidence/ART-UG-01/blender-hombros.png) · [Flexión de piernas](Evidence/ART-UG-01/blender-flexion.png).
- [Acceso](Evidence/ART-UG-01/unity-acceso.png) · [Fusil](Evidence/ART-UG-01/unity-fusil.png) · [Recarga](Evidence/ART-UG-01/unity-recarga-fusil.png) · [Apuntado alto](Evidence/ART-UG-01/unity-fusil-inclinado.png) · [En cuclillas](Evidence/ART-UG-01/unity-cuclillas.png) · [En cuclillas e inclinado](Evidence/ART-UG-01/unity-cuclillas-inclinado.png).
- [Voltereta](Evidence/ART-UG-01/unity-dodge.png) · [Machete](Evidence/ART-UG-01/unity-melee.png) · [Bate](Evidence/ART-UG-01/unity-batswing.png) · [Botiquín](Evidence/ART-UG-01/unity-heal.png).

## Pendiente

Validación visual del autor, revisión minuciosa del contacto mano–equipo en todos los encuadres y prueba cooperativa. Queda ajustar los ciclos de locomoción para eliminar el deslizamiento. En las 99 muestras de la fase 0–0,2 de Walk en suelo plano y a más de 3 m/s, el tobillo izquierdo avanzó el 58 % del recorrido de la raíz. La altura baja y estable del tobillo en esa ventana señala el apoyo aparente. Cambiar solo la cadencia aumentaría demasiado la frecuencia de pasos. Los clips base retargeteados siguen disponibles para esa revisión.
