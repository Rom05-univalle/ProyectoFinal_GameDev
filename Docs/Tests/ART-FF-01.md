# ART-FF-01 · Primera integración de Bombero

2026-11-19. Base `cf86992`. Blender 5.2.3 LTS, Unity 6000.5.6f1 y Fusion 2.1.3. Desarrollo y validación en el worktree `task/firefighter`.

## Arte

La segunda lámina se generó con ImageGen a partir de la imagen directa del autor. El prompt pidió conservar la camiseta azul de manga corta, el tirante oliva, el pantalón oscuro, el cinturón marrón y el hacha amarilla y roja. Añadió frente, perfil y espalda en pose A para modelar y dejó el hacha aparte. [Lámina](../../ArtSource/Characters/Firefighter/References/Firefighter_Turnaround.png).

Blender conserva ropa, partes de la anatomía, el rig y el hacha editables. El cuerpo y el hacha exportados tienen un material por malla. Se hornearon mapas de color y normal del cuerpo a 2048 y color del hacha a 512. Se cambió el horneado a CPU al confirmar que OptiX producía un albedo vacío en esta instalación.

La inspección Blender dio 38.122 triángulos del cuerpo y 480 del hacha, sin errores de QA ni solapamiento UV. La comprobación de piel reportó que todos los vértices tenían asignaciones y un máximo de cuatro influencias. Quedan como avisos de la malla fuente 23 vértices coincidentes y 60 pares de caras internas del cuerpo. El origen del hacha está en el agarre. Se revisaron siluetas, posición del tirante y color tras el horneado. [Modelo y hacha](Evidence/ART-FF-01/model.png) · [Vistas](Evidence/ART-FF-01/angles.png).

## Pruebas ejecutadas

- El avatar importado es Humanoid válido. La pelvis y el pecho conservan mapeo, con `Chest` explícito. Se verificaron 52 huesos vinculados y escala unitaria en el prefab.
- La suite de equipo pasó 23 casos y 218 comprobaciones, incluidas carga inicial con hacha, cambio y recogida.
- Desde Clases se equipó Bombero y se lanzó «Abrir paso» en difícil. Apareció con pistola en la ranura 1 y hacha equipada en la 2. Se vio el icono en el HUD.
- Un golpe con la entrada normal del ratón dejó a un infectado de prueba en 54 de 100 HP y al Bombero en 82 de estamina. Se observó la animación `BatSwingUpper` y el agachado `CrouchCentered` con el hacha visible.
- Tras una derrota preparada, «Reintentar» en difícil restauró 100 de salud y el hacha equipada.

- Prueba cooperativa entre el ejecutable anfitrión y Unity Play Mode. La compilación para Windows terminó con 0 errores y 491 advertencias. Entraron Granadero y Bombero. El cliente de Bombero apareció con el hacha, tenía autoridad de entrada y recibió del anfitrión el cambio de serie del golpe de 0 a 1. Se vio el golpe pesado en el cliente. [Cooperativo](Evidence/ART-FF-01/unity-coop.png).
- Tras preservar el orden original de los objetos de Unity en el diff, se volvió a importar y comprobar el avatar, el hacha en el prefab y el icono.

## Prueba del autor

Abre `Game` en la rama de Bombero y comienza en MainMenu. Equipa Bombero en Clases y mejoras. En «Abrir paso», prueba el golpe desde reposo y agachado, el cambio a pistola y la recogida. Revisa el agarre, la silueta al hombro y la sensación del hacha frente a machete y bate. [Decisiones de clase](../Tasks/CLASS-FIREFIGHTER-01.md).
