# MISSION03-01 · Nivel 3 «Línea subterránea» (`Mission03.unity`)

Fecha: 2026-11-28 · Entorno: Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`, Cinemachine `3.1.7`, Timeline `1.8.12`) y Blender `5.2.3 LTS`.  
Commits de la entrega: Hito 3A (`05acec6`), Hito 3B (`47c6d7a`), Hito 3C (este commit).

## Resumen del entregable

Primera versión completa y jugable de `Mission03.unity` («Línea subterránea») como continuación diegética directa del cierre de `Mission02` («Avenida cortada»), reutilizando sin regresiones `MissionDirector.cs`, `GameSession.cs`, `LobbyRoom.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `EnvironmentWearLit.shader` y todo el sistema individual/cooperativo vigente (`1–4` jugadores, checkpoints Normal, reinicio Difícil, respiro post-aguante de `14 s`, spawn adaptativo de 4 niveles, desangrado `60 s` + espectador, placas compactas, curación a aliados `F`/`H`, recarga automática y continuación directa entre misiones).

No se modificaron los modelos/rigs de los 4 personajes jugables, `Player.prefab` ni `WeaponGrip.cs`. No se generó build Windows.

## 1. Hito 3A · Kit modular subterráneo y Tren héroe en Blender 5.2.3 LTS (`05acec6`)

- Generador reproducible: `Tools/Art/build_subway_metro_kit.py` -> fuente editable `ArtSource/Environment/SubwayMetro_Kit.blend` -> `18` FBX exportados en `Game/Assets/_Project/Art/Environment/Subway/`.
- `3` atlas PBR `2048 × 2048` horneados en Cycles CPU (`M_SubwayArchitecture_Atlas.mat`, `M_SubwayProps_Atlas.mat`, `M_MetroTrainHero_Atlas.mat`) sobre `LineaDeRuptura/EnvironmentWearLit.shader` (GPU Instancing, humedad en zócalos, charcos, Vertex Color `Col`).
- `6` placas señaléticas opacas `1024 × 256` generadas con `BarlowCondensed-SemiBold.ttf` (`M_Sign_CorredorTecnico`, `M_Sign_SubestacionTraccion`, `M_Sign_TercerRiel`, `M_Sign_AndenLineaNorte`, `M_Sign_TrenEvacuacion`, `M_Sign_AccesoSellado`; URP/Lit `ZWrite On`, `Cull Back`).
- Perfil de post-procesado propio: `Game/Assets/Settings/VP_Subway.asset` (ACES, Bloom contenido, ColorAdjustments, SplitToning, Vignette).
- Auditoría Blender (`qa_check.py --profile game`): **`18/18` aprobados con `0` errores** y `0` advertencias de exportación FBX.

| Malla FBX | Atlas | Triángulos | QA (`--profile game`) |
| --- | --- | ---: | --- |
| `Subway_StairEntry_Hero` | Architecture | 2 448 | PASS (0 errores) |
| `Subway_StationVault` | Architecture | 1 556 | PASS (0 errores) |
| `Subway_TunnelArch` | Architecture | 1 424 | PASS (0 errores) |
| `Subway_WallTiled` | Architecture | 904 | PASS (0 errores) |
| `Subway_PlatformTrack` | Architecture | 1 548 | PASS (0 errores) |
| `Subway_ColumnTiled` | Architecture | 484 | PASS (0 errores) |
| `Subway_SecurityGateFrame` | Architecture | 584 | PASS (0 errores) |
| `Subway_SecurityGateLeaf` | Architecture | 484 | PASS (0 errores) |
| `Subway_TicketBooth` | Props | 900 | PASS (0 errores) |
| `Subway_TurnstileBank` | Props | 1 020 | PASS (0 errores) |
| `Subway_StationBench` | Props | 1 004 | PASS (0 errores) |
| `Subway_PowerConsole` | Props | 824 | PASS (0 errores) |
| `Subway_LuggageBarricade` | Props | 704 | PASS (0 errores) |
| `Subway_MaintenanceCart` | Props | 3 368 | PASS (0 errores) |
| `Metro_TrainCab_Hero` | MetroTrainHero | 4 176 | PASS (0 errores) |
| `Metro_TrainCar_Hero` | MetroTrainHero | 4 804 | PASS (0 errores) |
| `Metro_TrainDoor_Left` | MetroTrainHero | 352 | PASS (0 errores) |
| `Metro_TrainDoor_Right` | MetroTrainHero | 352 | PASS (0 errores) |

## 2. Hito 3B · Escena `Mission03.unity`, colisiones, NavMesh y cinemáticas (`47c6d7a`)

- **Sellado hermético subterráneo:** luz solar desactivada, `skybox = null`, `VP_Subway.asset`, sin lluvia bajo tierra, cierres físicos en toda la bóveda/portales de túnel + colisionadores perimetrales de respaldo (`>= 4.5 m`).
- **Estructura en 3 sectores / 3 aguantes:**
  1. **Sector 01 — Vestíbulo de acceso `METRO · LÍNEA NORTE` (`Advance -> Hold [60 s] -> Exit`):** escalera descendente desde la persiana metálica sellada `METRO · LÍNEA NORTE` / `SALIDA SUPERFICIE · SELLADA`, taquilla, torniquetes dañados, barricadas de equipaje y consola de `Gate1_ServiceGate`.
  2. **Sector 02 — Corredor técnico y subestación de vías (`PowerA -> PowerB -> PumpHold [80 s] -> Yard`):** trazado guiado en L/S, vagón de mantenimiento detenido (`S02_MaintenanceCart`), subestación sur (`Panel_PowerA`, fusibles de tracción), sala técnica norte (`Panel_PowerB`, tercer riel) y `Gate2_PlatformGate` con checkpoint Normal.
  3. **Sector 03 — Andén principal «Línea Norte» y tren de evacuación (`Yard -> ExtractionHold [95 s] -> Evacuate -> SealExit`):** estación abovedada con columnas de azulejo, bancas, franja amarilla, foso de vías y tren héroe articulado de 3 módulos (`Hero_MetroTrain_Assembly`: `Train_RearCab` + `Train_BoardingCar` transitable con puertas corredizas `Train_Door_Left/Right` + `Train_LeadCab`), sincronizado con `SubwayTrainSequence.cs` (faros frontales, luz interior, balizas pulsantes, zumbido `Pumps.wav`, apertura de puertas en `Evacuate` y retorno automático a estación al reintentar).
- **Spawns, recursos y NavMesh:** `30/30` puntos de spawn de infectados sobre `NavMesh` (`8/8/10/4`), `15/15` suministros válidos (`1` Fusil, `1` Bate, `3` Estaciones de munición, `4` Fusiles de reserva, `6` Botiquines), `NavMeshModifierVolume` en obstáculos, `NavMeshObstacle` en las `3` compuertas metálicas y `7/7` tramos `PathComplete` hasta el interior de `Train_BoardingCar`.
- **Auditoría de holguras y AntiClimb:** `0` pasos estrechos (`0.05–1.05 m`) prop-a-prop y prop-a-pared; `7` volúmenes `AntiClimbVolume` en Layer 2 (`Ignore Raycast`) al ras interior sobre `S01_TicketBooth`, `S02_PowerA_Gen`, `S02_MaintenanceCart`, `Train_LeadCab`, `Train_RearCab` y mitades norte/sur de `Train_BoardingCar` (dejando libre el vano de abordaje de `2.88 m`).
- **Cinemáticas persistentes (`CinemachineTrack` + `CinematicPresenter.UsesCinemachine`):**
  - `Game/Assets/_Project/Timeline/Mission03_Intro.playable` (`8.60 s`, saltable con `Espacio`/`Enter`): 2 planos (`CM_M03_IntroStairs` desde la escalera sellada `METRO · LÍNEA NORTE` y `CM_M03_IntroVestibule` recorriendo el vestíbulo en penumbra) con subtítulos propios en `MissionCatalog.cs`.
  - `Game/Assets/_Project/Timeline/Mission03_Outro.playable` (`9.00 s`): 2 planos (`CM_M03_OutroDock` y `CM_M03_OutroTunnel`) acompañando la animación real `Mission03_OutroTrain_Depart.anim` que desplaza `Hero_MetroTrain_Assembly` desde `Z = 86.0 m` hasta `Z = 166.0 m` (`+80 m`) adentrándose en el túnel norte.

## 3. Hito 3C · Integración campaña/menú/sala y validación ejecutada en Play Mode

### Cambios integrados en Hito 3C
- Añadida `Assets/_Project/Scenes/Mission03.unity` a `Game/ProjectSettings/EditorBuildSettings.asset` (índice `4`, habilitada).
- Activada `MissionId.Mission03_LineaSubterranea` (`Playable = true`) en `MissionCatalog.cs` con textos de interacción, objetivos, subtítulos Intro/Outro y detalle de victoria.
- Portada capturada `Game/Assets/_Project/UI/Art/LineaSubterranea.png` (`1920 × 1080`) conectada en `MainMenu.unity` (`FrontEnd`, `LobbyMenu`) y `MissionLoading.unity` (`MissionLaunch`), corrigiendo de paso el índice `missionCovers[1]` previo de `AvenidaCortada.png`.
- Botón `03 LÍNEA SUBTERRÁNEA` conectado en `FrontEnd.cs` (Individual) y `LobbyMission03` en `LobbyMenu.cs` / `MainMenu.unity` (anfitrión de Sala cooperativa), más subtítulo de pausa `"RED DE METRO"` en `SessionPresenter.cs`.
- Correcciones detectadas durante QA visual en Play Mode: `PostPlaybackState.Inactive` + `removeStartOffset = false` en los `5` clips de `Mission03_Intro.playable` y `Mission03_Outro.playable`, y desactivación garantizada de cámaras virtuales hijas en `CinematicPresenter.Finish()` para retorno inmediato a `ShoulderCamera`.

### Resultados verificados en Play Mode real (`0` errores propios en Console)

| Prueba ejecutada | Resultado medido |
| --- | --- |
| Selector Individual `MainMenu` (`03 LÍNEA SUBTERRÁNEA` + `LineaSubterranea.png`) | PASS · ficha, portada y arranque limpio hacia `Mission03.unity` (`MissionDirector` `IsValid = true`, `15` `WorldPickup`, `1` `Player`) |
| Selector Sala cooperativa `LobbyMenu` (`01` / `02` / `03` + `Normal` / `Difícil`) | PASS · botón `LobbyMission03` legible y alineado en `HostMissionControls` |
| `Mission03_Intro.playable` (2 planos Cinemachine + subtítulos + retorno) | PASS · `Shot 1` `CM_M03_IntroStairs` (`t = 1.80 s`) -> `Shot 2` `CM_M03_IntroVestibule` (`t = 6.20 s`) -> retorno automático a `ShoulderCamera` |
| Menú de pausa (`SessionPresenter`) | PASS · muestra `"LÍNEA SUBTERRÁNEA  /  RED DE METRO"` |
| Barrido `Physics.CapsuleCast` (`r = 0.28–0.30 m`) en rutas `NavMesh` con compuertas abiertas | PASS · `0` bloqueos de entorno en `PlayerStart -> Mechanism_Gate1` (`4` esquinas), `Gate1 -> DestTech` (`5`), `DestTech -> PowerA` (`4`), `PowerA -> PowerB` (`6`), `PowerB -> CheckpointPlatform` (`8`), `CheckpointPlatform -> Dispatch` (`3`) y `Dispatch -> Evacuation_Train` (`0` bloqueos de geometría) |
| Progresión completa de los 3 sectores / 3 aguantes | PASS · `Hold` (`60.0 s`) -> `Gate1Y = 4.60` -> `PowerA` (`CheckpointSerial = 2`) -> `PowerB` -> `PumpHold` (`80.0 s`) -> `Gate2Y = 4.60` -> `Yard` (`CheckpointSerial = 3`) -> `ExtractionHold` (`95.0 s`) -> `Evacuate` (`Gate3Y = 4.60`, `DoorL = +1.93`, `DoorR = -1.93`) -> `SealExit` -> `Success` |
| Rendimiento con `>= 10` infectados activos en Andén Principal | PASS · **`12` infectados vivos simultáneos**, promedio **`127.8 FPS`** sobre `90` frames (`Headlight0 = 18.0`, `Interior0 = 6.5`, `TrainHumPlaying = True`) |
| `Mission03_Outro.playable` (animación real del tren hacia el túnel norte) | PASS · `Hero_MetroTrain_Assembly.z`: `85.79 m (0.50 s) -> 87.19 m (2.01 s) -> 94.05 m (3.40 s) -> 108.04 m (5.00 s) -> 127.82 m (6.51 s) -> 150.29 m (8.00 s) -> 166.00 m (fin)` |
| Pantalla de victoria y reintento (`RPC_Retry`) | PASS · `"MISIÓN COMPLETADA"`, `+200 puntos`, `RetryInteractable = True`, `NextMissionActive = False`; tras `RPC_Retry`, tren restaurado exactamente en `Z = 86.00 m` y puertas cerradas (`0.69`) |
| Continuación directa `Mission02 -> Mission03` en misma sesión Photon | PASS · en victoria de `Mission02` aparece `"Siguiente misión · Línea subterránea"` activo; al pulsar (`RPC_NextMission`) carga `Mission03.unity` manteniendo el **mismo `NetworkRunner`** (`sameRunner = True`, `entity = 568105589213643288`, `Stage = Advance`, `Pickups = 15`, `0` errores Console) |

### Evidencia visual revisada (`Docs/Tests/Evidence/MISSION03/`)

- Menú selección Nivel 3: [M03_QA_01_MainMenu_LevelSelect.png](Evidence/MISSION03/M03_QA_01_MainMenu_LevelSelect.png)
- Sala cooperativa (3 misiones): [M03_QA_02_Lobby_3Missions.png](Evidence/MISSION03/M03_QA_02_Lobby_3Missions.png)
- Intro plano 1 (escaleras `METRO · LÍNEA NORTE`): [M03_QA_03_Intro_Stairs.png](Evidence/MISSION03/M03_QA_03_Intro_Stairs.png)
- Intro plano 2 (vestíbulo): [M03_QA_04_Intro_Vestibule.png](Evidence/MISSION03/M03_QA_04_Intro_Vestibule.png)
- Defensa final en andén (`12` infectados): [M03_QA_05_PlatformDefense_Horde.png](Evidence/MISSION03/M03_QA_05_PlatformDefense_Horde.png)
- Puertas del tren abiertas para abordaje: [M03_QA_06_TrainBoardingOpen.png](Evidence/MISSION03/M03_QA_06_TrainBoardingOpen.png)
- Outro plano 1 (tren saliendo del andén): [M03_QA_07_Outro_TrainDepart.png](Evidence/MISSION03/M03_QA_07_Outro_TrainDepart.png)
- Outro plano 2 (tren acelerando por túnel norte): [M03_QA_08_Outro_NorthTunnel.png](Evidence/MISSION03/M03_QA_08_Outro_NorthTunnel.png)
- Victoria `Mission02` con botón directo a `Mission03`: [M03_QA_09_M02NextMissionBtn.png](Evidence/MISSION03/M03_QA_09_M02NextMissionBtn.png)

## Cómo comprobar la función

1. Abrir `MainMenu.unity` en Unity y pulsar **Play**.
2. Probar **Campaña individual -> `03 LÍNEA SUBTERRÁNEA` -> Iniciar misión** y comprobar los dos planos de la intro (y el salto manteniendo `Espacio` o `Enter`), la pausa (`LÍNEA SUBTERRÁNEA / RED DE METRO`), los 3 aguantes (`60 s`, `80 s`, `95 s`), el abordaje dentro del vagón central iluminado y el tren acelerando por el túnel norte en la cinemática final.
3. En **Campaña cooperativa -> Crear sala**, comprobar que el anfitrión puede alternar entre `01`, `02` y `03` y sincronizar la elección.
4. Al completar `Mission02`, pulsar **`Siguiente misión · Línea subterránea`** para pasar directamente a `Mission03` sin salir de la sesión.

## Pendiente para el usuario

- Partida humana completa de principio a fin en `Mission03.unity` para validar sensaciones de ritmo, iluminación subterránea, equilibrio de oleadas y lectura diegética.
- Prueba cooperativa real en `2+` clientes sobre Photon Cloud (selección de `03` en sala, defensas conjuntas en el andén, abordaje de múltiples jugadores en `Train_BoardingCar` y continuación directa `Mission02 -> Mission03` entre clientes remotos).
- Decisión del autor antes de generar una nueva build Windows x64 con los 3 niveles.

---

## 4. Revisión post-playtest (`MISSION03-02`, 2026-11-29)

Tras la primera prueba jugable del autor se corrigieron y validaron en Play Mode (`0` errores propios en Console) los 6 hallazgos reportados:

1. **Escaleras `S01_StairEntry_Hero` y auditoría total de pisos:** reajustado `StairRampCol` al perfil exacto de los `14` peldaños (`step1_frontZ = -3.600 -> topStep_frontZ = -10.100`, ángulo `18.19°`), añadidos `StairTopLandingCol` (`Y = 2.42 m`), `StairCenterRailCol`, `StairCeilingCol` (`Y = 4.74 m`, bajo la luminaria fluorescente `4.78 m`) y `StairPortalLintelCol` (`Y = 3.86 m`), más colisionadores de techo en los `3` sectores (`S01_CeilingCamCol`, `S02_CeilingCamCol`, `S03_CeilingCamCol`) y `TrainCarRoofCamCol` (`ignoreFromBuild = true` para no afectar el `NavMesh` interior del vagón); añadido chequeo de suelo cercano en `PlayerPresentation.cs` (`0.58 m` con `Velocity.y <= 1.5`) y límite de elevación ante techos bajos en `ShoulderCamera.cs` (`camBack.y < 0.25`) para impedir falsas poses de salto/caída en rampas y evitar que la cámara corte luminarias del techo; reemplazada `S03_BoardingBridge` por `SmoothBoardingRamp` (`7.13°`, `0.00 -> 0.16 m`); auditoría de suelo en cuadrícula de `1.0 m` con `0` huecos y `0` escalones (`> 3 cm`), más `NavMeshSurface` (`7/7` `PathComplete`). Verificado en Play Mode subiendo y bajando toda la escalera con cámara inclinada `+24°` (`WalkUP`: `Z = -2.5 -> -11.5, Y = 0.05 -> 2.45, jumpUp = 0`; `WalkDOWN`: `anim = Walk, jumpDown = 0`; `maxCamY = 4.43 m`, sin solapar la luminaria del techo). [M03_FIX_01_StairsFixed.png](Evidence/MISSION03/M03_FIX_01_StairsFixed.png) · [M03_FIX_09_StairsCameraNoLampClip.png](Evidence/MISSION03/M03_FIX_09_StairsCameraNoLampClip.png).
2. **Muro fantasma en Compuerta 1 (`Gate1_ServiceGate`):** retiradas las paredes laterales inferiores (`Z = 0..3.56 m`) de `Subway_StationVault` (ahora bóveda aérea abierta `Z = 3.23..6.37 m` apoyada sobre ménsulas superiores). Al abrir `Gate1` (`Y = 4.60 m`), el vano queda 100 % despejado visual y físicamente (`DoorwayLinecastBlocked = False`), además de liberar los accesos laterales de spawn. [M03_FIX_03_Gate1OpenClear.png](Evidence/MISSION03/M03_FIX_03_Gate1OpenClear.png).
3. **Eliminación de puerta de garaje frente al tren (`Gate3_BoardingGate`):** retirado por completo `Gate3_BoardingGate_Frame` y la hoja industrial visible; `Gate3_BoardingGate_Leaf` pasa a bloqueo físico/NavMesh invisible en el plano exacto de las puertas corredizas reales del vagón (`X = 60.37`), y la tira LED de estado (`Gate3_BoardingGate_Hardware`, null-safe en `GateHardware.cs`) queda montada sobre el dintel del propio vagón (`Hero_MetroTrain_Assembly`) junto con `Sign_Platform_Train` suspendido sobre el andén y copy actualizado en `MissionCatalog.cs`. [M03_FIX_05_TrainNoGarageClosed.png](Evidence/MISSION03/M03_FIX_05_TrainNoGarageClosed.png) · [M03_FIX_06_TrainDoorsOpen.png](Evidence/MISSION03/M03_FIX_06_TrainDoorsOpen.png).
4. **Cámara contra paredes (`ShoulderCamera.cs` y `Main Camera` en `Mission01`, `Mission02` y `Mission03`):** reducido `nearClipPlane` de `0.30` a `0.10`, configurado `CinemachineThirdPersonFollow.AvoidObstacles` (`CameraRadius = 0.28`, `DampingIntoCollision = 0`, `DampingFromCollision = 0.25`) y añadido sondeo `SphereCast` lateral/trasero/techo en `ShoulderCamera.cs` para desplazar la cámara por fuera del hombro y ligeramente hacia arriba al pegarse a una pared, evitando tanto la pantalla negra como el colapso a primera persona dentro de la cabeza (`TEST_BACK_WALL`: `distToHead = 0.94 m`, `shoulderX = 0.71`, `vertArm = 0.47`; `TEST_RIGHT_WALL`: `clearFromWall = 0.36 m`, `distToHead = 3.25 m`). [M03_FIX_02_CameraWallProof.png](Evidence/MISSION03/M03_FIX_02_CameraWallProof.png).
5. **UI / HUD centrada y sin recortes (`Mission01`, `Mission02` y `Mission03`):** cambiado `CanvasScaler` a `ScreenMatchMode.Expand` (`1280 × 720`) para eliminar recortes en cualquier relación de aspecto; centrado real de `Pause card` (`anchor = 0.5, 0.5`), centrado dinámico de `ResultPanel` (`SessionPresenter.LayoutResultButtons` para `2` y `3` botones sin hueco vacío), ampliación de `Objective backing` (`636 × 94`, `21 pt`, cero truncado en 2 líneas + checkpoint) y renovación visual en paleta obsidiana-pizarra con filete carmesí y sombra/contorno en prompts y retícula. [M03_FIX_07_ResultPanelCentered.png](Evidence/MISSION03/M03_FIX_07_ResultPanelCentered.png) · [M03_FIX_08_PauseCentered.png](Evidence/MISSION03/M03_FIX_08_PauseCentered.png).
6. **Upgrade artístico de modelos 3D y texturas PBR `2048 px` (`Tools/Art/build_subway_metro_kit.py`):** corregida la proyección triplanar de azulejos cerámicos (`U = X + Y, V = Z` para juntas nítidas en muros verticales), añadido acero cepillado anisotrópico, concreto con vetas de humedad/Voronoi, veta de madera, relieve antiderrapante y AO reforzado (`14` muestras); remodelados los assets para eliminar siluetas en bloque (barrera Jersey trapezoidal con maletas redondeadas/asa telescópica/duffle cilíndrico, banca con patas curvas de hierro forjado y respaldo ergonómico, torniquetes bullnose redondeados, consola inclinada con diales analógicos/tuberías curvas, taquilla con escritorio interior/monitores/bolardos, vagoneta con cabina inclinada y grúa hidráulica, columnas octogonales biseladas, bóveda con ductos cilíndricos, y tren héroe aerodinámico de 6 estaciones con parabrisas envolvente, limpiaparabrisas, faros circulares, fuelles en acordeón e interior con pasamanos). `18/18` aprobados por `qa_check.py --profile game` con `0` errores y `0` advertencias FBX; portada `LineaSubterranea.png` actualizada. [M03_FIX_04_UpgradedProps.png](Evidence/MISSION03/M03_FIX_04_UpgradedProps.png).

---

## 5. Corrección exhaustiva de sprint en escaleras y pendientes (`MISSION03-03`, 2026-11-29)

Tras el tercer playtest del autor (pose `"Jump"` al correr con `Shift` en escaleras), se identificó la causa raíz exacta en la interacción entre `PlayerMotor.cs`, `Fusion.NetworkCharacterController` y `PlayerPresentation.cs`:

- **Causa raíz:** `NetworkCharacterController.Move()` recalcula `CCData.Velocity = (transform.position - previousPos) * TickRate`. Al correr cuesta arriba (`5.4 m/s`) por una rampa de `18.19°`, el desplazamiento vertical genera `Velocity.y = +1.78 m/s` (o hasta `+6..+10 m/s` en escalones/cordones por `stepOffset`), y en el siguiente tick `NetworkCharacterController` solo anula `moveVelocity.y < 0`, dejando el valor positivo y lanzando la cápsula al aire; al correr cuesta abajo, la gravedad por tick (`-0.006 m`) cae menos que la pendiente (`-0.030 m`) y la cápsula pierde `isGrounded`.
- **Corrección física (`PlayerMotor.cs`):**
  - Añadidos `[Networked] TickTimer JumpLockTimer` (`0.22 s`), `[Networked] NetworkBool OnSlopeGround` y `EnvironmentMask` compartido (sin modificar el SDK de Photon).
  - En saltos reales (`Space`), se limpia `Velocity.y` residual y se activa `JumpLockTimer`.
  - Sin salto activo y en suelo, se anula `Velocity.y > 0` antes y después de `motor.Move(...)` para eliminar el lanzamiento espurio cuesta arriba y los picos por `stepOffset`.
  - Al bajar pendientes/escaleras sin saltar (`!jumpTriggered && !Jumping && wasOnGround && !motor.Grounded`), un `SphereCast` del ancho de la cápsula (`r = 0.24 m`, `normal.y >= 0.68`, `gap <= 0.26 m`) asienta suavemente la cápsula sobre la rampa mediante `capsule.Move` y conserva `Grounded = capsule.isGrounded`, manteniendo la caída libre real en desniveles `> 0.26 m`.
- **Corrección de estado de animación (`PlayerPresentation.cs`):**
  - Conservadas intactas todas las animaciones (`JumpStart`, `Jump`, `Land`, `Walk`, `Run`, `Crouch`, `CrouchWalk`, `Dodge`, `Idle`).
  - `intentionalJump` distingue saltos intencionales (`motor.Jumping`) de desplazamientos por rampa; confirmación de suelo con `SphereCast` usando `motor.EnvironmentMask` (`gap <= 0.30 m`, gracia `0.12 s` en caídas reales) y velocidad planar horizontal (`planarSpeed`) para `Walk`/`Run`/`MoveRate`.
- **Auditoría de pisos y colisiones (`Mission01`, `Mission02`, `Mission03`):**
  - Retirado `BoxCollider` inactivo residual en `S03_BoardingBridge` (`Mission03.unity`).
  - Verificadas todas las capas transitables (`Layer 0 / Default` en las 3 misiones) y continuidad por `Raycast` en escaleras izquierda/derecha (`0` huecos, `maxDy = 0.058 m`), `S01 -> S02 -> PowerA / PowerB -> S03` (`0` huecos, `maxDy = 0.000 m`) y `S03 -> SmoothBoardingRamp -> Train_BoardingCar` (`0` huecos, `maxDy = 0.026 m`).
- **Validación exhaustiva en Play Mode (`0` errores propios de compilación o runtime):**
  - **Test 1 — Sprint subida de escaleras (`5.4 m/s`, `Z = -1.5 -> -11.5`, `Y = 0.02 -> 2.45`):** `385` frames, `jumpFrames = 0`, `landFrames = 0`, `notGnd = 0`, `maxVy = 0.00`, `runFrames = 326`. [M03_FIX_10_SprintUpStairs.png](Evidence/MISSION03/M03_FIX_10_SprintUpStairs.png).
  - **Test 2 — Sprint bajada de escaleras (`5.4 m/s`, `Z = -11.1 -> +0.45`, `Y = 2.45 -> 0.02`):** `376` frames, `jumpFrames = 0`, `landFrames = 0`, `notGnd = 0`, `maxVy = 0.00`, `runFrames = 375`. [M03_FIX_11_SprintDownStairs.png](Evidence/MISSION03/M03_FIX_11_SprintDownStairs.png).
  - **Test 3 — Sprint ida y vuelta en `SmoothBoardingRamp -> Train_BoardingCar` (`X = 57.57..63.49`, `Y = 0.02 -> 0.19`):** `285` frames, `jumpFrames = 0`, `landFrames = 0`, `notGnd = 0`, `runFrames = 258`.
  - **Test 4 — Salto real con `Space` (en plano y en pleno sprint cuesta arriba en escaleras):** plano (`JumpStart = True`, `Jump = True`, `Land = True`, `maxY = 1.08`, `peakVy = 6.66`); escaleras (`JumpStart = True`, `Jump = True`, `Land = True`, `startY = 0.98`, `maxY = 2.45`, `peakVy = 6.66`).
  - **Test 5 — Caída real sin salto (`1.65 m`):** `sawAir = True`, `sawFallAnim = True`, `sawLand = True` (`JumpStart -> Jump -> Land`).

---

## 6. Blindaje global anti-pantalla negra en paredes y esquinas (`CAMERA-WALL-GUARD-01`, 2026-11-29)

Tras la revisión del autor sobre prevención general de pantalla negra en paredes (no solo en Nivel 3 sino en toda la campaña), se auditaron los muros/colisionadores de `Mission01`, `Mission02` y `Mission03` y la arquitectura de `ShoulderCamera.cs`:

- **Hallazgo en `Mission03.unity`:** `17` paneles `Subway_WallTile` (`S01_WallW_0..3`, `S01_WallE_0..2`, `S01_NorthTileC`, `S02_TileS_W/Mid/E`, `S02_TileN_1`, `S03_WallW_0..3`, `S03_NorthTile`) sobresalían `0.49–0.61 m` por delante de sus colisionadores de respaldo, permitiendo que jugador y cámara penetraran dentro de la pared visual. Se añadieron `BoxCollider` ajustados al volumen exacto de los `17` muros y se rehorneó `NavMeshSurface` (`31/31` spawns válidos; `Mission01` y `Mission02` confirmados con `0` muros huecos).
- **Blindaje global en `ShoulderCamera.cs` (aplica a `Mission01`, `Mission02`, `Mission03` y futuras misiones):**
  - `[DefaultExecutionOrder(-50)]` para ejecutar antes que `CinemachineBrain` y eliminar desfases de 1 frame al girar rápido junto a muros.
  - Sondeo 3D diagonal `ClampPivotFromHead` (`SphereCast` desde `headCenter` hasta el pivote del hombro) + ajuste instantáneo hacia adentro (sin inercia al acercarse a muros) + `follow.Damping = Vector3.zero` cerca de paredes.
  - Guardia final `OnCameraUpdated` en `CinemachineCore.CameraUpdatedEvent` con `SphereCast` + `Physics.CheckSphere` sobre la posición real de `Main Camera` tras Cinemachine (impide cualquier penetración de 1 frame en giros bruscos o esquinas agudas).
  - Protección contra auto-recorte de cabeza/torso en rincones de `90°`: pasa los renderers locales a `ShadowCastingMode.ShadowsOnly` (conservando sombras reales y visibilidad total para aliados en red) bajo `0.46 m` y los restaura automáticamente sobre `0.54 m`, en cinemáticas o al desactivarse.
- **Validación en Play Mode en las 3 misiones (`420°/s` giros `360°` pegados a muros y rincones, `0` errores propios en Console):**
  - `Mission03` (`S01_WallE_1`, rincón `90°` `S01_WallW_3 + S01_NorthCornerW`, `S03_NorthTile`): `627/627` frames con `overlapHits = 0`, `sawHidden = True`, `restored = True`, `openDist = 3.20 m`, `remShadowOnly = 0`. [M03_FIX_12_WallTileNoBlack.png](Evidence/MISSION03/M03_FIX_12_WallTileNoBlack.png) · [M03_FIX_13_Tight90CornerNoBlack.png](Evidence/MISSION03/M03_FIX_13_Tight90CornerNoBlack.png).
  - `Mission02` (`Ave_E_02`, `Pass_WallN_BayA_1`): `422/422` frames con `overlapHits = 0`.
  - `Mission01` (`EastWall`, `Wall bay`): `352/352` frames con `overlapHits = 0`.



