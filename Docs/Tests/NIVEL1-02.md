# NIVEL1-02 — Galería de servicio y patio de carga

Fecha 2026-11-08. Tareas MIS-AV-01A, MIS-02B, AI-01A y CHECK-01. Objetivo del autor: un nivel más grande y elaborado, con 10–15 minutos como meta de partida. El recorrido incorpora acceso, galería de dos bombas, patio de carga y evacuación. El extremo está a 168 m del inicio en Z. La defensa original dura 45 s, la puesta en marcha 105 s y despacho 85 s. Los tiempos y la densidad de encuentros son parámetros de este pase.

## Cambios

- Fusion publica el transform del infectado desde el avance interno del NavMeshAgent. La navegación conserva su posición independiente y se ancla con Warp al aparecer. Se conservan las animaciones de infectado y la velocidad nominal de 4.1 m/s.
- El director rechaza puntos a menos de 9 m de cualquier jugador vivo y candidatos dentro de su cono aproximado con línea visual despejada. Busca otro punto o espera. El filtro usa pose y vista simuladas, por lo que el encuadre real de cámara aún se debe revisar. Las raíces señalan zonas de ingreso. Los infectados recorren el nivel desde ahí.
- Se amplió el NavMesh y se prepararon tres compuertas con recorte dinámico. Bombas A y B, control de despacho, defensas, rifles y botiquines de reserva. Los paneles tienen prioridad sobre recogibles cercanos. Normal recupera el último checkpoint de acceso, galería o patio. Difícil vuelve a la entrada.
- Módulos propios Blender con UV y cuatro texturas originales: muro, losa, contenedor acanalado, bomba y colonia fúngica. Grúa propia modelada y exportada por MCP de Blender. Fuentes editables en ArtSource/Environment y FBX/PNG/materiales en ServiceKit. Materiales revisados y mallas reimportadas mediante MCP. QA de grúa sin errores, UV apiladas intencionalmente para material repetido, base enterrada 4.7 cm para evitar separación visual. La galería techada y el patio abierto usan módulos, con señales, iluminación y pintura de ruta.

## Comprobación en Play Mode

Se condujo al jugador desde la entrada con comandos simulados normales, sin teletransporte en la persecución. Antes, un infectado reportaba 4.1 m/s pero su cuerpo avanzó aproximadamente 0.8 m/s. Después, dos muestras a 0.20 s mostraron aproximadamente 0.82 m de avance real en persecución. En el pase final el primer infectado entró a 11.15 m, en (-6.8, 8.9) sobre el plano, y avanzó desde ese punto sin saltar junto al jugador.

La prueba de etapas preparó posiciones y acortó temporizadores. Resultado: acceso en Hold, ruta completa al abrir, llegada a PowerA, bomba A a PowerB, bomba B a PumpHold, aparición de dos infectados en galería, ruta completa al patio, despacho a ExtractionHold, tres infectados en patio, ruta completa a Evacuate y Success. El checkpoint normal del patio devolvió al jugador a z=89 con los 88 puntos de salud de llegada. El sondeo inicial de transiciones se adelantó por encadenar fases en un frame. El pase final esperó ticks entre ellas y corrigió además la prioridad de la bomba ante el botiquín.

Capturas y observaciones en Evidence/NIVEL1-02. Sin errores C# o excepciones de gameplay en la consulta final. Se revisaron GDD y PDF. La prueba Single no cubre una partida completa, aceptación de 10–15 minutos, balance de munición/oleadas, FPS objetivo ni cooperación con dos procesos. Se mantuvo el flujo Play Mode sin generar ejecutable. El cambio local previo de ProjectSettings.asset queda fuera de esta entrega.

## Prueba del autor

Abrir Mission01, Jugar solo. Pasar el acceso y activar la compuerta, recorrer ambos lados de la galería, restablecer A y B, sobrevivir la puesta en marcha, seguir las marcas del patio hasta el control y evacuar. Medir desde el fin de la introducción hasta el resultado y anotar cualquier aparición visible o zona sin presión.
