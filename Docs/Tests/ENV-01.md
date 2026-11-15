# ENV-01 · Distrito industrial de «Abrir paso»

2026-11-14, America/La_Paz. ART-01A / MIS-AV-01A. Base `3affefe`. Blender 5.2.3 LTS y Unity 6000.5.6f1.

- Fuente editable IndustrialDistrict.blend. Las mallas añaden naves, ventanas, silos, chimeneas, terreno más allá del perímetro, cubierta elevada sobre el acceso, tuberías y detalles de galería, vegetación en muros, árido junto al patio y persiana de evacuación. Los 22 renderers agrupan mallas por sector y material.
- Materiales URP/Lit y texturas procedurales propias de cemento, asfalto y normal de árido. Cielo panorámico cubierto, niebla de distancia y cinco luces cálidas bajo la cubierta del acceso. Se desactivó el render de las marcas de guía amarillas. El marcador del HUD sigue señalando los objetivos.
- Colliders de refuerzo en el perímetro, hombros entre sectores y losa inferior de seguridad. Se conservaron el NavMesh existente, las compuertas y los puntos de interacción. El cambio pertenece a Mission01.

## Comprobaciones

- En Blender se verificaron aristas manifold, orientación y caras degeneradas en las mallas antes de exportar. QA detallado de la persiana sin errores. El análisis aislado de cubierta y piezas murales detectó islas separadas de la geometría existente, que se monta en Unity. Se acercaron marcos y rejillas a sus muros y se revisaron las vistas finales en Unity. Las UV de proyección repiten las texturas de superficie.
- Play Mode desde MainMenu, Campaña individual, Nivel 1. El jugador quedó sobre el suelo a 0,02 m en el inicio. Se muestrearon 3.950 rayos laterales y de retorno a cinco alturas, sin huecos en esas muestras. Se comprobó suelo en 179 puntos del eje central.
- Se colocó al jugador cerca del borde este de los cuatro sectores y se inyectaron carrera lateral y salto por la entrada normal. Los máximos finales en X fueron 8,50, 11,51, 19,51 y 11,51 m respectivamente. El jugador quedó dentro. Se calcularon cinco rutas completas de NavMesh entre inicio, panel, bombas, despacho y evacuación con el recorte de las compuertas temporalmente desactivado. Se restauraron los obstáculos antes de salir.
- Console devolvió cero errores. Se revisaron cuatro cámaras controladas. Sin build, partida completa ni medición de FPS.

[Acceso](Evidence/ENV-01/sector-0.png) · [Galería](Evidence/ENV-01/sector-1.png) · [Patio](Evidence/ENV-01/sector-2.png) · [Evacuación](Evidence/ENV-01/sector-3.png)

## Pendiente

Partida completa del autor. Comprobar la lectura de recogibles y paneles con la nueva luz, recorrer esquinas con esquiva, y observar rendimiento y persecución cooperativa. La muestra de rayos y saltos no cubre todas las trayectorias posibles. El distrito sirve como primera referencia de ambientación. Queda margen para variar fachadas y aumentar el detalle visual cerca del jugador.
