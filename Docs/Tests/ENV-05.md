# ENV-05 · Entradas fúngicas integradas al pavimento

Base `3e97195`. ART-01A / MIS-AV-01A. Blender 5.2.3 y Unity 6000.5.6f1.

## Implementado

- Las 29 entradas tienen geometría de grieta de escala y orientación variadas. El surco oscuro a ras del piso le da profundidad al conjunto. Las placas levantadas muestran cantos y árido. Raíces ramificadas y repisas fúngicas con material inferior propio nacen junto a los bordes. Se retiró de la vista la decoración de los 15 montículos anteriores.
- Se añadió hiedra en paños de fachada, helechos en zócalos y hojas pequeñas junto a algunas grietas. El conjunto queda agrupado por sector y material. Las UV son de proyección repetible. El arte conserva el suelo continuo y las posiciones de aparición existentes. Se desplazó ligeramente una grieta decorativa de la galería para darle margen al contenedor cercano.

## Comprobado

- Blender en segundo plano. La versión final tiene 32 mallas y 108.914 triángulos compartidos entre los cuatro sectores. La comprobación geométrica encontró escala unitaria, aristas manifold y ninguna cara degenerada ni isla invertida. Se revisó una lámina de la primera iteración y se reencuadró el acabado final bajo la iluminación de Unity.
- Play Mode desde MainMenu. Las 29 referencias tenían suelo y un punto en NavMesh dentro del radio de 1,1 m usado por el director. Las nuevas mallas tienen cero colliders.
- Con posiciones y etapas preparadas, el director generó dos infectados en cada una de `Advance`, `PowerA`, `Yard` y `Evacuate`. Los ocho iniciaron sobre NavMesh. Console devolvió cero errores.

[Detalle en el acceso](Evidence/ENV-05/grieta-detalle.png) · [Galería](Evidence/ENV-05/galeria.png) · [Patio](Evidence/ENV-05/patio.png) · [Vegetación de los muros](Evidence/ENV-05/vegetacion.png)

## Pendiente

Revisar la lectura a distancia de combate durante el recorrido completo y medir el coste de render con una horda.
