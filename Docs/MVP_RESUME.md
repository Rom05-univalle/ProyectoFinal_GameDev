# Reanudar MVP después de la pausa

Fecha de cierre: 2026-11-03, America/La_Paz. El autor pidió detener desarrollo para apagar el equipo. No seguir implementando hasta que indique retomar. Estado: prototipo jugable en editor, validación/entrega incompletas; no MVP completo aprobado.

## Qué ya existe

| Parte | Implementación | Validación real y límite |
| --- | --- | --- |
| Maniquíes | Fuentes propias Blender, FBX importados, Avatar Humanoid válido en ambos, materiales grises | Importación y render de Play revisados; game feel/deformación humana pendientes. Once clips provisionales editables, incluido agachado en movimiento. |
| Sesión | Fusion Single/Host/Client, UI crear/unirse, spawn y control local, argumentos de arranque | Single inicia y genera jugador/objetos de misión. Host/Client todavía NO probados con gameplay propio en dos procesos. NET-01A anterior solo verificaba SDK. |
| Movimiento/cámara | WASD, correr/stamina, agachado/techo, salto, esquiva corta, apuntado y cámara Cinemachine con obstáculos | Entradas simuladas en Play comprobaron carrera, recurso/regeneración, agachado/techo y rechazo de esquiva sin recurso. Salto/colisión de cámara, reducción exacta de daño y fluidez aún sin aceptación específica. |
| Equipo | Dos espacios compartidos, pistola/machete, fusil recogible que deja arma equipada recuperable | Módulo de OpenCode: 19 casos/184 comprobaciones repetidos por Codex + compilación Unity. En Play se recogió fusil dejando pistola y se cambió a machete. No hay catálogo/clases final. |
| Combate/salud | Disparo autoritativo, rayos desde mira/cañón, daño, recarga, machete normal/agotado y botiquines manuales | Disparo consumió munición y mató enemigo, recarga y curación 70 a 100 consumiendo botiquín comprobadas. Machete agotado ejecutó ataque; último ajuste de su regeneración/cadencia necesita repetir caso concreto. No se aprobó balance. |
| Enemigo | Humanoide lento/resistente con NavMesh, persecución, anticipación/ataque, daño y muerte | Rutas completas y velocidad observadas; enemigos dañaron al jugador durante aguante. Reanimación/variedad no implementadas. |
| Misión | Avance -> activación única -> aguante 45 s -> puerta abierta -> destino -> resultado | Prueba controlada alcanzó Success con salud 76. Preparación incluyó teletransportes/recursos de prueba; no equivale a jugar ruta desde inicio con teclado/ratón. Durante el aguante no se rellenó salud, enemigos activos. |
| Checkpoint | Instantánea al cruzar: equipo/recursos/posición; fracaso/reintento y difícil con reinicio completo implementado | Se restauraron salud 73, un botiquín, fusil 7/41 y posición de checkpoint. Difícil y nueva misión tras éxito NO ejecutados aún. |
| Presentación | Menú/preparación con maniquí, HUD, resultados, sonidos propios provisionales, Timeline intro/outro con subtítulos | Render de gameplay y resultado revisados; intro permitió retorno a cámara y se llegó a panel final. Revisar encuadres y ambas secuencias manualmente. Menú inicial se recortaba con Game View panorámico; se ajustó CanvasScaler a altura. Falta revisión 720p/1080p completa. |

## Escena y forma de probar al retomar

1. Git antes de editar; leer AGENTS, STATE, este documento y tareas pertinentes. No reinstalar Fusion/Unity/paquetes ni repetir exportación/modelado ya entregados sin fallo concreto.
2. Abrir `Game/` con Unity 6000.5.6f1. Comprobar Coplay/instancia del proyecto, importación/compilación y Console.
3. Abrir `Assets/_Project/Scenes/Mission01.unity`, escena de arranque actual en EditorBuildSettings. `Mission01_Blockout.unity` conserva bloque original, no la misión funcional.
4. Play, Jugar solo. Equipo inicial pistola/machete; casilla permite empezar con machete en mano. Es una elección de arma equipada, no catálogo libre completo. Difícil reinicia todo. Esc libera cursor y muestra menú.
5. WASD/ratón; Shift correr, Ctrl agacharse, Espacio saltar, Alt esquiva corta; botón derecho apuntar/izquierdo disparar o machete; 1/2 cambiar, R recargar, E recoger/activar, H botiquín. Controles/balance provisionales para probar.
6. Ir por la abertura de la partición inicial; fusil en banco a la derecha, botiquines en ruta; checkpoint marca z=14; mecanismo junto a puerta. Activar, sobrevivir y cruzar hasta marca verde. No declarar probado lo que solo se lea aquí.

## Prioridad al volver (no ejecutar durante pausa)

1. **Revisión focal del código nuevo y ciclo de vida Fusion.** Validar los últimos ajustes: no regenerar stamina durante recuperación de machete, cancelar recarga solo con esquiva válida, enemigos detenidos después de resultado, limpieza de sesión. Repetir únicamente casos afectados.
2. **Prueba humana corta en editor.** Movimiento/apuntado, salto, colisiones, machete normal/agotado, arma junto a paredes, animación de recarga/curación, claridad de objetivo y recogida. Ajustar defectos visibles antes de contenido nuevo.
3. **Cerrar matriz de reinicios.** Difícil vuelve al comienzo; éxito -> nueva misión limpia; abandonar -> menú -> nueva sesión; fallo antes/después de checkpoint. Revisar `spawnIndex`, timers/seriales, pickups y recursos del mundo al resetear. No hay prueba exhaustiva de repetición aún.
4. **Dos clientes reales para cambios de red.** Build+editor en laptop; ownership, entrada/cámara independiente, daño/objetivos/pickups únicos, salida cliente y host. PC/laptop se hará cuando estén disponibles. Esta es una validación obligatoria pendiente, no cerrada por Single.
5. **Build Windows Mono de este gameplay.** Crear salida ignorada `Game/Builds/MVP/`, arrancar fuera del editor y probar ruta. No existe todavía esa build. Argumentos explícitos implementados pero pendientes: `--mvp-mode=solo|host|client --mvp-room=NombreSala`.
6. **QA visual y entrega.** Menú/HUD/errores/resultado a 1280x720 y 1920x1080, audio, sensibilidad/opciones/accesibilidad, funcionamiento/cortes/retorno de Timeline. Identificar build por commit y registrar tu prueba humana.

## Pendientes funcionales y límites de alcance

- No hay habilidades, árbol de perks, compras/economía/guardado por decisión de aplazarlos; siguen requisitos del juego completo. MVP-15 no se cierra ni se borra.
- No hay reanimación/ayuda al compañero ni sala de preparación multiplayer con lista/listos y selección de personajes terminada. Acordar/implementar su entrada al MVP cooperativo; no afirmar cooperación completa.
- No hay campaña adicional, historia final, armas/modelos finales, variedad enemiga ni catálogo de personajes. La primera misión es muestra semirrealista con contenido provisional.
- Botiquín implementado con valores de prueba: capacidad 2, cura 45, uso 2 s; daño/disparo o esquiva pueden interrumpir. Revisar comportamiento/cancelación exactos y aceptación; no se presentan esas cifras como decisiones de diseño aprobadas.
- La derrota y llegada cooperativas requieren revisión: implementación actual finaliza cuando no queda nadie vivo y permite éxito al llegar un jugador vivo. No había regla de presencia final cerrada; no convertirla en decisión aceptada sin revisión.
- No se implementaron opciones completas de audio/cámara/remapeo. UI utiliza textos de arma del enum en inglés; localizar durante pulido. Feedback/audio/animaciones son mínimos provisionales.
- Build, rendimiento y red con gameplay no medidos; no prometer FPS ni ausencia de correcciones de red. No hay independencia de review comprobada: revisión de Codex sobre su propio código.

## Evidencias, Git y agentes

Evidencia en `Docs/Tests/Evidence/MVP-PLAY-01/`: movimiento, combate y misión en JSON, imágenes menu/gameplay/failure/result. Menú capturado antes de reajuste, conservar como incidencia; no usarlo como muestra final aprobada. Pruebas detalladas en MVP-PLAY-01.md. Modelo/animación en MVP-04.md y lógica de equipo en MVP-09A.md.

OpenCode entregó 20df3a4 en `task/mvp-equipment`; contenido integrado por rutas en 42e8316 sin merge de trabajo ajeno. Checkout hermano `ProyectoFinal_GameDev_OpenCode` conservado, no debe abrir Unity mientras Codex usa la instancia principal. No hay encargo nuevo en ejecución conocido. No lanzar otros agentes al retomar sin tarea delimitada.

Antes de esta pausa ya existían 0d73e16 (contrato equipo), 42e8316 (equipo integrado) y 53609c0 (importación/animación provisional). El commit de cierre agrega implementación restante y este handoff. Commits locales; no se hizo push durante el cierre. No confundir con sincronización remota.

Editor al cerrar: fuera de Play, cero runners, sin importación/compilación, Mission01 guardada (dirty=false). Console final consultada: cinco NoSubscription de Unity AI, sin errores propios nuevos en esa consulta. Se encontró/corrigió durante desarrollo una carrera de acceso a misión antes de Spawned; consta en pruebas. No cerrar sesión/cuenta ni instalar cosas por esos errores de servicios.

## Prompt de continuación

> Retoma ProyectoFinal_GameDev tras la pausa del 3 de noviembre. Revisa Git, AGENTS, STATE y Docs/MVP_RESUME.md. No rehagas assets ni instalaciones. Valida primero los últimos ajustes y la matriz de reinicios de Mission01, después dos clientes/build y QA humana. Usa Coplay, preserva escenas/prefabs persistentes y cambios ajenos. El checkpoint restaura la instantánea al llegar. Habilidades/perks aplazados. No declares MVP completo por compilar ni por la prueba controlada Single. Delega código solo con contrato y modelo/nivel explícitos.
