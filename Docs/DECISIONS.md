# Decisiones aceptadas

## 2026-12-07 — Proyección 3D URP de decals, hitboxes exactas, spawn en tren `Mission04`, cierre limpio e infectados ambientales (`COOP-QA-04`)

- **Decals 3D reales (`URP DecalProjector` en `ScreenSpace`) y `MeshCollider` en vehículos:** los quads 2D de `ParticleSystem` en `ImpactMarks` se reemplazan por un pool en espacio mundo de `DecalProjector` (`DecalRendererFeature` `ScreenSpace` en `PC_Renderer`/`Mobile_Renderer`) que proyecta sobre la geometría 3D real sin efecto de papel en `360°`. Los vehículos de `Mission01`/`Mission02` usan `MeshCollider` exacto (manteniendo `AntiClimbVolume` en Layer 2) para eliminar hitboxes fantasma sobre capós y esquinas.
- **Spawn diegético en el tren de `Mission04` y continuidad de extremos:** `Mission04` inicia con la escuadra dentro de `Train_BoardingCar` mirando por las puertas abiertas hacia el viaducto (anclada durante la cinemática de frenado para evitar empujes), con túnel sur profundo hacia `Mission03`; `Mission02` muestra molinetes y vestíbulo subterráneo al pie de la escalera; `Mission01` cierra el horizonte sur detrás del helipuerto.
- **Cierre limpio de nivel y grupos ambientales de infectados:** en `MissionStage.Success` se despawnean todos los enemigos y proyectiles, se bloquean completamente movimiento/acciones/daño y se ocultan jugadores/placas durante `ActiveIntro` y `Success`. `MissionDirector` siembra además packs de infectados ambientales (`Alerted = false`, merodeo `0.85 m/s`) que despiertan en manada ante cercanía, visión, disparos, explosiones o defensas. [COOP-QA-04](Tests/COOP-QA-04.md).

## 2026-12-07 — Ajustes de combate, decals, sala persistente y arquitectura de niveles tras playtest cooperativo (`COOP-QA-03`)

- **Headshots balanceados solo visuales y ragdoll inerte en balas:** por instrucción del autor tras pruebas cooperativas, se elimina el efecto sonoro de headshot (feedback únicamente visual en retícula e impacto), se diferencia claramente el fusil (`30` cuerpo / `66` cabeza `2.20×`: baja en 2 headshots o 1 cabeza + 1 cuerpo) frente a la pistola (`20` cuerpo / `45` cabeza `2.25×`: baja exacta en 2 headshots, sin baja de 1 tiro) y se hace que las bajas por disparos colapsen inertes en el lugar (`1.15–1.55 m/s`, `upLift = 0`), reservando el impulso aéreo dramático únicamente para explosiones de granada.
- **Audio humano estrictamente no verbal y decals planos en espacio mundo:** se eliminan los últimos 4 clips TTS hablados (`VoicePain*4`, `VoiceDown*2`), manteniendo solo quejidos CC0 puros (`0` frases). Los decals de `ImpactMarks` operan en `ParticleSystemRenderSpace.World` con `_Cull = 2` y validación de soporte coplanar (`HasSolidFlatSupport` + `IsBlockedSurface`) para impedir stickers rotatorios o flotantes sobre barandas, vehículos y bordes finos.
- **Sala cooperativa con roles únicos sin numeración y retorno persistente:** los jugadores pueden alternar roles libremente sin etiquetas numéricas `(2 en equipo)`, pero la sala bloquea `Marcar listo` e `Iniciar` mientras existan clases duplicadas (`"En uso"`). Al concluir o salir de una misión, el anfitrión dispone de `"Volver a la sala"` (`MissionDirector.RPC_ReturnToLobby`) para regresar con todos los clientes a la misma sala Photon abierta sin recrearla.
- **Integridad geométrica de `Mission02` y `Mission04`:** se sellan huecos explotables (`Ave_BusNookSeal_W/E`), parapetos/pilares huecos, bordes abiertos sobre el río, callejones cortados y losas coplanares con Z-fighting, y la salida final de `Mission02` pasa a una escalera subterránea descendente transitable (`Metro_Stairwell_Descent`, `14` peldaños, `+0.14 -> -2.24 m`) conectada al `NavMesh`. [COOP-QA-03](Tests/COOP-QA-03.md).

## 2026-12-06 — Diseño aprobado y entrega jugable de Nivel 5 («Núcleo del laboratorio», `MISSION05-01`)

- **Cierre final de campaña con extracción aérea (`Mission05.unity` — «Núcleo del laboratorio»):** el autor aprobó cerrar el arco de `5` capítulos dentro del Laboratorio Norte y en su azotea/helipuerto con el regreso del helicóptero de extracción (`Hero_ExtractionHeli`), enlazando el final directamente con la inserción abortada de `Mission01` y manteniendo continuidad diegética desde la esclusa interior sellada al final de `Mission04`.
- **Ambientación clínico-brutalista invadida por hongos con estándar `VISUAL-PARITY-01` desde el día 1:** `3` sectores en S reutilizando `MissionDirector.cs` (`60 / 80 / 95 s`): (1) Esclusa interior y Ala de Triaje, (2) Galería de Cultivo de `2` plantas (`+3.60 m`, `4` cilindros monumentales intactos/fracturados, pasarela de observación y purga de núcleo), y (3) rampa cubierta (`11.31°`) hacia la Azotea y Helipuerto `H` bajo mañana despejada con aproximación, aterrizaje y despegue animado de `Hero_ExtractionHeli` (`LabSequence.cs` + `Mission05_Outro.playable`), `3` `Reflection Probes`, haces de luz volumétricos suaves, esporas/vapor ambientales sin lluvia, `15` FBX `LabInterior_Kit` (`0` errores QA), `6` juegos PBR `2048 px` sin costuras y `0` vacíos (`7 480` celdas). [MISSION05-PLAN](Tasks/MISSION05-PLAN.md) · [MISSION05-01](Tests/MISSION05-01.md).

## 2026-12-03 — Feedback visceral de combate, ping táctico, headshots letales y ajuste post-playtest (`GAME-FEEL-02` / `GAME-FEEL-02B`)

- **Explosión tipo bombona (`6.4 m`) y fogonazo 3D táctico compacto:** las granadas conservan el prefab masivo `GrenadeMegaBurst.prefab` (`MegaExplosionFx.cs`, vida `6.5 s`) y amplían su alcance real a `6.4 m` con núcleo letal interior hasta `3.52 m` (`165 -> 110` daño) y onda exterior (`110 -> 42`). El fogonazo de disparo usa mallas compactas (`0.34 m` fusil / `0.22 m` pistola) estrictamente por delante del cañón (`+0.065 m`) y texturas de combustión orgánica sin picos cartoon ni solape con el operador.
- **HUD limpio sin cifras de daño ni barras enemigas:** se mantienen el borde progresivo de sangre refinado (`InjuryBorder.png`, `8–11 %` perimetral), los `3` arcos direccionales curvos (`T_DamageArc.png`), el `HitMarker` (blanco cuerpo / X roja cabeza) y el marcado táctico cooperativo (`V` / clic medio en `TacticalPingHud`); se descartan cifras flotantes de daño y barras de salud sobre infectados por decisión del autor.
- **Headshots letales y cámara de disparo cómoda:** se corrige la prioridad de colisión de cabeza sobre infectados encorvados (`SlowInfected.prefab` cápsula `1.44 m` / esfera cabeza `0.22 m` + chequeo directo de cabeza en `PlayerCombat.Shoot`) con multiplicador `3.75×` en armas de fuego (`90` fusil / `105` pistola = baja de 1 tiro) y `2.65×` cuerpo a cuerpo. Se rebaja la sacudida/retroceso de cámara en `ShoulderCamera.cs` para mantener ráfagas cómodas sin mareo.
- **Audio humano sin frases habladas:** se retiran todas las líneas/frases habladas TTS; se conservan solo quejidos humanos CC0 de daño y caída (`VoicePainMale/Female`, `VoiceDownMale/Female`) a volumen contenido (`0.38–0.58`) y enfriamiento de `1.35 s`. El plan para elevar el acabado visual del resto del juego al nivel de las explosiones queda registrado en [VISUAL-PARITY-01](Tasks/VISUAL-PARITY-01.md). [GAME-FEEL-01](Tests/GAME-FEEL-01.md).

## 2026-12-03 — Continuidad de equipo entre misiones, Sala flexible 4 jugadores y estándar de pulido (`CAMPAIGN-POLISH-01`)

- **Carryover de equipo entre capítulos (`NextMission`):** al avanzar a la siguiente misión desde resultados manteniendo la sala/sesión (`MissionDirector.RPC_NextMission`), cada jugador conserva sus armas equipadas, cargadores, reservas, botiquines, cajas portátiles y cargas de granada en el siguiente capítulo (con salud restaurada a `100` al iniciar el nuevo capítulo y conservando ese equipo inicial ante reintentos previos al primer checkpoint). Empezar partida nueva desde `MainMenu` o `Lobby` limpia el carryover.
- **Sala cooperativa flexible sin bloqueo de 4 jugadores y mejoras en sala:** se reemplaza la exclusividad estricta de clase en sala (`LobbyRoom.Available`) por selección libre para los `4` participantes (conservando autoasignación diversa al entrar y mostrando el conteo de equipo y nivel `N#` en cada botón), con aparición secuencial sobre `NavMesh` en `GameSession` para evitar solapamientos con clases repetidas. Además, `Lobby` ofrece acceso directo a **`Clases y mejoras`** sin abandonar la sesión Photon para comprar mejoras o cambiar de operador en vivo.
- **Señalética ambiental sobria y audio de disparos limpio:** los letreros del entorno (`Mission04`) abandonan franjas rojas/cian de interfaz y emisión artificial, pasando a chapas metálicas desgastadas sin brillo y físicamente ancladas sobre paredes o postes; los disparos (`Pistol1..5`, `Rifle1..5`) excluyen barridos sinusoidales agudos en cola para evitar el artefacto sonoro tipo pájaro. [MISSION04-01](Tests/MISSION04-01.md).

## 2026-12-02 — Diseño aprobado y entrega jugable de Nivel 4 («Viaducto roto», `MISSION04-01`)

- **Identidad y continuidad narrativa de Nivel 4 (`Mission04.unity` — «Viaducto roto»):** el autor aprobó un capítulo intermedio de transición exterior que arranca con `Hero_MetroTrain_Assembly` emergiendo del túnel norte de `Mission03` y frenando de emergencia ante un viaducto colapsado bajo **amanecer neblinoso frío-dorado con llovizna residual fina** (`PF_StormRain`, `outdoorRate = 115`, ocluida en interiores), reservando el interior del complejo científico para un futuro **`Mission05`**.
- **Estructura en S con verticalidad real y puente basculante:** trazado en 3 sectores reutilizando `MissionDirector.cs` sin modificaciones (`60 / 80 / 95 s`): (1) Andén del Viaducto junto al tren, (2) Torre de Señalización de 2 plantas reales (`Y = 0.0` y `+3.60 m` conectadas por dos escaleras calibradas `18.435°`) con `PowerA` en pasarela elevada y `PowerB` en bahía cubierta inferior, y (3) Puente Basculante `26 m` sincronizado en tiempo real mediante `ViaductSequence.cs` (`-64° -> 0°`) hacia la Esclusa Blindada exterior del Laboratorio (`COMPLEJO BIOCONTENCIÓN · LABORATORIO NORTE`), sellando `Gate3` con luz clínica blanca ante la compuerta interior hacia `Mission05`. [MISSION04-01](Tests/MISSION04-01.md) · [MISSION04-PLAN](Tasks/MISSION04-PLAN.md).
- **Cámara sobre el hombro sin volteos ni saltos junto a objetos (`CAMERA-SMOOTH-01`):** `ShoulderCamera.cs` mantiene siempre encuadre de hombro derecho (`[0..+0.55]`, prohibido invertir a hombro izquierdo automáticamente o levantar el brazo vertical al acercarse a objetos), usa un único solucionador continuo sin pelear con `AvoidObstacles`/`Damping`, eleva el sondeo del pivote antes de extenderlo lateralmente para no reaccionar a cajas/barreras bajas (`<= 1.44 m`) y recupera distancia siempre con suavizado exponencial, preservando `0` solapamientos de pared y Opción A en rincones de `90°`. [MISSION04-01](Tests/MISSION04-01.md).
- **Ambientación de cañón fluvial anclado y estándar de superficies PBR `2048 px` (`MISSION04-02`):** descartada la lectura de viaducto aislado sobre pilares en el vacío; `Mission04` se asienta sobre bastiones macizos de hormigón encofrado descendiendo a un canal fluvial navegable (`Y = -7.6 m`) entre cordilleras basálticas con pinares, presa hidroeléctrica río abajo, ribera urbana lejana y luz solar direccional dorada de amanecer (`Daylight`). Todo material arquitectónico visible debe llevar mapas PBR `2048 × 2048` propios (BaseColor, Normal, Surface; `0` materiales sin `_BaseMap`) y mallas persistentes con UVs a escala métrica real (`0` estiramiento de cubos primitivos) y coincidencia exacta entre piso visual y colisionador. [MISSION04-01](Tests/MISSION04-01.md).

## 2026-12-02 — Aprobación de cámara Opción A anti-pantalla negra, sincronización documental y paso a Nivel 4

- **Cámara en paredes y rincones (`CAMERA-WALL-GUARD-01`, `067ce6f`):** tras revisar capturas reales comparativas en `Mission03`, el autor aprobó mantener la **Opción A** (sin giro oblicuo automático que desalinee la mira, ocultando la malla local mediante `ShadowCastingMode.ShadowsOnly` bajo `0.46 m` / restauración sobre `0.54 m` para evitar auto-recorte de cabeza/arma en rincones de `90°`, con `[DefaultExecutionOrder(-50)]`, sondeo diagonal `headCenter -> pivot`, corte de `Damping` junto a muros y guardia final `OnCameraUpdated` en `CinemachineCore.CameraUpdatedEvent`), garantizando `0` pantallas negras y `0` exploits de pared en `Mission01`, `Mission02`, `Mission03` y futuras misiones. [MISSION03-01](Tests/MISSION03-01.md).
- **Siguiente prioridad de desarrollo — Nivel 4 (`Mission04`):** cerrados los tres primeros capítulos jugables (`Mission01`, `Mission02` y `Mission03`) con sus pases de colisiones, escaleras y cámara, el siguiente bloque de producción es el **Nivel 4 (`Mission04`)**, continuando diegéticamente desde la salida del tren de evacuación de `Mission03` rumbo al Laboratorio lejano. Las decisiones de ambientación, sectores y mecánicas propias de `Mission04` se proponen para aprobación en [MISSION04-PLAN](Tasks/MISSION04-PLAN.md).

## 2026-11-28 / 2026-11-29 — Nivel 3 («Línea subterránea»), pases de calidad y física de escaleras

- **Nivel 3 jugable (`MISSION03-01`, `05acec6`, `47c6d7a`, `7d40fe4`):** integrado `Mission03.unity` como continuación diegética directa de la persiana `METRO · LÍNEA NORTE` de `Mission02`, con kit modular Blender `SubwayMetro_Kit` (`18` FBX, `3` atlas PBR `2048 px` en `EnvironmentWearLit.shader`, `VP_Subway.asset`, tren héroe articulado animado), `3` sectores / `3` aguantes (`60 / 80 / 95 s`), cinemáticas `Mission03_Intro.playable` y `Mission03_Outro.playable`, selector en menú/sala, portada `LineaSubterranea.png` y paso directo `Mission02 -> Mission03` manteniendo la misma sesión Photon.
- **Coherencia diegética, arte y HUD (`MISSION03-02`, `e501931`, `5aa3780`):** retirada la puerta de garaje frente al tren (bloqueo/apertura diegética sobre las puertas corredizas reales del vagón con tira LED en el dintel), retirados los muros laterales inferiores de `Subway_StationVault` (eliminando el muro fantasma en `Gate1`), actualizados los `18` modelos del kit subterráneo con azulejos triplanares reales, añadidos colisionadores de techo/dintel en escalera y sectores, y migrado `GameUI` en las `3` misiones a `CanvasScaler.Expand` (`1280 × 720`) con paneles de pausa y resultados centrados dinámicamente.
- **Física de sprint en escaleras y pendientes (`MISSION03-03`, `420a524`):** estabilizados `PlayerMotor.cs` (`JumpLockTimer`, `OnSlopeGround`, anulación de `Velocity.y > 0` espuria de `NetworkCharacterController` y asentamiento suave `SphereCast` cuesta abajo) y `PlayerPresentation.cs` (`intentionalJump`, confirmación de suelo `SphereCast` y `planarSpeed`) para eliminar falsas poses `Jump` al correr por rampas/escaleras sin retirar ninguna animación de salto o caída real.
- **Sellado de muros visuales en `Mission03` (`CAMERA-WALL-GUARD-01`, `067ce6f`):** añadidos `BoxCollider` ajustados a los `17` paneles `Subway_WallTile` que sobresalían `0.49–0.61 m` frente a sus colisionadores traseros y rehorneado `NavMeshSurface`.

## 2026-11-26 / 2026-11-28 — Mejoras cooperativas (`COOP-FEEDBACK-01/02`), recarga automática y colisiones urbanas

- **Feedback cooperativo (`COOP-FEEDBACK-01/02`, `d0591b1`):** nombre de operador editable en `MainMenu`, placas compactas translúcidas sin barra de salud sobre aliados (`CAÍDO · XX s`), postura caída inmóvil `Death01` (descartado el gateo visual de `COOP-FEEDBACK-01`), desangrado de `60 s` con pausa al reanimar y modo espectador al caer o morir, respiro post-aguante de `14 s`, curación a aliados con `F` (y `H` inteligente), balance de botiquín `60 HP` base / `75 HP` Médico a aliado (`75/90` N3, `90/100` N4), selección de misión y dificultad por el anfitrión dentro de la sala, paso directo entre misiones sin salir de sala y diagrama de controles en paleta carbón/acero/carmesí (`ControlsKeyboardMap.png`). [COOP-FEEDBACK-01](Tests/COOP-FEEDBACK-01.md) · [COOP-FEEDBACK-02](Tests/COOP-FEEDBACK-02.md).
- **Recarga automática (`1bb7a4d`):** al vaciar el cargador (`0` balas con reserva disponible), la recarga arranca automáticamente tras el retroceso del último disparo, conservando `R` para recargas parciales.
- **Colisiones urbanas limpias (`MISSION02-COLLISION-FIX`, `53d4b54`):** recortados los voladizos invisibles de farolas, semáforos, `33` fachadas y `AntiClimbVolume` en `Mission02` y `Mission01`, con `NavMesh` rehorneado y `0` pasos estrechos. [MISSION02-COLLISION-FIX](Tests/MISSION02-COLLISION-FIX.md).

## 2026-11-25 — Cierre de CHAR-POLISH-01 y directrices de escenarios para Nivel 1 y Nivel 2

- **Cierre de personajes para esta etapa ([CHAR-POLISH-01](Tests/CHAR-POLISH-01.md)):** el autor da por cerrados los cuatro operadores jugables (`Granadero`, `Médico/Ugeer`, `Fusilero`, `Bombero`) con la estabilización de cuello/cabeza al correr en `WeaponGrip.cs` (`0.95°–1.44°` yaw en sprint) y los refinamientos de Médico (`v4`: rostro/gafas claras mejorados + polera gris pizarra de manga corta, chaleco coyote con cruz roja, cuello femenino delgado, figura femenina, piernas más llenas y melena corta en capas) y Granadero (`v3`: cráneo/rostro $C^1$, cabello integrado, barba curva y orejas 3D). Posibles pulidos estéticos adicionales quedan diferidos a futuro para no frenar la producción de niveles.
- **Directrices de escenarios para Nivel 1 y Nivel 2 ([CAMPAIGN-ENV-01](Tasks/CAMPAIGN-ENV-01.md)):**
  - Incorporar **lluvia** y mejora visual/atmosférica (shaders `EnvironmentWearLit.shader`, `VP_Industrial`/`VP_City`, charcos, iluminación y detalle ambiental vívido) tanto en **Nivel 1 («Abrir paso»)** como en **Nivel 2 (Ciudad)**.
  - **Sentido diegético obligatorio:** ningún elemento puede existir sin función clara en el entorno. Retirar específicamente el **arco con luz verde del final de `Mission01`** por carecer de sentido arquitectónico/narrativo.
  - **Biblioteca reutilizable de assets propios en Blender:** priorizar modelos FBX y texturas PBR propias creadas en Blender (vehículos/autos abandonados, fachadas y edificios bien construidos, calzadas/aceras/cemento con variación, mobiliario urbano e industrial) guardados de forma modular para reutilizar entre capítulos en lugar de bloques genéricos, cuidando mantener FPS estables con horda activa.
  - **Objetivo inmediato:** completar el upgrade de `Mission01` + base multimisión (`Hito C`) + construir y dejar **jugable el Nivel 2 (`Mission02`)** por la ciudad.

## 2026-11-24 — Prioridad de pulido de personajes (CHAR-POLISH-01) y dirección de campaña/entornos (CAMPAIGN-ENV-01)

- **Bloqueo obligatorio previo a escenarios ([CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md)):** antes de continuar con la integración o creación de escenarios, se deben resolver tres correcciones solicitadas por el autor: (1) eliminar el rebote/giro lateral de la cabeza al correr con arma en `WeaponGrip.cs` (revisando los 4 operadores), (2) aproximar el modelo 3D de Médico/Ugeer a su retrato actual en juego (`operador-1.jpg`, no a la referencia externa anterior) y (3) mejorar la cabeza y rostro de Granadero alineados a `operador-0.jpg`.
- **Campaña, narrativa y clima ([CAMPAIGN-ENV-01](Tasks/CAMPAIGN-ENV-01.md)):** el objetivo global de la campaña es llegar a pie a un **Laboratorio lejano** a lo largo de **5 a 6 capítulos** (hasta 7 si alcanza el calendario) construidos uno por vez con identidad visual propia (evitando escenarios repetidos). Nivel 1 («Abrir paso») abre con inserción en helicóptero abortada por **tormenta activa controlada** (cielo oscuro, lluvia ligera, charcos reflectantes vía `EnvironmentWearLit.shader`, `VP_Industrial.asset` ACES y relámpagos sutiles respetando `ACC-01`). Nivel 2 avanza a pie por la ciudad sin convoy hasta la boca del metro; Nivel 3 cruza el metro hacia un nuevo escenario para Nivel 4. Cinemáticas breves (`8–10 s` intro, `4–5 s` outro) con subtítulos y audio (sin doblaje), saltables por el jugador en individual y por el anfitrión en cooperativo. Todos los capítulos construidos quedan desbloqueados en Operaciones desde el inicio; el anfitrión elige misión antes de abrir sala. En los nuevos niveles se incorporará fase breve de preparación táctica y defensa de objetivo/zona protegible además del aguante temporizado.

## 2026-11-24 — Dirección gráfica de Clases y Opciones

El autor eligió el rojo como acento de interfaz y pidió sustituir los recortes de referencia por retratos posados. Las letras, insignias y controles de estas pantallas usan grafito, blanco y carmesí.

## 2026-11-24 — Progresión de las cuatro especialidades

Precios comunes de 150, 250, 350 y 450. Victoria de 200 en ambas dificultades. La derrota reconoce el avance y abandonar antes de resultados paga cero. El Médico acelera la reanimación de compañeros caídos. El detalle y los valores están en las secciones 6.2, 7.3 y 8 del GDD.

## 2026-11-23 — Elenco unificado en +Z (ART-GR-03, ART-UG-06) y dirección hacia árboles de habilidades y rediseño UI

- `ART-GR-03` (Granadero) y `ART-UG-06` (remodelado integral desde cero de Médico/Ugeer en `8316549`, con melena larga en capas, polera táctica ajustada de cuello redondo y mangas cortas, cuello estilizado y rostro femenino refinado) cierran la paridad de los cuatro operadores bajo [CHARACTER_PIPELINE.md](CHARACTER_PIPELINE.md): botas esculpidas, pesos 360° en cintura, PBR `2048 × 2048`, rig `+Z` (`bindHeadYawCorrection = 0`) y `macheteGuardLift = 45`. El autor dio una primera valoración positiva al acabado de `ART-UG-06`; queda la prueba jugable completa del elenco en misión. [ART-GR-03](Tests/ART-GR-03.md) · [ART-UG-06](Tests/ART-UG-06.md).
- El autor definió como siguiente prioridad completar los árboles de habilidades de las cuatro clases (`Granadero`, `Médico`, `Fusilero`, `Bombero`), fijar precios definitivos y monedas por clase, y abordar una mejora considerable de la UI de Clases/Mejoras, menú y opciones tomando como referencia estructural los nodos circulares con icono de World War Z ([REF-09](References/Visual/REF-09-wwz-clases.png), [REF-11](References/Visual/REF-11-wwz-compra-perks.png), [REF-08](References/Visual/REF-08-wwz-opciones.png)), utilizando iconos y gráficos propios sin extraer assets de terceros. El diseño final de nodos, precios y pantallas se acuerda con el autor antes de modificar Unity o el GDD.

## 2026-11-22 — Estándar unificado de personajes, rig +Z y guardia diagonal de machete

- Bombero (`ART-FF-03`), Médico/Ugeer (`ART-UG-04`/`ART-UG-05`) y Fusilero (`ART-RF-02`) adoptan el estándar permanente de [CHARACTER_PIPELINE.md](CHARACTER_PIPELINE.md): escultura fiel a sus láminas, botas con suela/tacos/cordones reales, gradiente 360° de pesos en cintura (`Hips -> Spine -> Chest`), seis mapas PBR `2048 × 2048` en Cycles CPU, exportación `+Z` (`bindHeadYawCorrection = 0`), regeneración completa del Avatar Humanoid (`Chest -> Chest`, `maxPosDiff ≈ 0`) y reconstrucción desempaquetada en `Player.prefab` con sockets calibrados en espacio de palma.
- Por solicitud del autor sobre la naturalidad del agarre cuerpo a cuerpo, la guardia del machete se eleva en diagonal ascendente (`WeaponGrip.macheteGuardLift = 45`, punta `~+36,9°` en reposo/agachado y `~+31,1°` en carrera) en `Visual Ugeer` y `Visual Rifleman`, conservando intactos el ataque, la voltereta y la guardia diagonal ya vigente del bate (`~+59,3°` / `+42,8°`). [ART-UG-05](Tests/ART-UG-05.md) · [ART-RF-02](Tests/ART-RF-02.md).

## 2026-11-19 — Primera prueba del Bombero

- Mantener la camiseta azul de manga corta, el tirante oliva, el pantalón oscuro y el hacha amarilla y roja de la referencia del autor. Bombero es el nombre provisional de la clase. Conserva el identificador persistente `Scout = 3`.
- Probar pistola y hacha equipada al iniciar. El hacha prioriza el daño y conserva el coste de estamina común. Quedan por acordar el nombre propio y las mejoras comprables. [CLASS-FIREFIGHTER-01](Tasks/CLASS-FIREFIGHTER-01.md).

## 2026-11-19 — Integración del personaje jugable Fusilero (Rifleman)

- El autor aprobó integrar al tercer personaje jugable con etiqueta visible **«Fusilero»** (`Rifleman` en assets técnicos) ocupando la plaza `OperatorClass.Technician = 2`, manteniendo intactos los índices persistidos `0..3`, las claves de `PlayerPrefs`, los saldos individuales y la exclusividad de clase en `LobbyRoom`.
- El alcance de ART-RF-01 cubre arte, rig, prefab e integración visual/UI sin alterar habilidades, progresión ni equipo inicial aprobado (pistola y machete; el fusil se recoge en la misión). Las habilidades propuestas para Fusilero quedan en borrador pendiente de aprobación (`Docs/Tasks/CLASS-RIFLEMAN-DRAFT.md`). [Prueba](Tests/ART-RF-01.md).

## 2026-11-19 — Incremento jugable de Granadero

- El autor pidió implementar y probar los cuatro niveles provisionales de Granadero. El punto de partida usa una granada inicial en nivel 1, dos desde nivel 2 y reposición cada 120 s hasta tres desde nivel 3. El nivel 4 interrumpe a los infectados que sobreviven a la explosión.
- Q prepara el lanzamiento y muestra el arco. Soltar Q lanza. La cobertura protege del daño y los aliados conservan su salud. En normal se restaura el estado del checkpoint. En difícil se reinicia con las cargas iniciales.
- Para probar la progresión se usan 300, 400, 600 y 1000 monedas como precios. Completar la misión paga 150 en normal y 225 en difícil al personaje jugado. El fracaso paga cero en esta pasada. Queda el balance del autor. [Prueba](Tests/GR-ABILITY-01.md).

## 2026-11-19 — Propuesta previa a la integración de Fusilero y Bombero

- Definir con el autor las dos clases restantes y las habilidades de los cuatro personajes antes de delimitar la siguiente implementación. En ese momento solo Granadero y Ugeer/Médico tenían arte propio. Las plazas provisionales se concretaron después como Fusilero y Bombero.
- El autor propone cuatro niveles y granadas para Granadero. Nivel 1 con una por partida o nivel, nivel 2 con dos y nivel 3 con reposición aproximada de una cada dos minutos hasta acumular tres. El nivel 4, la reposición y el balance estaban abiertos en esa propuesta. El incremento posterior implementó los cuatro niveles de Granadero. [Estado actual de clases](Tasks/CLASS-PROGRESSION-01.md).

## 2026-11-17 — Monedas por personaje

- Cada personaje gana y gasta solo sus propias monedas. Compra sus niveles en orden. Difícil debe pagar más que normal. El autor ilustró el balance con 100–150 por misión normal y costes de 300, 400, 600 y 1000. Los importes finales y el pago al fracasar siguen abiertos. [GDD](GDD.md#8-progresión-economía-y-guardado).

## 2026-11-15 — Sala previa, clases y progreso

- Sala por código y menú para uno a cuatro jugadores. Muestra participantes, clase y estado listo. El anfitrión decide cuándo lanzar la misión con los participantes listos. La entrada tardía queda por decidir.
- Cuatro clases base. Cada personaje tiene clase y apariencia propias. La clase se reserva a un solo participante por sala. La definición del elenco y sus habilidades continúa en el encargo del 19 de noviembre.
- El panel de equipo durante la misión, si se incorpora, marcará «Tú» con blanco y acentos carmesí o ámbar.

## 2026-11-13 — Decisiones consolidadas del 8 al 10 de noviembre

- El MVP se amplió a Nivel 1 «Abrir paso». La primera misión presenta al jugador en el complejo industrial, con intro y cierre breves, acceso, bombas, patio y evacuación. La meta de 10–15 minutos queda por medir en partidas completas. [NIVEL1-02](Tests/NIVEL1-02.md).
- The Last of Us orienta a los infectados de inspiración fúngica. World War Z sirve de referencia para cámara, interfaz y presión por grupos. Las entradas deben quedar a distancia y fuera de la vista. La fase de bombas mantiene refuerzos hasta el final si hay entradas válidas y espacio. [NIVEL1-04](Tests/NIVEL1-04.md).
- La esquiva se prueba como voltereta. El personaje gira suavemente hacia el tiro, y la pose y la traza se alinean con el cañón. Un desnivel menor no debe disparar la animación de aterrizaje. [MVP-TUNE-01](Tests/MVP-TUNE-01.md) y [MVP-AIM-01](Tests/MVP-AIM-01.md).
- Portada y carga a pantalla completa, ficha de misión en preparación, personajes aplazados en menú y HUD con arma activa, silueta, tier, reservas y ranuras. Barlow y Barlow Condensed son las fuentes del incremento. [UI-FLOW-01](Tests/UI-FLOW-01.md).
- Inicio con pistola y machete. El bate del banco y el fusil se recogen sustituyendo el arma activa. Tier 1 incluye pistola, machete y bate. Fusil es Tier 2. Tier 3 queda por confirmar y las granadas quedan fuera del incremento. Equipamiento y suministros usan modelos propios semirrealistas. [ART-PROPS-01](Tests/ART-PROPS-01.md).
- Estación fija y caja que despliega el jugador reponen munición. La cabeza recibe más daño. El machete hace más daño y el bate empuja y aturde más. Daño, cargas, tiempos y reservas del incremento son valores de prueba. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- En normal se restaura la instantánea del checkpoint. En difícil se reinicia la misión. Play Mode es la comprobación habitual y las builds se reservan para entregas o casos que necesitan ejecutable. La pausa del 3 de noviembre fue revocada.


## 2026-10-28 — Plataforma y herramientas previstas

El usuario confirmó Windows y Unity 6 con una versión fija instalada en ambos equipos. Falta registrar el número exacto. Photon Fusion y MCP for Unity de Coplay son las herramientas previstas, todavía sin configurar en esta carpeta.

## 2026-10-28 — Priorizar humanoides

Priorizar personajes y enemigos humanoides para facilitar disponibilidad y reutilización de animaciones. Esto no fija ambientación ni impide futuras criaturas cuyo conjunto de assets se haya validado.

## 2026-10-28 — Ciclo de misión y progresión

El usuario aceptó la dirección de misiones con objetivo principal, riesgo opcional por recompensas adicionales, salida/extracción y compra de mejoras o equipo. Personajes desbloqueables y especialidades siguen en evaluación.

## 2026-10-28 — Calidad y ruido de diagnóstico

Validar cambios antes del commit y dejar después la prueba jugable al usuario. Comentarios puntuales y útiles. Excluir logs rutinarios, decorativos y coloreados de las implementaciones propias. Mantener errores y advertencias que permitan resolver un problema.

## 2026-10-28 — Continuidad entre sesiones

El usuario identificó la pérdida de contexto entre Codex, Antigravity, laptop y PC como un problema prioritario. Aceptó la dirección de memoria documental versionada descrita en WORKFLOW.md. Aún no se ha probado entre máquinas.

## 2026-10-28 - GDD y checklists como centro de preproducción

El autor solicitó un GDD lo más completo posible para revisar con el docente y guiar a los agentes, junto con checklists. GDD.md es la fuente de diseño; su PDF es una exportación para lectura humana. Las cifras y decisiones nuevas se presentan como base v0.1 por revisar, sin convertirlas en funcionalidades aprobadas o implementadas. Las ideas alternativas se conservan en IDEAS.md.

## 2026-10-28 - Repositorio único y proyecto anidado

El autor indicó que subirá esta carpeta a Git y creará el proyecto Unity dentro de ella. Convención adoptada: repositorio raíz ProyectoFinal_GameDev y proyecto Unity en Game/. Un solo Git, sin repositorio anidado. Se recomienda Universal 3D (URP) para el enfoque estilizado; creación pendiente.

## 2026-10-28 - Creación de repositorio GitHub

El autor autorizó crear y publicar el repositorio con el nombre de la carpeta. Se creó Rom05-univalle/ProyectoFinal_GameDev como privado por defecto. No se añadieron colaboradores ni se publicó el contenido de forma pública.

## 2026-10-28 - Proyecto Unity creado y revisado

El autor creó Game/. ProjectVersion.txt confirma 6000.5.6f1; URP 17.5.0 e Input System 1.20.0. Se comprobaron compilación, entrada/salida de Play Mode y Console con cero errores/cero advertencias. Se preservó la plantilla sin desarrollar gameplay ni instalar MCP/Fusion. Publicación de base: ba885b4. Evidencia en Tests/SET-01.md.

## 2026-10-28 - Cámara, movilidad y variedad de misión

El autor eligió cámara sobre el hombro con acercamiento al apuntar, usando sus capturas de World War Z como referencia. Pidió agachado, salto y esquiva desde la primera versión y fluidez de animación. Se incluye cuerpo a cuerpo; modalidad abierta. Misiones confirmadas mixtas: avance/defensa por etapas y recuperación. No se adopta ambientación zombi ni multitudes masivas por la referencia.

## 2026-10-28 - Entrevista, sala y progreso permanente

Sala inicial confirmada como menú con personajes visibles; refugio jugable y zona de práctica son ampliaciones. Progresión/perks y equipo permanente se conservan entre partidas. Pago al fracasar y destino de hallazgos temporales no están decididos. Esquiva se elegirá probando desplazamiento y voltereta; cuerpo a cuerpo pendiente. Respuestas completas en BRIEFING.md.

## 2026-10-28 - Entrega y revisiones

Entrega final: martes 1 de diciembre de 2026. Historia breve con inicio/cierre y algunas escenas básicas. Revisiones martes y jueves, dedicación orientativa de diez horas semanales. ROADMAP.md propone hitos intermedios sujetos a avance; no se programaron recordatorios automáticos.

## 2026-10-28 - Historia, juego solo, personajes y armamento

Historia breve con contexto y algunas escenas básicas, sin complicarse con mucha cinemática. Jugar solo es requisito; bots aliados por evaluar. Equipo inicial elegible y hallazgos de armas en el mapa; progreso con moneda del juego y sin microtransacciones. Cada personaje tiene especialidad/habilidades propias, reemplazando la propuesta anterior de especialidad intercambiable. No se decidieron armas exclusivas ni perks concretos.

## 2026-10-28 - Checkpoints por dificultad

En recorridos por etapas, volver al último checkpoint en dificultad normal y reiniciar la misión completa en difícil cuando caiga todo el equipo. Falta definir intentos y recursos restaurados. No generalizar esta regla a recuperación sin revisar su ciclo. Recompensas al fracasar y destino permanente de hallazgos siguen abiertos.

## 2026-10-28 - Prohibición de emojis

El autor prohibió emojis tanto en chat como en código. Se extiende expresamente a comentarios, logs y documentación propia para mantener comunicación consistente. Posibles gestos animados de personajes se evalúan como contenido del juego y no alteran esa regla.

## 2026-10-28 - MCP local para los dos clientes

El autor autorizó instalar/configurar MCP for Unity de Coplay para Codex y Antigravity. Se fijó paquete y servidor 10.3.0, HTTP en loopback, preservando conexiones anteriores y sin exponer LAN. Unity gestiona el servidor en segundo plano; ruta uvx y preferencias quedan locales. Usar Local Checkout para el mismo editor abierto; un worktree distinto requeriría su propia instancia Unity. Configuración y evidencias en MCP_SETUP.md y Tests/SET-03.md. Skills y Photon quedan fuera de esta tarea.


## 2026-10-28 - Preparación H0 y Photon Fusion 2

El autor autorizó completar comprobaciones, seleccionar/configurar skills, primera build y preparación de laptop. Confirmó Photon Fusion 2 para multiplayer, con integración en H1; Host Mode y SDK concreto siguen por validar. Se eligieron siete skills oficiales adaptadas a Coplay y tres del proyecto, versionadas en .agents/skills (SKILLS.md). No se instaló otro puente de editor ni el SDK de Fusion. El autor dispone físicamente de la laptop, pero esta sesión no tiene acceso remoto; LAPTOP_HANDOFF.md permite ejecutar allí la preparación sin depender del chat.

## 2026-10-29 - Campaña, aguante y perks como eje

El autor aclaró que las extracciones deben ser pocas y no constituir lo principal. La dirección confirmada prioriza una campaña de avance entre lugares, checkpoints, puntos de aguante y progresión/perks, tomando como referencia la estructura de campaña de World War Z. Recuperación y extracción quedan como variantes ocasionales. Esta aclaración sustituye el peso equivalente de las dos estructuras de la propuesta anterior; no fija número de capítulos, porcentaje de extracciones, ambientación ni perks concretos.

Por solicitud de sustituir el título anterior, Codex propone Línea de Ruptura como título provisional, sujeto a valoración del autor. Primera misión propuesta: Abrir paso [MIS-AV-01], centrada en avance, aguante y llegada. Recuperar núcleo [MIS-REC-01] deja de ser el prototipo principal y queda secundaria, sin autorización de implementación. GDD v0.3 y CHECKLISTS reflejan el cambio. Se incorporan al GDD las diez skills con función/procedencia y el MCP elegido. REV-01 y REV-02 siguen pendientes; no se implementó gameplay.

## 2026-10-29 - Especialización compartida de Unity

El autor autorizó añadir unity-developer y guías de animación/cinemáticas/desarrollo. Se incorporaron cuatro comunitarias adaptadas, con MIT y commits fijados; no se presentaron como oficiales. Se conservan las diez anteriores porque las propias aplican restricciones específicas del proyecto. No se instala otro puente ni paquetes Unity; Cinemachine queda condicionado a una tarea autorizada. Descubrimiento de nuevas guías pendiente de recarga en ambos clientes. Detalle en SKILLS.md y Tests/SET-08.md.

## 2026-10-29 - Selección autónoma de skills

El autor exige criterio de selección automática sin tener que invocar skills con barra. AGENTS regla 13 lo incorpora: leer la guía pertinente, priorizar la copia compartida y mantener alcance/versiones/validación. La revisión de paquetes queda como recomendación en PREDEVELOPMENT.md, sin instalaciones. Compatibilidad exacta de Fusion con 6000.5.6f1 pendiente; no cambiar editor por suposición.

## 2026-10-29 - Paquetes aceptados para instalación futura

El autor aceptó Photon Fusion 2, Cinemachine, Animation Rigging y Memory Profiler y pidió conservar el plan para instalarlos después. Son decisiones aceptadas; instalación y versiones siguen pendientes según PREDEVELOPMENT.md. No se ejecuta la instalación en esta solicitud. Plugins revisados: conservar GitHub y Coplay para el flujo; no hace falta otra integración ahora. Figma queda como posibilidad futura, no decisión aceptada.

## 2026-10-29 - Pipeline Blender autorizado

El autor autorizó instalar herramientas/skills para crear modelos y animaciones con rigs cuando no se encuentren recursos adecuados. Se eligió MCP for Blender 2.2.6 y catorce guías de EL4CTEO adaptadas, usando Blender 5.2.3 LTS ya instalado y Rigify integrado. Fuentes editables y validación visual/Unity requeridas; no sustituyen licencias ni revisión artística. No se activaron generadores externos de pago. Evidencia y límites SET-09.

## 2026-10-29 - Instalación solicitada y producción con IA 3D

El autor solicitó instalar ahora los cuatro paquetes aceptados (Fusion 2, Cinemachine, Animation Rigging, Memory Profiler). Los tres UPM se resolvieron y comprobaron en editor, Play Mode y build Windows; evidencia SET-10. Fusion requiere descarga autenticada: el enlace oficial devolvió Sign in to download. El autor exige usar skills en toda operación Blender y confirmó apoyo de Tripo/Meshy/Hunyuan3D. GENERATIVE_ASSETS.md detalla el flujo y qué acceso falta; no se realizaron compras ni generaciones.

## 2026-10-29 - Fusion pendiente de alta prioridad por red

El autor confirmó que la red universitaria bloquea Photon y pidió dejar la descarga pendiente de alta prioridad. No intentar eludir restricciones ni sustituir Fusion. Retomar desde una red permitida cuando esté disponible; después importar y validar según NET-01A.

## 2026-10-29 - Plugins Asset Store para UI y herramientas de editor

El autor autorizó instalar plugins pertinentes al proyecto y confirmó por separado aceptar los términos de DOTween gratuito y NaughtyAttributes. Se importaron versiones 1.3.045 y 2.1.6 desde My Assets, conservando la base Animator/Animation Rigging, Timeline/Cinemachine y uGUI. No se incorporó Animancer Lite ni otro framework completo. No se compraron plugins ni se seleccionaron clips/modelos por instalar herramientas. UNITY_PLUGINS.md registra propósito, skills y límites; SET-11 contiene las pruebas reales.

## 2026-11-02 - Preparación del MVP y orden de dependencias

El autor desea presentar el MVP el martes 3 de noviembre y confirma Obsidian como herramienta que quiere instalar para consultar Docs. Photon sigue siendo primera prioridad técnica; su página ya respondió HTTP 200 desde la nueva red, sin descarga/importación todavía. El autor exige que la checklist posterior tenga dependencias solo hacia tareas anteriores y fronteras claras para distintos agentes. WORKFLOW.md incorpora el criterio; PRE_MVP_REVIEW.md separa pendientes, decisiones de campaña/personajes/gráficos y propuesta de MVP aún no aprobada. No se cerró una nueva dirección artística ni se autorizó por silencio recortar requisitos del GDD. No se implementó gameplay ni se instalaron herramientas en esta revisión.

## 2026-11-02 - Fusion instalado y coordinación de agentes

El autor descargó Fusion 2.1.3 Stable Build 2390, creó su aplicación Fusion 2 y configuró App ID local. SDK importado, build Windows y conexión Host/Client en dos procesos de laptop comprobados; evidencia NET-01A. Se conserva la versión elegida y Unity 6000.5.6f1, con compatibilidad empírica; no adoptar otra versión por la existencia de actualizaciones. App settings se excluyen de Git y se configuran por equipo. La escena/prefab de diagnóstico son persistentes y separados del gameplay; se conserva SampleScene.

El autor elige Codex como principal para requisitos, decisiones técnicas, red, tareas complejas e integración; Antigravity recibirá tareas acotadas con fronteras claras para regular consumo de tokens. CHAT_HANDOFF.md contiene prompts de continuación y reparto. No se asignaron tareas a otro agente ni se creó un chat nuevo automáticamente: el autor pidió preparar cómo iniciarlos después de la instalación. No se aprobó todavía una reducción concreta del MVP.

## 2026-11-02 - Alcance del MVP y presentación individual

El autor acepta la misión corta industrial de avance, activar puerta, resistir y llegar. Confirma movilidad completa, selección de equipo, armas recogibles, cinemáticas y contenido para el MVP; no acepta su aplazamiento general. La demostración deseada del 3 de noviembre será individual en laptop con internet, sin exigir mostrar multiplayer. El producto conserva Fusion y cooperación; una presentación individual no acredita red.

Preferencia por enemigos parecidos a zombis/infectados, con referencias de Resident Evil o cordyceps; amenaza y arte no cerrados. Desarrollo incremental y encargos pequeños para Codex, Antigravity y OpenCode; Codex coordina e integra. Plan en MVP_PLAN.md. Reglas de esquiva, fracaso/checkpoint, personaje/progreso y guion siguen abiertas. No se garantiza terminar todo el alcance para el martes ni se implementó gameplay al planificar.

## 2026-11-03 - Referencias candidatas y primera prueba de personaje

El autor pide conservar cuatro capturas como posibles referencias visuales; guardadas en Docs/References/Visual con índice y límites de uso. Acepta personaje principal prácticamente humano y probar esquiva de desplazamiento corto. No aprueba por ello invulnerabilidad, stamina, tiempos ni interrupciones. Tampoco se cierra enemigo, dirección artística o interfaz final. Solicita entrevista crítica sobre decisiones pendientes: DESIGN_INTERVIEW.md organiza tres rondas. No se implementó gameplay ni se cambió el diseño definitivo del GDD/PDF.

## 2026-11-03 - Respuestas de entrevista, ronda 1

- El juego tiene varios personajes humanos con clases, sin un protagonista único. Para el MVP, el autor considera combatiente la opción más probable, no un elenco final cerrado. El foco es combatir con armas, no improvisar herramientas como actividad central. La relación personaje/especialidad previamente confirmada se conserva; no se aprobó intercambiar clases libremente.
- Primer infectado lento y resistente, que presiona y bloquea el paso. Origen y arte pendientes.
- Esquiva de desplazamiento corto consume stamina y cancela recarga. Se interpreta «histamina» en el contexto de la opción de stamina; confirmar si el autor quiso otro recurso. Protección leve es posibilidad, no decisión aceptada. Coste, regeneración e interrupción de interacción pendientes.
- Cuerpo a cuerpo mediante arma equipable para combatir. Arma concreta, daño y reglas de cambio pendientes.
- En normal, al caer solo se vuelve al checkpoint con salud y munición inicial; enemigos y objetivos de la etapa se reinician. Difícil conserva reinicio completo. Intentos y reglas de caída cooperativa siguen abiertos.
- Pareja elegida de armas iniciales: pistola y fusil. No cerrar todavía si se llevan ambas o solo una: la respuesta nombra la pareja, sin desarrollar ranuras ni sustitución por hallazgos.

Estado: decisiones registradas para continuidad; falta integrar esta ronda en las secciones del GDD y regenerar/verificar su PDF conjuntamente. No considerar GDD/PDF actualizados con estas respuestas todavía. Sin implementación ni pruebas Unity.


## 2026-11-03 - Respuestas de entrevista, ronda 2

- Dos espacios compartidos entre armas de fuego y cuerpo a cuerpo. Inicio MVP con pistola y machete; fusil cerca del inicio para reemplazar una de las dos armas. No hay tercer espacio para machete. Selección de equipo sigue dentro del alcance, con carga inicial MVP acordada. Destino del arma sustituida y selección de ranura pendientes.
- Machete de alcance medio y ataques relativamente rápidos.
- Stamina consumida por correr, esquivar y atacar cuerpo a cuerpo. Costes, regeneración y agotamiento por definir/probar.
- Esquiva corta con reducción parcial de daño durante el desplazamiento y cancelación de recarga; no invulnerabilidad.
- Primera misión: atravesar zona infestada hacia un punto seguro, abriendo acceso industrial y resistiendo.
- Cinemáticas breves al inicio y al final con texto/subtítulos, sin doblaje inicial. Guion, duración y posibilidad de saltar pendientes.

Ambas rondas integradas en GDD.md y PDF en esta actualización; esta nota resuelve el pendiente de sincronización de la ronda 1. No se implementó gameplay.


## 2026-11-03 - Ronda 3: armas, agotamiento y progresión aplazada

Recoger reemplaza el arma equipada y deja la anterior en el suelo para recuperarla. Stamina regenera tras una pausa sin correr, esquivar ni atacar; valores pendientes de prueba. Machete sin stamina permite golpes más lentos y débiles; correr/esquivar requieren recuperar recurso suficiente.

El autor no quiere implementar habilidades propias ni árbol de perks ahora: avanzar primero con combate normal. Mejoras dependerán de cada personaje; no seleccionó primera compra y no se impone mejora genérica. Se entiende la referencia al árbol en contexto de progresión/perks, no como autorización para crear mascotas. El contenido final del árbol sigue abierto. Esta pausa no borra requisitos del juego completo ni cierra alcance de progresión del MVP definitivo. Sin gameplay implementado.


## 2026-11-03 - Ronda 4: aguante, curación y muestra visual

El autor elige activar el mecanismo una vez y sobrevivir mientras termina de abrir la puerta. No se pide interacción mantenida ni defensa de la salud del mecanismo. Curación mediante botiquines recogibles usados manualmente; capacidad, cantidad curada, tiempo y cancelación pendientes. Primera muestra visual semirrealista: proporciones humanas, entorno creíble y detalle moderado, no promesa de acabado fotorrealista.

Estas decisiones se integran en GDD/PDF y plan. Sin gameplay nuevo; las cifras de balance se proponen como ajustes de prueba, sin hacer otra entrevista para cada valor. Próxima preparación: contratos MVP-03 y selección acotada de assets MVP-02 con licencia/coste claros. No se han despachado otros agentes.


## 2026-11-03 - Reparto por complejidad y encargos iniciales

El autor pide Codex para tareas complejas e integración, Antigravity con Argon para medias y OpenCode con DeepSeek para simples/mecánicas. Preferencias registradas, sin verificar modelos ni enviar encargos a otros clientes. MVP_ASSIGNMENTS.md prepara prompts completos MVP-02 y MVP-02B; Codex conserva MVP-03. Alcance suficiente para preparación, sin otra entrevista general; pendientes técnicos y decisiones posteriores permanecen explícitos. Mismo checkout secuencial, paralelismo solo con checkouts separados. Sin gameplay nuevo. GDD/PDF no cambian en esta tarea de coordinación.


## 2026-11-03 - Assets propios y comprobación al iniciar

El autor prioriza crear assets propios para el proyecto, con Blender y posible apoyo de servicios de modelos/animación. No hay selección final de proveedores, assets o modalidad de grayboxing. Un MVP con recursos provisionales es posibilidad, no decisión aceptada. No se autoriza compra, consumo de créditos ni instalación por mencionar Mixamo, Motion o Tripo. La identidad exacta de «Motion» se aclara si se decide usar ese servicio. No se presume que una base externa modificada sea de autoría íntegramente propia: registrar procedencia y aportación del equipo.

Codex verificará Coplay cuando el autor indique empezar; cada agente comprobará su acceso solo cuando su encargo lo requiera y sin controlar la misma instancia simultáneamente. En esta tarea no se probó el puente ni se lanzó producción. MVP-02 cambia de elegir packs finales a proponer producción propia y opciones provisionales separadas; contratos siguen a cargo de Codex, sin necesitar otra decisión general del autor.


## 2026-11-03 - Comienzo del MVP

El autor autoriza comenzar con maniquíes humanoides grises propios para jugador/enemigo y escenario lo más cuidado posible sin assets externos. Codex redacta contratos y bloque industrial estático; Antigravity recibe encargo preparado de producción Blender MVP-02C y OpenCode conserva MVP-02B. Sin mensajes enviados automáticamente; control de checkout secuencial salvo worktrees separados. Assets provisionales no cierran arte final ni retiran dirección semirrealista.


## 2026-11-03 - Ajuste de delegación tras entregas

El autor informa poco ahorro con una tarea solo documental y exceso de iteraciones de Antigravity en modelado. Codex retoma modelado y operación MCP. Antigravity pasa a Gemini 3.8 Flash High para encargos menores, Sonnet 5.5 opcional para razonamiento difícil corto por cuota reducida. OpenCode/DeepSeek podrá recibir módulos de código más sustanciales; cada encargo especificará Default/Low/High/Max, recomendando High para primer módulo real. No se comprobó disponibilidad ni se cambiaron modelos automáticamente. AGENTS regla 16 limita iteración sin diagnóstico y exige informar sin entregable a veinte minutos. No rebajar QA necesario ni rehacer indefinidamente por pulido opcional.


## 2026-11-03 - Checkpoint como instantánea

Durante implementación el autor aclara: «como en los juegos, el estado que esté al llegar al checkpoint». Se restaura instantánea del equipo y recursos al llegar, en lugar de restauración genérica de salud/munición inicial acordada anteriormente. Enemigos/objetivos de la etapa se reinician; difícil mantiene reinicio completo. GDD/PDF y contrato se sincronizan con la aclaración.


## 2026-11-13 - Audio de «Abrir paso»

AUDIO-01A usa síntesis local reproducible como fuente de audio, con bancos editables y mezcla separada en Master, MusicAmbience, SFX y UI. La misión conserva señales visuales de salud, munición, interacción, checkpoint y resultado. Los efectos leen resultados de presentación replicados y los sonidos de infectado se limitan localmente. Las opciones de volumen en pantalla corresponden a ACC-01A. Ver [AUDIO-01A](Tests/AUDIO-01A.md).

## 2026-11-03 - Pausa por apagado del equipo

El autor pide detener desarrollo, revisar pendientes y dejar todo documentado/commiteado para continuar después. Se cierra la comprobación que ya estaba en ejecución y se sale de Play, sin ampliar implementación. Prototipo Single alcanzó Success en prueba controlada; no existe build nueva ni validación de dos clientes. MVP_RESUME.md conserva estado, limitaciones y próximo orden. No continuar hasta petición del autor.

## 2026-11-14 · Límite de Tier 2 y ajuste del bate

La revisión UI-FLOW-02 aplica gris cálido en reposo, raya carmesí y granate apagado para hover en los botones de acción. La pantalla de misión conserva la simulación activa y ofrece una guía de controles. Configurar queda visible y deshabilitado hasta implementar las opciones. La introducción usa el nombre «Abrir paso». [UI-FLOW-02](Tests/UI-FLOW-02.md).

Un arma Tier 2 como máximo por jugador. La regla autoritativa se aplica al recoger y se muestra en el HUD. Seleccionar la ranura que contiene el Tier 2 permite reemplazarlo y conservar su munición en el objeto soltado. Se permiten dos Tier 1.

El bate pasa a 30 puntos con stamina y 15 sin ella. Conserva su alcance, aturdimiento y desplazamiento nominal de 0,9 m en suelo libre. El empuje dura 0,32 s y desacelera. Las transiciones de BatSwing se suavizan con el clip existente. El balance y la sensación quedan para prueba del autor. [MVP-GEAR-03](Tests/MVP-GEAR-03.md).

## GAME-FEEL-01 · Respuesta de combate, 2026-12-02

Icor oscuro y esporas, respuesta lateral de torso y ragdoll local de once cuerpos en las bajas. Fusion conserva la autoridad sobre daño y muerte. F8 reduce los pulsos de FOV y los destellos. La música usa síntesis propia reproducible. La aceptación perceptiva corresponde a pruebas humanas.
