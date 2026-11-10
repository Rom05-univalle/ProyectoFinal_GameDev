# Estado actual

## Defensa de la galería · 2026-11-10

La defensa de las bombas mantiene refuerzos hasta que termina el temporizador. Conserva grupos de hasta tres, límite de ocho infectados simultáneos y filtro de distancia y visibilidad. Ver [NIVEL1-04](Tests/NIVEL1-04.md).

## Munición, tiers y reacción a impactos · 2026-11-10

«Abrir paso» conserva pistola y machete de inicio. El bate se recoge en el banco y sustituye el arma equipada. Pistola, machete y bate son Tier 1. Fusil es Tier 2. Tier 3 queda por confirmar. El HUD identifica el arma activa con una silueta, cargador, reserva y los dos espacios.

Tres estaciones fijas reponen reservas con E. Cada jugador lleva una caja de campaña y la despliega con G. Ambas tienen modelos propios en `ArtSource/Props/AmmunitionSupply.blend`. Los disparos a la cabeza hacen el doble de daño en la prueba. El machete hace más daño y el bate provoca mayor empuje y aturdimiento. [Pruebas y valores](Tests/MVP-GEAR-02.md).

## Props y traspaso · 2026-11-10

Pistola, fusil, machete, botiquín y bate usan modelos semirrealistas propios de Blender. El bate de madera se incorporó primero como utilería y ahora es un recogible. Las fuentes editables están en `ArtSource/Props/FieldEquipment.blend` y Unity importa los FBX y materiales URP de `Game/Assets/_Project/Art/Props/`. Ver [ART-PROPS-01](Tests/ART-PROPS-01.md).

Para continuar desde otro chat, copiar el prompt vigente de [CHAT_HANDOFF](CHAT_HANDOFF.md). La versión actual de «Abrir paso» tiene acceso industrial, galería de bombas y patio de evacuación. Las pruebas históricas de build o red no sustituyen la validación de esta revisión. Pendientes principales: recorrido completo del autor, duración y balance, y cooperación con dos clientes.

## Interfaz de Mission01 · 2026-11-09

El arranque pasa por las escenas persistentes MainMenu y MissionLoading antes de Mission01. La preparación permite elegir individual o cooperativo por código, dificultad e iniciar con machete. El menú usa una vista propia del patio industrial y el HUD separa salud, resistencia, munición, botiquines y objetivo. Pausa y error de sala permiten volver al menú. Barlow y Barlow Condensed se incluyen con su licencia OFL.

La portada muestra título y modos. El contrato «Abrir paso» vive en preparación. MainMenu y MissionLoading tienen cámara propia y fondos a pantalla completa. El menú de misión oculta el HUD mientras está abierto y devuelve el foco inicial a Continuar. Revisión en Play Mode a 1920 × 1080 y en formato panorámico.

Para probar, abre MainMenu en Unity y pulsa Play. Consulta [UI-FLOW-01](Tests/UI-FLOW-01.md) para la prueba breve y los pendientes. H1 continúa activo y H4 sigue abierto.

Actualizado: 2026-11-05, America/La_Paz. Hito activo: H1, validación de base jugable; primera misión implementada según MVP_PLAN. Codex controla Unity e integra. Pausa del 3 de noviembre revocada por el autor.

## Instalado, implementado y pendiente

**Instalado:** Unity 6000.5.6f1, URP 17.5.0, Fusion 2.1.3 Build 2390, Cinemachine 3.1.7, Animation Rigging 1.4.1, Blender 5.2.3 y Coplay 10.3.0. No reinstalar. Inventario/evidencia en SETUP, TOOLS y Tests/SET-*. Blender MCP no disponible durante corrección del 5 de noviembre; se usó runner background de las skills, preservando escena abierta.

**Implementado:** Mission01 persistente con Single/Host/Client, jugador/cámara/movilidad, equipo de dos espacios, pistola/machete iniciales y fusil recogible, combate/recarga/botiquines, infectado lento/NavMesh, avance/activación/aguante 45s/salida, checkpoint/resultados, intro/outro subtituladas. Fuentes propias de maniquíes y geometría industrial propias conservadas. No es todo el juego del GDD.

**Corregido para prueba:** ciclo de vida WorldPickup, offsets de cámara Timeline, variantes propias low-poly, 23 clips externos CC0 Quaternius, locomoción caminar/sprint separada, capas/agarres/IK, caída apoyada en suelo, impacto diferido de machete y reinicio de acciones/spawns, mensaje de inicio de sesión fallido. Procedencia externa en Assets/QUATERNIUS_ANIMATIONS.md. Dirección final semirrealista no se sustituye por el maniquí de prueba.

**Validado parcialmente:** Play controlado, normal/checkpoint y difícil, nueva misión tras éxito preparado, abandonar/nuevo Single, GameNotFound visible; salto/esquiva/stamina/reducción de daño y animación caminar/correr. Build Windows del gameplay generada una vez: 0 errores, 500 advertencias, 192.36MB. Dos procesos conectan en laptop con autoridades distintas; movimiento del host y fusil no cambian equipo/control del otro jugador. No equivale a probar toda cooperación ni aceptación humana. Evidencia detallada en Tests/MVP-FIX-01.md.

**Pendiente:** prueba del autor de ruta/fluidez/cámara/armas/muertes; QA 720p/1080p, opciones/sensibilidad/inversión/audio/remapeo; cooperación desde ambos jugadores, salida/caída del host y PC/laptop; reanimación/sala/listos/selección completa de personajes. Habilidades/perks/economía/progreso aplazados por el autor y conservados en producto. No cerrar H1-QA, REL-01 o MVP completo por compilar.

## Continuación inmediata

Leer [MVP_RESUME.md](MVP_RESUME.md) para controles, ruta, límites y reparto; [Tests/MVP-FIX-01.md](Tests/MVP-FIX-01.md) para resultados y build. No repetir instalaciones, QA Blender ni pruebas ya documentadas sin cambio pertinente. Las pruebas habituales se hacen en Play Mode: el autor pidió no generar builds Windows en cada prueba. Construir para entrega o un caso que requiera ejecutable/procesos; reutilizar una build compatible.

Escena funcional: Game/Assets/_Project/Scenes/Mission01.unity; Mission01_Blockout conserva el bloque original. Ejecutable local: Game/Builds/MVP/LineaDeRuptura.exe, salida ignorada, no versionada. Se identifica por el commit de correcciones y evidencia de build; no confundir commit local con sincronización remota.

El checkpoint normal restaura la instantánea del estado al llegar, incluidos equipo/recursos/posición; reinicia etapa. Difícil reinicia misión. No volver a preguntar decisiones cerradas. Valores actuales de balance son de prueba.

## Agentes y revisión

OpenCode 756c20e: doce casos manuales, no pruebas aprobadas. OpenCode 20df3a4: módulo de equipo integrado en 42e8316; 19 casos / 184 comprobaciones documentados. Checkout hermano/rama task/mvp-equipment conservados; no abrir Unity allí en paralelo.

Antigravity 155843f: fuentes Blender/FBX originales. Codex importó y derivó variantes facetadas, conservando originales. Revisión de código Antigravity/Sonnet 5.5 recibida del autor: lectura sin ejecución; contraste y corrección real de error de inicio en Tests/MVP-REVIEW-02.md. No atribuirle validación runtime ni revisión de los nuevos clips.

Codex: modelo/MCP/red/integración. Antigravity Gemini 3.8 Flash High: tareas pequeñas sin editores; Sonnet 5.5: revisión corta difícil, cuota reducida. OpenCode DeepSeek High recomendado; registrar modelo efectivo (última entrega FlashFree). Aplicar AGENTS 16, sin repetir tres veces un bloqueo ni ampliar encargos.

## Fuentes y base histórica

GDD.md y su PDF son fuente de diseño; DESIGN es mapa. MVP_PLAN/Contracts/Tasks definen trabajo, CHECKLISTS conserva aceptación. Fecha deseada de muestra 3 de noviembre ya pasó; entrega final 1 de diciembre de 2026. Rúbrica/revisión docente pendientes. No prometer todo el GDD para una muestra.

Evidencia anterior de misión controlada completa: Tests/MVP-PLAY-01.md. Setup en PC/laptop, Fusion básico, Obsidian y plugins están documentados en sus registros; no convertir instalaciones en gameplay validado ni repetirlas por rutina. Git LFS local habilitado: en otro equipo obtener objetos LFS antes de abrir Unity. No se hizo push durante estas correcciones.

Continuación: revisión visual completada en MVP-AG-03 (Docs/Tests/MVP-AG-03.md) por Antigravity (Gemini 3.8 Flash High). Locomoción enemiga continua y agarre de fusil sin torsión verificados en Play Mode con cero errores C#; código y prefabs confirmados sin defectos. Siguiente paso propuesto: incremento acotado de opciones/UI (sensibilidad de ratón, inversión Y, volumen).

Actualización 2026-11-08. El autor eligió The Last of Us como referencia de infectados y pidió probar una voltereta. Mission01 tiene persecución más rápida, barrido provisional, interrupción del ataque por machete, agarre del fusil al correr y filtro de falsos aterrizajes. Las franjas conservan colisión. Prueba breve Single en Tests/MVP-TUNE-01.md. Pendientes de aceptación visual y cooperación. Usar Play Mode y reservar builds para entregas o casos que requieran el ejecutable.

2026-11-08. Mission01 pasa a ser Nivel 1 «Abrir paso». Presentación de llegada, encuentros escalonados, persecución a 4.1 m/s, clips derivados de infectado, voltereta de casi 3 m, compuerta y puerta de servicio con marco modular propio. GDD/PDF sincronizados. Play breve en Single sin build, con aceptación de balance y cooperación pendientes. Ver Tests/NIVEL1-01.md.

2026-11-08. Nivel 1 ampliado a galería de bombas, patio y evacuación. 10–15 minutos es la meta del autor, pendiente de cronometraje. Persecución corregida en desplazamiento real, entradas filtradas por distancia y visibilidad, checkpoints de galería/patio y kit propio de Blender con texturas y grúa. Ruta de estados y retry del patio comprobados en Single. Sin build. Ver Tests/NIVEL1-02.md.

2026-11-08. Apuntado y disparo alineados en Mission01. El disparo de fuego espera la orientación del cuerpo, la pose y la traza siguen el cañón, hay retroceso y la cabeza queda estabilizada en cuclillas. Prueba dirigida Single en Tests/MVP-AIM-01.md. Validación cooperativa pendiente. Sin build.

Refuerzos por grupos y embestida reflejada en Mission01. Prueba corta Single en Tests/NIVEL1-03.md. La UI y los primeros modelos de equipo están registrados en las actualizaciones al inicio de este documento.
