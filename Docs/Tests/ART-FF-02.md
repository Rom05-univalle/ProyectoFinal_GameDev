# ART-FF-02 · Revisión de escultura de Bombero

21 de noviembre de 2026. Base de trabajo `01f0f8c`, rama `main`. La revisión se detuvo antes del horneado. La entrega jugable sigue en [ART-FF-01](ART-FF-01.md).

## Escultura y referencias

Se inspeccionaron las diez láminas de Bombero, Fusilero, Granadero y Ugeer. Para Bombero se trazaron el perfil del cráneo y la nuca, las secciones del torso y el volumen de brazos y manos. Se ajustaron el pantalón y sus bolsillos. El color de piel y de prendas incorpora detalle de la lámina del proyecto. Las colecciones de cuerpo y equipo conservan las piezas editables. [Referencia](../../ArtSource/Characters/Firefighter/References/Firefighter_Turnaround.png) · [Modelo anterior](Evidence/ART-FF-01/model.png) · [Escultura](../../ArtSource/Characters/Firefighter/Firefighter_Sculpt.blend) · [Render de uniforme](Evidence/ART-FF-02/uniforme.png).

Las botas tienen horma, puntera, caña, lengüeta, ojales, cordones, tacón y tacos con un hueco bajo el arco. Se midió el mínimo de cada bota en reposo en coordenadas de mundo, con resultado `Z = 0.0000 m` en ambos lados. [Detalle de perfil y suela](Evidence/ART-FF-02/boot.png).

## Revisión de poses

Se revisaron frente, perfil y espalda, rostro y nuca. Se corrigieron la unión de la nuca con la camiseta y una proyección de color incorrecta en la entrepierna. Se ejercitaron hombros, codos y rodillas con el rig de la escultura. [Silueta](Evidence/ART-FF-02/body.png) · [Rostro](Evidence/ART-FF-02/rostro.png) · [Nuca](Evidence/ART-FF-02/nuca.png) · [Brazos abajo](Evidence/ART-FF-02/brazos-abajo.png) · [Agachado](Evidence/ART-FF-02/agachado.png).

El primer ajuste de agarre orientó el hacha entre las manos y flexionó las falanges. El primer plano mostró dedos mal cerrados. En el segundo ajuste se ensanchó la mano en reposo, se orientó cada palma respecto al eje del mango y se flexionaron los dedos sobre su sección. La mano izquierda sigue demasiado cerca de la cabeza y las uniones entre palma y dedos aún se leen como piezas separadas. Se detuvo la iteración según la regla 16. [Pose completa](Evidence/ART-FF-02/agarre.png) · [Derecha](Evidence/ART-FF-02/agarre-Right.png) · [Izquierda](Evidence/ART-FF-02/agarre-Left.png).

La cota longitudinal de las falanges proximales de índice a meñique va de −0,2441 a −0,1893 m en la derecha, dentro del tramo de goma. En la izquierda va de +0,1591 a +0,2139 m. El punto más bajo de la cabeza está a +0,219 m. La diferencia de 5,1 mm entre cotas no mide la distancia tridimensional de la piel al filo. La alternativa para continuar es fijar un contacto superior explícito en el tramo amarillo, resolver el codo respecto a ese punto y retocar la continuidad de palma, pulgar y dedos en esa pose. [Mediciones en espacio local del hacha](Evidence/ART-FF-02/agarre.json).

## QA y Unity

La malla reunida tiene 43.894 triángulos, 52 huesos, cero vértices sin peso y un máximo de cuatro influencias. El mayor error de suma de pesos fue inferior a 0,00000005. La prueba `qa_check.py --profile game` **falló**. Detectó 294 pares de triángulos coplanares y 21.072 caras sin área en la UV de proyección activa. El desplegado del atlas de juego está pendiente. También señaló 16 vértices coincidentes y 54 pares de caras internas opuestas. [Informe completo](Evidence/ART-FF-02/qa.json).

Blender MCP confirmó 5.2.3 LTS. Coplay 10.3.0 seleccionó el proyecto Game en Unity 6000.5.6f1, leyó MainMenu y devolvió cero entradas de error al inicio. En el prefab existente, los cuatro avatares jugables eran Humanoid válidos con Chest. En los cuatro, la consulta de LeftToes devolvió null. La observación corresponde al elenco ya integrado.

Quedan pendientes la corrección del agarre, la QA sin errores, el atlas, los seis mapas PBR, el FBX y su round-trip. También quedan el ajuste persistente del prefab, la calibración de cabeza y sockets, y las pruebas individuales y cooperativas en Mission01. La revisión de producción de Fusilero, Granadero y Ugeer continúa después del Bombero.

## Reproducción

Desde la raíz, con Blender 5.2.3 disponible en PATH, regenerar la fuente de revisión y las láminas con el primer comando. El segundo vuelve a ejecutar la QA sobre la fuente guardada.

```powershell
blender -b --factory-startup --python-exit-code 1 -P Tools/Art/review_firefighter.py
blender -b ArtSource/Characters/Firefighter/Firefighter_Sculpt.blend -P .agents/skills/blender-asset-qa/scripts/qa_check.py -- --profile game --objects Firefighter_Body
```

El resultado de QA se lee en el campo `pass` del JSON. Para revisión visual, abrir la escultura o las capturas vinculadas arriba.
