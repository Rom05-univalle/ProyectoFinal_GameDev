# Cambios recientes y criterios para agentes

Incluye cambios hasta ENV-05. El [estado](STATE.md) resume el avance, el [GDD](GDD.md) reúne las decisiones y [POLISH-NEXT](Tasks/POLISH-NEXT.md) recoge el orden propuesto.

| Cambio | Implementación y comprobación | Criterio para continuar |
| --- | --- | --- |
| ENV-05, `541fc0a` | Grietas en las 29 entradas, vegetación y prueba dirigida de cuatro etapas. Las 29 tenían suelo y NavMesh. [ENV-05](Tests/ENV-05.md) | Revisar lectura y FPS con horda durante el recorrido. |
| ENV-04, `3e97195` | Vegetación, fogonazo y salida sellada. Se probó el cierre con un infectado dentro y la reapertura con un compañero que retrocede. [ENV-04](Tests/ENV-04.md) | Probar la salida en una partida completa y definir el enlace con el nivel 2. |
| ENV-03 y UI-COVER-01, `ab1a79e` y `f5b8529` | Mapas sin diagonales, guía al portón, cerrojos, estación despejada e imagen nueva de preparación y carga. Pruebas dirigidas en Play Mode. [ENV-03](Tests/ENV-03.md) · [UI-COVER-01](Tests/UI-COVER-01.md) | Revisar legibilidad en combate y transiciones de menú en una sesión completa. |
| ENV-02, Mission01 | Cierres opacos, ladrillo, galería parcialmente abierta, vegetación, contenedores variados y grúa detallada. Refuerzos adaptativos y resultados sin foco inicial. [ENV-02](Tests/ENV-02.md) | Jugar la misión completa con el autor, cronometrar y ajustar presión y visibilidad. |
| Nivel 1 e infectados, `ff2cb5e`, `eb0023d`, `b2cf57b` | Acceso, galería y patio en Mission01. La autoridad replica el avance real de NavMesh. Los refuerzos usan puntos válidos, distancia y visibilidad. Pruebas dirigidas de etapas, persecución y entradas. [NIVEL1-02](Tests/NIVEL1-02.md) y [NIVEL1-03](Tests/NIVEL1-03.md) | Medir desplazamiento real además de mirar la animación. Probar entradas con la mirada y posición de los jugadores. |
| Apuntado, `d1bce2f` | Giro gradual antes de disparar, ajuste visual del cañón, traza desde la boca y cabeza estabilizada en cuclillas. Prueba dirigida individual. [MVP-AIM-01](Tests/MVP-AIM-01.md) | Revisar disparo tras girar, blancos cercanos y obstrucción entre cuerpo y cañón. |
| Interfaz, `4bb8028` y `6cc20a2` | Escenas persistentes MainMenu y MissionLoading con cámara propia. Portada a pantalla completa, ficha en preparación, carga asíncrona y HUD separado del menú de misión. Pruebas en 1920 × 1080 y panorámico. [UI-FLOW-01](Tests/UI-FLOW-01.md) | Verificar pantalla renderizada, foco, retorno y estados de error. |
| Arte de equipo, `3f590e0` | Fuentes .blend editables, FBX con eje y escala revisados, materiales URP y mismos modelos en mano y suelo. QA Blender, reimportación e intercambio en Play Mode. [ART-PROPS-01](Tests/ART-PROPS-01.md) | Revisar silueta, materiales, apoyo, agarres y cañón en Unity. Conservar archivos fuente y .meta. |
| Equipo y combate, `2ac6187` | Bate equipable, dos tiers, cajas con cargas, HUD de equipo, zona de cabeza y reacción de impacto. Suite de 21 casos y 195 comprobaciones. Play individual y comprobación parcial host/cliente. [MVP-GEAR-02](Tests/MVP-GEAR-02.md) | Autoridad para daño, cargas y empuje. Comprobar inventario individual, recursos compartidos y restauración del checkpoint. |
| Defensa de bombas, `8a40072` | Se reprodujo el bloqueo con 24 acumulados y entradas válidas. Se quitó el límite acumulado de PumpHold. Prueba con refuerzos a 8 y 4 segundos y transición al patio. [NIVEL1-04](Tests/NIVEL1-04.md) | ENV-02 extiende el criterio a todas las defensas. Verificar ventana final, techo según salud y salida de etapa. |
| Audio, AUDIO-01A | Mezclador de cuatro grupos, 54 efectos y ambientes originales, señales de combate y misión en Play Mode individual. [AUDIO-01A](Tests/AUDIO-01A.md) | Escucha y balance del autor. Verificar ambos sentidos de comunicación en NET-01B con clientes de la misma revisión. |
| Audio y reacción, `8aa7545` | Pisadas de infectados, nuevas capas musicales y reacción de torso comprobadas con prueba dirigida. [AUDIO-01B](Tests/AUDIO-01B.md) | Conservar música de menú y hover. Corregir los sonidos y la sincronía señalados por el autor. [AUDIO-01C](Tasks/AUDIO-01C.md) |
| UI carmesí y audio, `34e99db` | Portada, preparación y HUD en paleta roja y gris. Flujo individual observado sobre la integración. [UI-FLOW-01](Tests/UI-FLOW-01.md) | Probar pausa, resultados y flujo cooperativo completo con la revisión integrada. |
| Infectado común, `c95ba80` y `4d6eabc` | Tres variantes con un Avatar, malla de ropa y hongos, atlas Cycles y shader URP. Prueba dirigida con hasta diez activos. [INFECTADO-02](Tests/INFECTADO-02.md) | Revisar aprobación visual, caída completa, costuras y rendimiento comparativo. |
| Límite Tier 2 y bate, GEAR-01A / COM-02 | Rechazo de segundo Tier 2 con aviso y sustitución en el espacio correcto. Ajuste del daño y transiciones del bate, con empuje desacelerado. [MVP-GEAR-03](Tests/MVP-GEAR-03.md) | Validar sensación con el autor y repetir el recorrido cooperativo completo. |

## Cómo entregar

UI-FLOW-02 revisa el menú principal y la pausa sobre la UI carmesí. Incluye botones uniformes, granate atenuado al pasar el cursor y guía de controles en misión. La intro identifica el contrato por nombre y el HUD muestra el tier de ambos espacios. [Prueba y capturas](Tests/UI-FLOW-02.md).

1. Registrar ID o requisito, revisión base, rutas permitidas, contrato, responsable, modelo, aceptación y prueba. Las dependencias apuntan a tareas anteriores. Consultar [AGENT_EFFICIENCY](AGENT_EFFICIENCY.md) para el modelo y [CHAT_HANDOFF](CHAT_HANDOFF.md) para el prompt.
2. Revisar Git y aislar el trabajo de otros agentes. Codex integra escenas, prefabs, arte y red. Controlar una sola instancia de Unity por agente. Aplicar las skills del alcance y conservar las escenas y prefabs persistentes.
3. Reproducir el problema, hacer el cambio y comprobar por la entrada normal. Si una prueba usa posiciones o estados preparados, registrar cuáles. Usar Play Mode para los ajustes habituales. Reservar builds para entrega o comprobaciones que las requieran. Los cambios de comportamiento de red requieren dos clientes.
4. Entregar rutas, commit, evidencia observada y pendientes. Tras dos intentos fallidos sin evidencia nueva, comunicar bloqueo y alternativa. Cada encargo de apoyo informa si llega a veinte minutos sin entregable revisable.

## Aportes ya integrados

- OpenCode entregó los casos manuales de movimiento en `756c20e` y el módulo puro de equipo en `20df3a4`, integrado en `42e8316`. Los casos manuales describen cómo probar. El resultado ejecutado del módulo queda en [MVP-09A](Tests/MVP-09A.md).
- Antigravity entregó los maniquíes de Blender en `155843f`. Codex integró el arte y sus variantes facetadas. La revisión de Sonnet 5.5 se contrastó en [MVP-REVIEW-02](Tests/MVP-REVIEW-02.md). Antigravity revisó locomoción enemiga y agarre de fusil en [MVP-AG-03](Tests/MVP-AG-03.md).
