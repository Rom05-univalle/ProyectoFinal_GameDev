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
