# POLISH-01 · Daño y navegación de campaña

2026-11-14, America/La_Paz. Unity 6000.5.6f1. Base `ce41828`.

- Campaña individual y cooperativa abren un selector persistente. Nivel 1 abre la preparación de Abrir paso. Nivel 2 se muestra en desarrollo y queda deshabilitado. Los botones de retorno conservan la navegación por pantallas.
- La pausa usa un velo translúcido de pantalla completa con las acciones alineadas a la izquierda. Conserva el resumen, los controles y Configurar pendiente. La simulación sigue activa.
- El jugador reutiliza Hit_Chest de Quaternius en la máscara UpperBodyGrip. Ante daño no letal muestra una reacción de unos 0,29 s. La esquiva y el ataque cuerpo a cuerpo tienen prioridad. La reacción se deduce de la salud replicada en presentación y no modifica movimiento, daño ni autoridad.

## Verificación

Compilación correcta. En Play Mode individual se abrió el selector, se comprobó que Nivel 2 no era interactivo, se avanzó a preparación, se volvió al selector y se cargó Mission01. Se tomaron capturas a 1180 × 664. Se aplicaron 12 puntos de daño controlado con el jugador en reposo. Salud bajó de 100 a 88, se observó HitReaction sobre Idle y se confirmó la salida del estado. Console devolvió cero errores.

Queda probar un ataque real del infectado durante carrera y apuntado, el gesto desde el cliente remoto y el recorrido cooperativo del selector. Sin build.

[Selector](Evidence/POLISH-01/niveles.png) · [Pausa](Evidence/POLISH-01/pausa.png)

## Foco inicial

FrontEnd deja sin selección la portada, los niveles y la preparación. El foco se activa al navegar con la acción Move del EventSystem. En Play Mode se comprobó selección nula al abrir y volver entre las pantallas y recuperación del foco con una flecha simulada.
