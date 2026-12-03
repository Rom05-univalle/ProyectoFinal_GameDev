# MISSION04-01 · Nivel 4 «Viaducto roto» (`Mission04.unity`)

Fecha: 2026-12-02 · Entorno: Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`, Cinemachine `3.1.7`, Timeline `1.8.12`) y Blender `5.2.3 LTS`.  
Revisión base: `ebd13ea`. Entregado en commits limpios por hito (`4A` arte Blender/PBR, `4B+4C` escena/cinemáticas/integración campaña, `docs` sincronización Obsidian/GDD).

## Resumen del entregable

Primera versión completa y jugable de `Mission04.unity` («Viaducto roto») como continuación diegética directa del cierre de `Mission03` («Línea subterránea»), reutilizando sin regresiones `MissionDirector.cs`, `GameSession.cs`, `LobbyRoom.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `EnvironmentWearLit.shader`, `ShoulderCamera.cs` (Opción A blindada), `PlayerMotor.cs` / `PlayerPresentation.cs` (física estable en escaleras/pendientes) y `StormRainRig.cs`.

No se modificaron las mallas/rigs de los 4 operadores jugables, `Player.prefab`, `WeaponGrip.cs` ni el SDK `Game/Assets/Photon/`. No se generó build Windows.

## 1. Hito 4A · Kit modular de viaducto y laboratorio en Blender 5.2.3 LTS

- Generador reproducible: `Tools/Art/build_viaduct_lab_kit.py` -> fuente editable `ArtSource/Environment/ViaductLab_Kit.blend` -> `16` FBX mid-poly no cúbicos (`32 712` triángulos en total) exportados en `Game/Assets/_Project/Art/Environment/Viaduct/`.
- `3` atlas PBR `2048 × 2048` horneados en Cycles CPU (`15` mapas PNG: BaseColor sRGB, Normal OpenGL, Roughness, Metallic, AO -> `M_ViaductStructure_Atlas.mat`, `M_ViaductPropsHero_Atlas.mat`, `M_LabExterior_Atlas.mat` sobre `LineaDeRuptura/EnvironmentWearLit.shader` con GPU Instancing, proyección triplanar vertical y Vertex Color `Col`), más materiales de superficie repetible (`M_LabConcreteTiled.mat`, `M_ViaductSteelSolid.mat`), emisivos de estado (`M_BridgeStatus_Locked/Lowering/Open`) y cielo de amanecer (`M_ViaductDawnSky.mat`).
- `6` placas señaléticas opacas `1024 × 256` generadas por `Tools/Art/build_viaduct_signs.py` con `BarlowCondensed-SemiBold.ttf` (`T_Sign_ViaductoNorte`, `T_Sign_TorreDesvio`, `T_Sign_PasarelaControl`, `T_Sign_Contrapesos`, `T_Sign_PuenteBasculante`, `T_Sign_LaboratorioNorte`; URP/Lit `ZWrite On`, `Cull Back`).
- Perfil de post-procesado propio: `Game/Assets/Settings/VP_Mission04.asset` (ACES, Bloom contenido, ColorAdjustments, SplitToning amanecer azulado/dorado pálido y Vignette).
- Auditoría Blender (`qa_check.py --profile game`): **`16/16` aprobados con `0` errores** y `0` advertencias de exportación FBX (`export_asset.py --preset unity`).

| Malla FBX | Atlas | Triángulos | QA (`--profile game`) |
| --- | --- | ---: | --- |
| `Viaduct_TunnelPortal` | ViaductStructure | 1 944 | PASS (0 errores) |
| `Viaduct_DeckBroken` | ViaductStructure | 2 028 | PASS (0 errores) |
| `Viaduct_ParapetWall` | ViaductStructure | 1 256 | PASS (0 errores) |
| `Viaduct_PierColumn` | ViaductStructure | 432 | PASS (0 errores) |
| `Viaduct_SteelTrussSpan` | ViaductStructure | 1 800 | PASS (0 errores) |
| `Viaduct_CatwalkDeck` | ViaductStructure | 1 032 | PASS (0 errores) |
| `Viaduct_CatwalkStair_Hero` | ViaductPropsHero | 5 084 | PASS (0 errores) |
| `Viaduct_SignalTower` | ViaductPropsHero | 2 728 | PASS (0 errores) |
| `Viaduct_FreightCar` | ViaductPropsHero | 4 076 | PASS (0 errores) |
| `Viaduct_ControlConsole` | ViaductPropsHero | 848 | PASS (0 errores) |
| `Viaduct_LightMast` | ViaductPropsHero | 636 | PASS (0 errores) |
| `Viaduct_Drawbridge_Hero` | ViaductPropsHero | 4 548 | PASS (0 errores) |
| `Viaduct_DrawbridgeTower` | ViaductPropsHero | 1 560 | PASS (0 errores) |
| `Lab_MainFacade_Hero` | LabExterior | 2 268 | PASS (0 errores) |
| `Lab_BlastDoor_Leaf` | LabExterior | 1 120 | PASS (0 errores) |
| `Lab_VentTower_Hero` | LabExterior | 1 352 | PASS (0 errores) |

Renders de revisión en Cycles: [ViaductKit_Structure_beauty.png](Evidence/MISSION04/ViaductKit_Structure_beauty.png) · [ViaductKit_PropsHero_beauty.png](Evidence/MISSION04/ViaductKit_PropsHero_beauty.png) · [ViaductKit_LabExterior_beauty.png](Evidence/MISSION04/ViaductKit_LabExterior_beauty.png).

## 2. Hito 4B · Escena `Mission04.unity`, colisiones, NavMesh y cinemáticas

- **Continuidad diegética y atmósfera contrastante:** `Hero_MetroTrain_Assembly` emerge del portal norte (`Viaduct_TunnelPortal`) y frena de emergencia al nivel del andén de servicio ante el tramo colapsado (`Viaduct_DeckBroken`), con puertas corredizas abiertas hacia `-X`. Amanecer neblinoso azul frío y horizonte dorado suave (`Skybox/Procedural` `M_ViaductDawnSky.mat`, `VP_Mission04.asset`) con llovizna residual fina (`PF_StormRain`, `outdoorRate = 115`, ocluida dentro del vagón, bahía baja de la Torre de Señalización y Esclusa del Laboratorio).
- **Estructura en S (`+Z -> -X -> +Z`) en 3 sectores / 3 aguantes (`60 / 80 / 95 s`):**
  1. **Sector 01 — Andén del Viaducto (`Advance -> Hold [60 s] -> Exit`):** salida del tren detenido en `(6.60, -0.92, 0.50)`, avance junto al vagón de carga, barricadas y generadores hasta activar `Mechanism_Gate1` y defender la apertura de `Gate1_ViaductGate_Leaf`.
  2. **Sector 02 — Torre de Señalización en 2 niveles reales (`Y = 0.0 m` y `Y = +3.60 m`, `PowerA -> PowerB -> PumpHold [80 s] -> Yard`):** dos escaleras de acero calibradas (`S02_StairEast_Hero` y `S02_StairWest_Hero`, pendiente exacta `18.43495°`, `3.32 m` de ancho) que suben a la pasarela panorámica (`Panel_PowerA` en `+3.60 m`) y descienden hacia la bahía inferior cubierta de contrapesos (`Panel_PowerB` en `0.0 m`), abriendo `Gate2_TowerGate_Leaf` con checkpoint Normal.
  3. **Sector 03 — Puente Basculante `26 m` -> Esclusa Blindada del Laboratorio (`Yard -> ExtractionHold [95 s] -> Evacuate -> SealExit`):** activación de `Panel_Drawbridge` y aguante mientras `ViaductSequence.cs` desciende en tiempo real `Hero_Drawbridge_Pivot` (`-64° -> 0°`) sincronizado con `HoldTimer`, pulsa balizas hidráulicas y cambia el indicador de cruce (`Locked -> Lowering -> Open`). En `Evacuate` se abren la barrera cercana (`BarrierBlockCollider` + `NavMeshObstacle`) y `Gate3_LabBlastDoor_Leaf`, el escuadrón cruza el puente de `26 m` hacia `Evacuation_LabAirlock` (equipado con compuerta interior blindada `S03_LabInnerAirlockDoor` y consola de enlace hacia `Mission05`), `Gate3` sella tras el equipo y las luces interiores pasan a blanco clínico de descontaminación.
- **Colisiones, AntiClimb y NavMesh:** `BoxCollider` en `Layer 0` al ras del frente visible de cada muro/parapeto/pilar, colisionadores de techo en bahía baja de Torre (`S02_Tower_LowerCeilingCol`), Esclusa (`S03_AirlockCeiling_Col`) y vagón (`TrainCarRoofCamCol`), volúmenes `AntiClimbVolume` en `Layer 2` sin voladizos, y `NavMeshSurface` horneado con **`32/32` spawns válidos**, **`21/21` recursos y anclas válidos** y **`6/6` tramos `PathComplete`** (incluidas las dos escaleras a `+3.60 m` y el cruce completo del puente basculante hasta la Esclusa).
- **Cinemáticas persistentes (`CinemachineTrack` + `removeStartOffset = false`):**
  - `Game/Assets/_Project/Timeline/Mission04_Intro.playable` (`8.60 s`, saltable con `Espacio`/`Enter`): 2 planos (`CM_M04_IntroTrain` siguiendo el frenado real de `Hero_MetroTrain_Assembly` desde `Z = -8.50 m` hasta `+0.50 m` al salir del túnel norte, y `CM_M04_IntroViaduct` mostrando el trazado completo desde el viaducto hasta el puente levantado y el Laboratorio).
  - `Game/Assets/_Project/Timeline/Mission04_Outro.playable` (`8.20 s`): 2 planos (`CM_M04_OutroLabFacade` sobre la fachada brutalista `COMPLEJO BIOCONTENCIÓN · LABORATORIO NORTE` con compuerta sellada, y `CM_M04_OutroAirlock` dentro de la esclusa descontaminada ante la compuerta interior hacia el futuro Nivel 5).

## 3. Hito 4C · Integración en campaña y validación ejecutada en Play Mode

### Cambios integrados en Hito 4C
- Añadida `Assets/_Project/Scenes/Mission04.unity` a `Game/ProjectSettings/EditorBuildSettings.asset` (`6` escenas habilitadas).
- Añadido `MissionId.Mission04_ViaductoRoto = 3` (`Playable = true`, `RoomCode = "ViaductoRoto"`) en `MissionCatalog.cs` con objetivos, etiquetas de interacción, subtítulos Intro/Outro, resumen de 2 líneas y transición directa desde `Mission03_LineaSubterranea`.
- Portada propia `Game/Assets/_Project/UI/Art/ViaductoRoto.png` (`1920 × 1080`) conectada en `MainMenu.unity` (`FrontEnd` + `LobbyMenu`) y `MissionLoading.unity` (`MissionLaunch`).
- Botón `04 VIADUCTO ROTO` conectado en `FrontEnd.cs` (Individual, altura uniforme `0.0790`) y `LobbyMission04` en `LobbyMenu.cs` / `MainMenu.unity` (Sala cooperativa, rango `0.00..0.70` despejado de `Normal`/`Difícil`), más subtítulo de pausa `"VIADUCTO ROTO  /  VIADUCTO NORTE"` en `SessionPresenter.cs`.

### Resultados verificados en Play Mode real (`0` errores propios / `0` advertencias propias en Console)

| Prueba ejecutada | Resultado medido |
| --- | --- |
| Selector Individual `MainMenu` (`04 VIADUCTO ROTO` + `Preparación` + `ViaductoRoto.png`) | PASS · los 4 botones alineados, ficha en 2 líneas limpias sin desborde (`overflow = False`) y carga limpia vía `MissionLoading` -> `Mission04.unity` |
| Selector Sala cooperativa `LobbyMenu` (`LobbyMission04`) | PASS · botón cableado en `LobbyMenu.missionFourButton` (`anchorMin = (0.53, 0.00)`, `anchorMax = (0.70, 1.00)`, libre de botones de dificultad) |
| `Mission04_Intro.playable` (`8.60 s`, 2 planos + frenado real del tren) | PASS · `Shot 1` (`t = 2.00 s`): tren en `(6.60, -0.92, -1.55)` saliendo del portal; `Shot 2` (`t = 6.00 s`): tren detenido en `(6.60, -0.92, 0.50)` + retorno limpio a `ShoulderCamera` y HUD |
| Menú de pausa (`SessionPresenter`) | PASS · muestra `"VIADUCTO ROTO  /  VIADUCTO NORTE"` con `CanvasScaler.Expand` |
| Sprint real (`Shift`, `5.41 m/s`) subida y bajada en escaleras `18.435°` + salto `Space` | PASS · `UP_EAST_STAIR`: `304` frames (`Y = 0.02 -> 3.63`, `5.41 m/s`, **`notGnd = 0`**, **`falseJump = 0`**); `DOWN_WEST_STAIR`: `318` frames (`Y = 3.63 -> 0.02`, `5.41 m/s`, **`notGnd = 0`**, **`falseJump = 0`**); `Space`: `Jump_Start -> Jump_Loop -> Jump_Land` (`peakY = 1.08 m`) |
| Barrido de cámara `360°` (`420°/s`) en `6` paredes/rincones de `90°` de los `3` sectores | PASS · `977/977` frames (`S01_SW_Corner`: `153`, `S01_TrainWall`: `161`, `S02_TowerBay_Corner`: `156`, `S02_Catwalk_Rail`: `162`, `S03_BridgePier_Corner`: `168`, `S03_Airlock_Corner`: `177`), **`0` solapamientos de pared/techo** y `0` pantallas negras |
| Oclusión de llovizna en vivo (`PF_StormRain` / `StormRainRig`) | PASS · `115` partículas/s en exterior (`Sector 01`, `Catwalk`, `Sector 03`) y **`0` partículas/s** bajo techo en bahía baja de Torre (`S02_TowerBay_Corner`), Esclusa (`S03_Airlock_Corner`) y vagón del tren |
| Rendimiento con horda activa y descenso en tiempo real del puente basculante (`ViaductSequence.cs`) | PASS · **`15` infectados vivos** en `NavMesh` a **`211.7 FPS` promedio** (`min = 68.9 FPS` sobre `90` frames); puente `296.0° (-64°) -> 329.6° (-30.4°, Lowering) -> 0.0° (Open)`, barrera/NavMeshObstacle desactivados en `Evacuate` y `Gate3Y = 4.60 m` |
| Cruce del puente `26 m`, sellado `SealExit`, `Mission04_Outro.playable`, `ResultPanel` y `RPC_Retry` | PASS · jugador `grounded = True` sobre puente en `(-57.00, 0.03, 125.00)`; entrada a Esclusa cierra `Gate3` (`Y = 0.00`), cambia luces a blanco clínico `(0.86, 0.96, 1.00)`, reproduce `Mission04_Outro` (`Shot 1` y `Shot 2`), muestra `ResultPanel` centrado (`nextMissionActive = False`) y `RPC_Retry` restaura `Stage = Advance`, `playerPos = (1.60, 0.02, 0.50)`, puente `296.0°`, barrera/obstáculo activos y luces ámbar |
| Transición directa `Mission03 -> Mission04` en la misma sesión Photon | PASS · desde victoria de `Mission03`, `MissionCatalog.TryGetNextPlayable` devuelve `Mission04_ViaductoRoto`; tras `RPC_NextMission()` carga `Mission04.unity` conservando el **mismo `NetworkRunner`** (`sameRunner = True`), mismo operador (`Technician`, `sameOp = True`) y `0` errores propios en Console |

### Evidencia visual revisada (`Docs/Tests/Evidence/MISSION04/`)

- Selector de operaciones (`01` a `04`): [M04_QA_LevelSelect.png](Evidence/MISSION04/M04_QA_LevelSelect.png)
- Preparación y portada `ViaductoRoto.png`: [M04_QA_MainMenu_Selector.png](Evidence/MISSION04/M04_QA_MainMenu_Selector.png)
- Intro plano 1 (tren emergiendo del túnel norte): [M04_QA_Intro.png](Evidence/MISSION04/M04_QA_Intro.png)
- Intro plano 2 (panorámica viaducto -> torre -> puente -> laboratorio): [M04_QA_Intro_Shot2.png](Evidence/MISSION04/M04_QA_Intro_Shot2.png)
- Inicio jugable Sector 01 junto al tren: [M04_QA_Sector01_Start.png](Evidence/MISSION04/M04_QA_Sector01_Start.png)
- Pasarela elevada `+3.60 m` en Torre de Señalización: [M04_QA_Sector02_Catwalk.png](Evidence/MISSION04/M04_QA_Sector02_Catwalk.png)
- Combate en Sector 03 con puente descendiendo en vivo: [M04_QA_Sector03_CombatBridge.png](Evidence/MISSION04/M04_QA_Sector03_CombatBridge.png)
- Cierre en fachada brutalista sellada del Laboratorio: [M04_QA_Outro.png](Evidence/MISSION04/M04_QA_Outro.png)

## Cómo comprobar la función

1. Abrir `Game/` en Unity `6000.5.6f1`, cargar `MainMenu.unity` y entrar en **Play Mode**.
2. Seleccionar **Campaña individual -> `04 VIADUCTO ROTO` -> Iniciar misión** y comprobar:
   - Cinemática de llegada del tren saliendo del túnel norte (`Mission04_Intro.playable`, saltable manteniendo `Espacio` o `Enter`) y paso limpio a cámara jugable/HUD.
   - Subtítulo de pausa `"VIADUCTO ROTO  /  VIADUCTO NORTE"` con `Esc`.
   - Subida y bajada corriendo (`Shift`) por las dos escaleras de acero hacia la pasarela `+3.60 m` (`Panel_PowerA`) y la bahía baja de contrapesos (`Panel_PowerB`, sin llovizna interior).
   - Activación del puente basculante en Sector 03, descenso visible durante el aguante de `95 s`, apertura de barrera y compuerta del Laboratorio, cruce del puente de `26 m`, sellado con luz blanca de descontaminación, cinemática `Mission04_Outro.playable` y `Reintentar`.
3. En **Campaña cooperativa -> Crear sala**, comprobar el selector de anfitrión con `01`, `02`, `03` y `04`.
4. Al completar `Mission03`, pulsar **`Siguiente misión · Viaducto roto`** para verificar el paso directo a `Mission04` sin salir de la sesión.

## Pendiente para el usuario

- Partida humana completa de principio a fin en `Mission04.unity` para aprobar sensaciones de ritmo, visibilidad del amanecer neblinoso, combate en dos alturas y cruce del puente basculante.
- Validación cooperativa real en `2+` clientes sobre Photon Cloud (selección de `04` en sala, defensas en Torre/Puente, sincronización visual de `ViaductSequence` en cliente remoto y transición directa `Mission03 -> Mission04` entre múltiples jugadores).
- Decisión del autor para iniciar `Mission05` (interior del Laboratorio) y momento de generar nueva build Windows x64 con los 4 capítulos.

---

## 4. Corrección de cámara junto a objetos (`CAMERA-SMOOTH-01`, 2026-12-02)

Tras el playtest del autor en `Mission04` (salto brusco lateral/de distancia al acercarse a cajas, muros y props), la auditoría confirmó que las colisiones de `Mission04` coinciden con sus mallas (`S01_Crates_01_Col` `1.44 m`, `S01_Quarantine_01_Col` `1.30 m`) y que la causa raíz estaba en `ShoulderCamera.cs` (afectando a las `4` misiones):

1. **Volteo automático de hombro en `1` frame:** al rozar objetos a la derecha (`rightClear < 0.24 m`), el código previo invertía `ShoulderOffset.x` de `+0.55` a `-0.47 / -0.60` sin interpolación (`Mathf.Sign !=`), teletransportando la cámara al hombro izquierdo.
2. **Empujón lateral y elevación `+0.30 m`:** al tener un objeto a `< 1.15 m` detrás, empujaba `ShoulderOffset.x` hacia afuera y subía `VerticalArmLength` con discontinuidad en `camBack.y = 0.25`.
3. **Salto brusco al alejarse (`nearWall ? 1f : blend`) y pelea de 3 solucionadores:** `distBlend = 1f` también al recuperar distancia, conmutación de `follow.Damping`, `AvoidObstacles` compitiendo contra el sondeo manual y `OnCameraUpdated` sin sincronizar `currentDistance`.

### Solución aplicada (`Game/Assets/_Project/Player/Scripts/ShoulderCamera.cs`)
- Un único solucionador continuo dueño de la colisión (`follow.AvoidObstacles.Enabled = false`, `follow.Damping = Vector3.zero`), igualando la geometría exacta de `CinemachineThirdPersonFollow.GetRawRigPositions`.
- Encuadre fijo de hombro derecho (`ShoulderOffset.x` en `[0..+0.55]`, `VerticalArmLength` en `[0..+0.15]`): sondeo vertical primero (`Y = 1.55 -> 1.70 m`, evitando que cajas/barreras de cintura `<= 1.44 m` desplacen el pivote) y luego extensión lateral derecha con paso fino `0.06`, prohibiendo volteos al hombro izquierdo y tirones verticales.
- Retroceso inmediato solo ante contacto real (`0` paredes atravesadas / `0` pantallas negras) y recuperación exponencial siempre suave (`recoverDistBlend`, `recoverPivotBlend`); la comprobación final de solapamiento solo retrocede hacia adentro y nunca salta hacia afuera, y el respaldo `OnCameraUpdated` sincroniza `currentDistance` si recorta. Se conserva Opción A (`ShadowCastingMode.ShadowsOnly` bajo `0.46 m` / restauración sobre `0.54 m`).

### Validación ejecutada en Play Mode (`0` errores propios / `2 327` frames)

| Escenario probado | Frames | Solapamientos | Volteos hombro (`< 0`) | `maxVertArm` | `maxOutStep` | `maxShJump` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Mission04` · Punto exacto cajas (`S01_Crates_01`) + caminata rozando | 400 | 0 | 0 | `0.150` | `0.000 m` | `0.000 m` |
| `Mission04` · Caminata pegado a muro `S01_EastTruss` y separación | 404 | 0 | 0 | `0.150` | `0.032 m` | `0.005 m` |
| `Mission04` · `6` barridos `360°` (`420°/s`: cajas, farola, `4` rincones `90°`) | 1 014 | 0 | 0 | `0.150` | `<= 0.157 m` | `<= 0.139 m` |
| `Mission03` · Regresión `3` barridos `360°` (`420°/s`: spawn y muros vestíbulo) | 509 | 0 | 0 | `0.150` | `<= 0.031 m` | `<= 0.005 m` |

Evidencia visual en el mismo punto de la captura del usuario: [M04_QA_CameraFix_CrateSpot.png](Evidence/MISSION04/M04_QA_CameraFix_CrateSpot.png) (`shX = 0.550`, `vArm = 0.150`, `dist = 3.20`).

---

## 5. Corrección de pisos, renovación PBR `2048 px` y entorno de cañón fluvial (`MISSION04-02`, 2026-12-02)

Tras el playtest del autor en `Mission04` se atendieron tres hallazgos integrales: (1) hundimiento visual de pies en el piso interior de Sector 02, (2) materiales planos/repetitivos o con `_BaseMap` vacío y (3) sensación de viaducto suspendido sobre pilares en la nada sin contexto arquitectónico ni luz solar real.

### 5.1 Auditoría y corrección de pisos y colisionadores (`2` fallos raíz corregidos)
1. **Bahía inferior de la Torre de Señalización (`Viaduct_SignalTower` en `Tools/Art/build_viaduct_lab_kit.py`):** la malla contenía una losa interior sólida de `12.2 × 9.2 × 0.32 m` a `Y = +0.32 m` sin colisionador sobre el piso real `S02_YardDeck` (`Y = 0.00 m`), enterrando ~`32 cm` las botas de jugadores e infectados. **Corrección:** retirada la losa interior completa conservando únicamente zócalos perimetrales bajo los muros traseros y laterales (`0` triángulos horizontales elevados en la bahía transitable).
2. **Escaleras de acero de Sector 02 (`Viaduct_CatwalkStair_Hero` en `Tools/Art/build_viaduct_lab_kit.py`):** las vigas laterales bajaban a `Z = -0.14 m`, provocando que `finalize_mesh(ground=True)` elevara ambas escaleras (`S02_StairEast_Hero`, `S02_StairWest_Hero`) `+15 cm` (`Y = 3.75 m` en el descanso superior frente a `S02_CatwalkDeck_Col = 3.60 m`). **Corrección:** vigas recortadas estrictamente a `Z >= 0.00`, dejando el descanso superior al ras exacto de `Y = 3.600 m`.
3. **Legibilidad de señalización:** bajado `Sign_Contrapesos_Frame` a `(-24.00, 3.16, 81.25)` para evitar cualquier recorte de la línea superior bajo la viga de la pasarela.

### 5.2 Texturas PBR `2048 × 2048` sin costuras y UVs a escala real (`0` materiales sin mapa base)
- Nuevo generador reproducible `Tools/Art/build_viaduct_pbr_textures.py` (ejecutable con Python embebido de Blender 5.2 / `numpy`): genera **`7` juegos PBR sin costuras de `2048 × 2048` (`21` PNGs: BaseColor sRGB, Normal OpenGL y Surface RGBA `[R=Metallic, G=AO, A=Smoothness]`)** en `Game/Assets/_Project/Art/Environment/Viaduct/Textures/Surfaces/`:
  - `T_ViaductDeck_Slabs` (losas de hormigón vertido con juntas de alquitrán, árido fino y fisuras orgánicas sutiles).
  - `T_ViaductWall_Formwork` (paneles de hormigón encofrado brutalista con veta de tabla, juntas rebajadas, tirantes y chorretones de óxido).
  - `T_ViaductSteel_Riveted` (planchas de acero estructural remachado y cepillado con óxido en bordes).
  - `T_ViaductCatwalk_Grate` (rejilla industrial de chapa diamantada en relieve a `45°`).
  - `T_ViaductBallast_Track` (balasto de granito triturado, traviesas de madera creosotada y placas metálicas oxidadas).
  - `T_CliffRock_Stratified` (roca basáltica estratificada con deformación orgánica y musgo alpino).
  - `T_RiverWater_Canal` (agua de canal fluvial con ondas direccionales y tono turquesa-pizarra profundo).
- Cableados los `9` materiales de superficie en `Game/Assets/_Project/Art/Environment/Viaduct/Materials/` (`M_ViaductConcreteDeck`, `M_ViaductDeckWet`, `M_LabConcreteTiled`, `M_ViaductSteelSolid`, `M_ViaductCatwalkGrate`, `M_ViaductAirlockFloor`, `M_ViaductTrackBallast`, `M_ViaductCliffBasalt`, `M_ViaductGorgeWater`), confirmando **`0` materiales no emisivos con `_BaseMap == NULL`** en `Mission04_ViaductEnvironment`.
- Generadas **`52` mallas persistentes con UVs proporcionales al metro real** en `Game/Assets/_Project/Art/Environment/Viaduct/Meshes/*.asset` para andenes, patios, lecho de vía, descansos, muros, compuertas y bastiones de muelle, eliminando el estiramiento UV de los cubos primitivos.

### 5.3 Ampliación del kit Blender (`16 -> 19` FBX) y reconstrucción ambiental del cañón fluvial
- Añadidas `3` mallas héroe esculpidas no cúbicas en `Tools/Art/build_viaduct_lab_kit.py` -> `ArtSource/Environment/ViaductLab_Kit.blend` -> `Game/Assets/_Project/Art/Environment/Viaduct/`:
  - `Env_RockyCliff_Hero.fbx` (`440` tris, acantilado basáltico desplazado con material `M_ViaductCliffBasalt`).
  - `Env_PineTree_Cluster.fbx` (`632` tris, grupo de `3` coníferas alpinas sobre montículo rocoso con material dedicado `VS_PineFoliage`).
  - `Env_DamWall_Hero.fbx` (`1 120` tris, presa hidroeléctrica monumental de hormigón con contrafuertes, compuertas, aliviaderos, sala de turbinas y grúa pórtico).
- Reforzados los shaders procedurales de los `3` atlas Cycles `2048 px` (`VS_ConcreteWeathered`, `VP_ConcreteMid`, `VP_BrickOxide`, `VP_SteelTread`). Auditoría Blender `qa_check.py --profile game`: **`19/19` aprobados con `0` errores** y `0` advertencias en `export_asset.py --preset unity`.
- Reconstruido `04_DawnGorgeBackdrop` (`95` elementos de paisaje anclados y sin colisionadores sobre zona jugable):
  - Canal fluvial elevado de `Y = -18.2 m` a **`Y = -7.6 m`** (`BG_RiverCanal_Water` con `M_ViaductGorgeWater`).
  - Sustituidos los pilares aislados por bastiones y muelles macizos de hormigón encofrado con tajamares descendiendo directamente al agua bajo Sector 01, Sector 02, estribo sur del puente, península norte del Laboratorio (`Z = 137.8`) y malecón occidental (`X = -102`), conservando un canal navegable claro de `26 m` justo bajo el puente basculante.
  - Presa hidroeléctrica `BG_HydroDam_SouthWest` río abajo (`Y = -9.6`), escombros de viaducto colapsado cayendo al cauce, siluetas urbanas lejanas en la ribera oeste (`City_Facade_Apartment`, `City_Facade_Shopfront`, `Prop_Container`) enlazando con `Mission01–03`, `17` riscos `Env_RockyCliff_Hero` solapados en cordillera continua (retirados los `9` cubos grises de fondo) y `21` grupos de pinos `Env_PineTree_Cluster` firmemente asentados.
- **Iluminación solar restaurada:** reactivada la luz direccional `Daylight` (heredada desactivada de `Mission03` subterráneo) con rotación `(28°, 146°, 0°)`, tono dorado de amanecer `#FFE0BD`, intensidad `2.05` y sombras suaves, coordinada con `M_ViaductDawnSky.mat`, ambiente trilight y niebla alpina (`fogDensity = 0.0028`). Regenerada la portada `Game/Assets/_Project/UI/Art/ViaductoRoto.png` (`1920 × 1080`).

### 5.4 Validación ejecutada en Play Mode (`MISSION04-02`, `0` errores propios / `0` advertencias propias)

| Prueba ejecutada | Resultado medido |
| --- | --- |
| Auditoría `NavMesh` y materiales de entorno | PASS · **`32/32` spawns válidos**, **`0` materiales no emisivos con `_BaseMap == NULL`** |
| Piso interior Torre de Señalización (`TOWER_BAY_FLOOR`) | PASS · jugador en `(-24.000, 0.025, 84.800)`, `grounded = True`, botas completas sobre losas húmedas sin recorte visual |
| Escalera corregida al ras `Y = 3.600 m` (`STAIR_UP_FIXED`) | PASS · `479` frames de subida hasta `(-10.800, 3.625, 71.833)`, **`notGnd = 0`**, **`falseJump = 0`** |
| Rendimiento con horda activa + luz solar + nuevas texturas `2048 px` (`OVERHAUL_HORDE_FPS`) | PASS · **`13` infectados activos**, `303` frames, **`189.4 FPS` promedio** (`min = 86.4 FPS`) |
| Portada renovada `ViaductoRoto.png` en `MainMenu` (`Preparación`) | PASS · encuadre nítido del canal fluvial, puente levantado, acantilados con pinos y fachada del Laboratorio |

### Evidencia visual actualizada (`Docs/Tests/Evidence/MISSION04/`)
- Bahía inferior de Torre con piso corregido (mismo sector reportado por el autor): [M04_QA_Sector02_TowerBayFixed.png](Evidence/MISSION04/M04_QA_Sector02_TowerBayFixed.png)
- Inicio jugable Sector 01 con luz solar, losas `2048 px`, balasto y cañón fluvial: [M04_QA_Sector01_Start.png](Evidence/MISSION04/M04_QA_Sector01_Start.png)
- Pasarela elevada `+3.60 m` con chapa diamantada y cordillera con pinares: [M04_QA_Sector02_Catwalk.png](Evidence/MISSION04/M04_QA_Sector02_Catwalk.png)
- Combate en Sector 03 con puente basculante, río canalizado y Laboratorio iluminado: [M04_QA_Sector03_CombatBridge.png](Evidence/MISSION04/M04_QA_Sector03_CombatBridge.png)
- Preparación en `MainMenu` con portada renovada: [M04_QA_MainMenu_Selector.png](Evidence/MISSION04/M04_QA_MainMenu_Selector.png)
- Vistas de entorno completas: [M04_View01_TrainPortal.png](Evidence/MISSION04/M04_View01_TrainPortal.png) · [M04_View02_SignalTower.png](Evidence/MISSION04/M04_View02_SignalTower.png) · [M04_View03_DrawbridgeLab.png](Evidence/MISSION04/M04_View03_DrawbridgeLab.png) · [M04_View04_BridgeLoweredLab.png](Evidence/MISSION04/M04_View04_BridgeLoweredLab.png)

---

## 6. Pase integral post-playtest de campaña (`CAMPAIGN-POLISH-01`, 2026-12-03)

Tras la prueba completa del juego por parte del autor, se corrigieron los `8` puntos reportados abarcando audio, colisiones de vacío en Nivel 2, barandas/hitboxes/letreros en Nivel 4, UI de pausa/resultados/sala, carryover de armas entre capítulos y gestión flexible de clases en Sala cooperativa:

1. **Eliminado silbido de pájaro en disparos (`Tools/Audio/synthesize_audio.py`):** retiradas las dos resonancias sinusoidales descendentes agudas (`2520 -> 2300 Hz` a `0.235 s` y `3360 -> 3030 Hz` a `0.320 s`) en `weapon()` que generaban un pitido tipo pájaro al final de cada disparo. Regenerados `Pistol1..5.wav` y `Rifle1..5.wav` (`--weapons`, `48 kHz`), verificados por FFT (`tail_rms = 0.0004–0.0025`, relación pico/mediana `3.6x–4.2x`, cero tono puro residual).
2. **Sellado de caídas al vacío en `Mission02.unity` (`67 -> 0` puntos de vacío):** la auditoría por flood-fill detectó `15` zonas abiertas en `Mission02` (`5` callejones de spawn `Ave_EastAlley`, `Ave_WestAlley`, `Plaza_WAlley`, `Plaza_EAlley1` y `Plaza_EAlley2` sin muros laterales detrás de las fachadas, más `5` juntas de cordón). Se añadieron `10` muros laterales sólidos en `Layer 0` emparejando material/altura (`6.40 m`), `2` subsuelos de seguridad bajo los cordones y se rehorneó `NavMeshSurface`: **`6 415` celdas comprobadas, `0` caídas al vacío y `29/29` spawns válidos**. Auditadas también `Mission01` (`6 729` celdas, `0` vacíos), `Mission03` (`1 608` celdas, `0` vacíos) y `Mission04` (`6 501` celdas, `0` vacíos).
3. **Barandas de Sector 02, hitboxes de props y letreros en `Mission04.unity`:**
   - **Barandas de descansos Este y Oeste (`02_SignalTowerYard`):** reconstruidas cerrando ambos huecos de `1.26 m` en las esquinas interiores entre las escaleras y la pasarela central, alineando el riel exterior con las barandas de escalera, añadiendo zócalos inferiores de chapa (`kickplates`) y postes intermedios uniformes.
   - **Hitboxes ajustadas al milímetro (sin aire bajo los pies):** recortados `S01_Crates_01_Col`, `S02_Crates_E_Col` y `S03_Crates_E_Col` de `1.44 m` (sobraban `+41 cm` arriba y `+38 cm` por lado) al tamaño visual exacto `1.03 m`; recortados `S01_Barrier_01_Col`, `S02_Barrier_NW_Col` y `S03_Barrier_Mid_Col` de `1.10 m` a `0.92 m`; ajustados `S01_Quarantine_01_Col` y `S03_Quarantine_W_Col` a `2.08 m`. Rehorneado `NavMeshSurface` (`32/32` spawns válidos).
   - **Letreros simplificados, sin rojo UI y sin flotar (`Tools/Art/build_viaduct_signs.py` + `Mission04.unity`):** rediseñadas las `6` placas como chapas metálicas industriales/ferroviarias desgastadas (pizarra mate y esmalte claro sobrio para el Laboratorio, sin franjas rojas/cian de interfaz y sin emisión en `M_Sign_*.mat`). Montado `Sign_TorreDesvio_Frame` (que flotaba a `5.86 m` de la cercha) sobre `2` postes de acero anclados al ras del cordón Este (`X = 3.48`), montado `Sign_PasarelaControl_Frame` (que flotaba `65 cm` sobre la baranda) con `2` postes de acero desde la pasarela (`Y = 3.60`), y fijados con ménsulas/anclaje al ras `Sign_ViaductoNorte`, `Sign_Contrapesos`, `Sign_PuenteBasculante` y `Sign_LaboratorioNorte`.
4. **Carryover completo de armas y suministros entre misiones (`NextMission`):** añadido `PlayerCarryover` en `LobbyTravel` (`LobbyRoom.cs`), guardado por jugador en `MissionDirector.RPC_NextMission()` (arma 1/2, cargadores, reservas, ranura equipada, botiquines, cajas de munición y cargas/temporizador de granadas) y restaurado autoritativamente en `GameSession.PlayerJoined()` (`PlayerCombat.ApplyMissionCarryover`, `PlayerVitals.MissionStartMedkits`, `GrenadeAbility.ApplyMissionCarryover`, salud reiniciada a `100` para evitar aparecer caído, y conservando el equipo de llegada ante `RPC_Retry` previo a checkpoint). Corregido además el offset de aparición de `GameSession` por índice secuencial con proyección `NavMesh` para que clases duplicadas nunca se solapen al nacer.
5. **Sala cooperativa flexible (sin bloqueo de 4 jugadores) y mejoras de clase en sala (`LobbyRoom.cs`, `LobbyMenu.cs`, `ClassMenu.cs`, `FrontEnd.cs`, `MainMenu.unity`):**
   - Eliminado el bloqueo de clases ocupadas en `LobbyRoom.Available()` (autoasignación diversa al entrar, pero cualquier jugador puede cambiar libremente a cualquiera de las `4` clases incluso con `4` jugadores presentes; los botones muestran nivel `N#` y cuántos compañeros la usan sin deshabilitarla). `RPC_Select` sincroniza clase, nivel y nombre en un solo RPC atómico.
   - Añadido botón **`Clases y mejoras`** (`LobbyClassesButton`) en la barra inferior de `Lobby` en `MainMenu.unity`, abriendo `ClassMenu` (`OpenForLobby`) sin desconectar el `NetworkRunner`: permite comprar mejoras (`N1..N4`) o cambiar operador (`USAR EN SALA`) y volver a `Lobby` sincronizando el nivel actualizado al instante.
6. **Corrección integral de UI (`MainMenu.unity`, `SessionPresenter.cs`, `Mission01–04.unity`):**
   - **`Pause` / `Controls guide` (`Mission01–04`):** ampliada `Pause card` a `1080 × 520` y encajado `Controls guide` (`612 × 318`) 100 % dentro de la tarjeta (antes sobresalía `152 px` por la derecha), y actualizados los subtítulos por defecto por escena.
   - **`Result` (`Siguiente misión`, `Mission01–04`):** corregido el doble tintado que oscurecía casi a negro `Siguiente misión` (`Image.color = Color.white` + `normalColor` carmesí `#9E2938`), ampliada la tarjeta a `680 × 456`, unificados los `3` botones a `500 × 48` y espaciados bajo `Label` (`600 × 168`) sin solapamientos.
   - **`MainMenu` (`Lobby` y `Preparation`):** ajustada tipografía y márgenes de `HostMissionControls` (`01 ABRIR PASO`, `02 AVENIDA`, `03 METRO`, `04 VIADUCTO`, `NORMAL`, `DIFÍCIL`) y cableado `FrontEnd.startingEquipment` para reflejar dinámicamente la clase equipada en Solo o indicar clase en sala en Cooperativo.

### Validación ejecutada en Play Mode (`CAMPAIGN-POLISH-01`, `0` errores propios / `0` advertencias propias)

| Prueba ejecutada | Resultado medido |
| --- | --- |
| Audio de disparos (`Pistol1..5`, `Rifle1..5`) | PASS · FFT sin pico sinusoidal en cola (`tail_rms = 0.0004–0.0025`, `3.6x–4.2x`), reproducción en Play Mode sin errores |
| Flood-fill de vacío en las `4` misiones | PASS · `Mission01`: `0` (`6 729` celdas), `Mission02`: `0` (`6 415` celdas, `29/29` spawns), `Mission03`: `0` (`1 608` celdas), `Mission04`: `0` (`6 501` celdas, `32/32` spawns) |
| Sala cooperativa + `Clases y mejoras` en vivo + `4/4` clases flexibles | PASS · `COOP_PREP_EQUIP` dinámico, `LOBBY_CONNECTED` (`3.7 s`), `FLEXIBLE_CLASSES_AVAILABLE = 4/4`, `IN_LOBBY_CLASSES runnerAlive = True` (`ACTIVA / EN SALA`), cambio `USAR EN SALA -> EN USO EN SALA`, retorno a `Lobby` con `stillListed = True` y `syncedClass = Medic` |
| UI `Pause`/`Controls`, `Result` (`3` botones) y carryover `Mission01 -> Mission02` | PASS · `M01_BEFORE_NEXT: Rifle(23/90) + Bat + 2 medkits + 1 crate + 42 HP` -> `M02_AFTER_NEXT: sameRunner = True, Rifle(23/90) + Bat + 2 medkits + 1 crate + 100 HP`; `Ave_EastAlley` sellado (`south@2.20`, `north@2.20`) |
| Hitboxes sobre cajas y barreras en `Mission04` Play Mode | PASS · `S01_Crates_01`: `visTopY = 1.026 == colTopY = 1.026`, `playerY = 1.051` (`grounded = True`); `S01_Barrier_01`: `visTopY = 0.920 == colTopY = 0.920`, `playerY = 0.945` (`grounded = True`) |

### Evidencia visual (`Docs/Tests/Evidence/MISSION04/`)
- Sala cooperativa renovada con `Clases y mejoras` y clases flexibles: [UI_QA_LobbyUpdated.png](Evidence/MISSION04/UI_QA_LobbyUpdated.png)
- Pantalla `Clases` abierta desde sala sin desconectar: [UI_QA_LobbyClasses.png](Evidence/MISSION04/UI_QA_LobbyClasses.png)
- Menú de pausa con `Controls guide` encajado dentro de la tarjeta: [UI_QA_PauseControls.png](Evidence/MISSION04/UI_QA_PauseControls.png)
- Panel de resultados con `Siguiente misión` en carmesí y botones uniformes: [UI_QA_Result3Buttons.png](Evidence/MISSION04/UI_QA_Result3Buttons.png)
- Barandas corregidas Sector 02 (`Mission04`): [M04_QA_RailingsFixed_East.png](Evidence/MISSION04/M04_QA_RailingsFixed_East.png) · [M04_QA_RailingsFixed_West.png](Evidence/MISSION04/M04_QA_RailingsFixed_West.png)
- Letreros metálicos sobrios montados sobre postes/estructura: [M04_QA_Sign2Fixed.png](Evidence/MISSION04/M04_QA_Sign2Fixed.png) · [M04_QA_Sign1And5Fixed.png](Evidence/MISSION04/M04_QA_Sign1And5Fixed.png)
- Botas apoyadas sin hueco de aire sobre `S01_Crates_01`: [M04_QA_CrateHitboxFixed.png](Evidence/MISSION04/M04_QA_CrateHitboxFixed.png)

> Nota de control de versiones (Regla 5): todos los cambios de `CAMPAIGN-POLISH-01` quedan guardados y validados en el árbol de trabajo; no se ejecutó `git commit` automático porque existían cambios previos sin commitear en archivos compartidos (`PlayerCombat.cs`, `PlayerVitals.cs`, `SessionPresenter.cs`, `Tools/Audio/synthesize_audio.py`, `Docs/DECISIONS.md`) pertenecientes al paquete `combat-feedback` (`4a35584`) y a `ART-GR-03` (`Grenadier`), evitando mezclar cambios ajenos en el mismo commit.




