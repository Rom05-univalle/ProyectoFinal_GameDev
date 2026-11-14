# UI-FLOW-02 · Botones y menú de misión

2026-11-14, America/La_Paz. UI-01, UI-03 y GEAR-01A. Unity 6000.5.6f1. Base `8910f90`.

- Las tres acciones de portada comparten 508 × 72, texto blanco y raya carmesí. Volver e Iniciar misión comparten 280 × 62. El fondo es gris cálido con hover granate apagado y foco gris diferenciado. Resultados usa la misma paleta.
- La pausa tiene dos columnas con acciones y un panel que alterna entre resumen y controles. Continuar recupera el control. Esc vuelve al resumen desde la guía y reanuda desde el resumen. Abandonar vuelve al inicio. Configurar aparece deshabilitado como pendiente. La simulación sigue activa.
- Se retiró «Nivel 1» del primer subtítulo. Se conserva la numeración en la ficha de preparación. El HUD identifica las dos ranuras con T1 o T2 y conserva el aviso al intentar llevar un segundo Tier 2.

## Verificación

- Play Mode desde MainMenu a 1180 × 664. Se probó Volver desde preparación, inicio de campaña individual, primer subtítulo «ABRIR PASO», apertura de pausa mediante la captura de entrada, Controles, retorno al resumen, Continuar y Abandonar misión. Se observaron las dos etiquetas T1 del equipo inicial. Los botones se invocaron desde Coplay. Falta comprobar físicamente Esc, hover y navegación por teclado, y repetir en panorámico y cooperativo.
- Suite Equipment. 22 casos y 211 comprobaciones aprobadas, incluido el rechazo del segundo fusil en ambas ranuras. La prueba previa de recogida autoritativa y aviso del cliente permanece en [MVP-GEAR-03](MVP-GEAR-03.md). Esta revisión cambia la presentación del tier.
- Console mostró cinco mensajes NoSubscription de Unity AI. No se observaron errores de UI o compilación en la consulta. Sin build.

[Principal](Evidence/UI-FLOW-02/principal.png) · [Preparación](Evidence/UI-FLOW-02/preparacion.png) · [Pausa](Evidence/UI-FLOW-02/pausa.png) · [Controles](Evidence/UI-FLOW-02/controles.png)
