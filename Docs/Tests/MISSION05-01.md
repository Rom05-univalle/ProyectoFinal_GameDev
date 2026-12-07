# MISSION05-01 · Nivel 5 «Núcleo del laboratorio» (`Mission05.unity`)

Fecha: 2026-12-06 · Entorno: Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`, Cinemachine `3.1.7`, Timeline `1.8.12`) y Blender `5.2.3 LTS`.  
Revisión base: `e7f8f77`.

## Resumen del entregable

Primera versión completa y jugable de `Mission05.unity` («Núcleo del laboratorio»), cierre de campaña de 5 capítulos con extracción aérea desde la azotea del Laboratorio continuando diegéticamente desde la esclusa interior sellada en `Mission04_Outro.playable`. Reutiliza sin regresiones `MissionDirector.cs`, `GameSession.cs`, `LobbyRoom.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `EnvironmentWearLit.shader`, `ShoulderCamera.cs` (Opción A), `PlayerMotor.cs`/`PlayerPresentation.cs` y el carryover autoritativo de equipo entre misiones (`Mission04 -> Mission05`).

No se modificaron los 4 operadores jugables, `Player.prefab`, `WeaponGrip.cs` ni `Game/Assets/Photon/`. No se generó build Windows.

## 1. Hito 5A · Kit modular `LabInterior_Kit`, superficies PBR `2048 px` y señalética

- Generador Blender reproducible: `Tools/Art/build_lab_interior_kit.py` -> fuente editable `ArtSource/Environment/LabInterior_Kit.blend` -> **`15` FBX mid-poly** (`13 136` triángulos en total) en `Game/Assets/_Project/Art/Environment/Lab/`.
- `3` atlas PBR `2048 × 2048` horneados en Cycles CPU (`15` PNGs: BaseColor sRGB, Normal OpenGL, MetallicSmoothness, AO, Emission -> `M_LabArch_Atlas.mat`, `M_LabBioProps_Atlas.mat`, `M_LabRooftop_Atlas.mat` sobre `LineaDeRuptura/EnvironmentWearLit.shader` con GPU Instancing y Vertex Color `Col`).
- `6` juegos de superficies PBR `2048 × 2048` sin costuras (`Tools/Art/build_lab_pbr_textures.py` -> `18` PNGs en `Lab/Textures/Surfaces/`: `T_LabEpoxy_Floor`, `T_LabClinical_Wall`, `T_LabCatwalk_Grate`, `T_LabCeiling_Panels`, `T_LabRooftop_Concrete`, `T_LabHelipad_Deck` con círculo amarillo y marca `H`) cableados en `6` materiales de superficie + mallas persistentes con UVs métricas (`Lab/Meshes/*.asset`), `0` materiales no emisivos/vidrio sin `_BaseMap`.
- `6` placas señaléticas sobrias `1024 × 256` (`Tools/Art/build_lab_signs.py`, `BarlowCondensed-SemiBold.ttf`, URP/Lit opaco sin emisión): `T_Sign_EsclusaInterior`, `T_Sign_AlaTriaje`, `T_Sign_GaleriaCultivo`, `T_Sign_PasarelaDatos`, `T_Sign_NucleoPurga`, `T_Sign_HelipuertoAzotea`.
- Perfil URP `Game/Assets/Settings/VP_Mission05.asset` (ACES, Bloom `0.95 / 0.36`, ColorAdjustments, SplitToning y Vignette) y cielo matutino `M_LabMorningSky.mat`.
- Auditoría Blender (`qa_check.py --profile game`): **`15/15` aprobados con `0` errores** y `0` advertencias en `export_asset.py --preset unity`.

| Malla FBX | Atlas | Triángulos | QA (`--profile game`) |
| --- | --- | ---: | --- |
| `Lab_WallModule` | LabArch | 732 | PASS (0 errores) |
| `Lab_DeconArch` | LabArch | 1 332 | PASS (0 errores) |
| `Lab_AtriumColumn` | LabArch | 556 | PASS (0 errores) |
| `Lab_ObservationRail` | LabArch | 740 | PASS (0 errores) |
| `Lab_CeilingBeam` | LabArch | 572 | PASS (0 errores) |
| `Lab_CultureTube_Hero` | LabBioProps | 984 | PASS (0 errores) |
| `Lab_CultureTube_Breached` | LabBioProps | 2 312 | PASS (0 errores) |
| `Lab_MedWorkstation` | LabBioProps | 972 | PASS (0 errores) |
| `Lab_ServerRack` | LabBioProps | 1 100 | PASS (0 errores) |
| `Lab_BioCrateStack` | LabBioProps | 572 | PASS (0 errores) |
| `Lab_BioConsole_Hero` | LabBioProps | 372 | PASS (0 errores) |
| `Lab_RoofCommsArray_Hero` | LabRooftop | 1 208 | PASS (0 errores) |
| `Lab_HelipadBeacon` | LabRooftop | 404 | PASS (0 errores) |
| `Lab_HelipadBlastGate_Hero` | LabRooftop | 864 | PASS (0 errores) |
| `Lab_HelipadBlastLeaf` | LabRooftop | 440 | PASS (0 errores) |

Renders de revisión Cycles: [LabKit_Arch_beauty.png](Evidence/MISSION05/LabKit_Arch_beauty.png) · [LabKit_BioProps_beauty.png](Evidence/MISSION05/LabKit_BioProps_beauty.png) · [LabKit_Rooftop_beauty.png](Evidence/MISSION05/LabKit_Rooftop_beauty.png).

## 2. Hito 5B · Escena `Mission05.unity`, `LabSequence.cs`, `VISUAL-PARITY-01` y cinemáticas

- **Estructura en S (`+Z -> -X -> +Z`) en 3 sectores / 3 aguantes (`60 / 80 / 95 s`):**
  1. **Sector 01 — Esclusa Interior y Ala de Triaje (`Advance -> Hold [60 s] -> Exit`):** arranque en `(0.0, 0.05, -3.5)` con compuerta sellada detrás (`Lab_BlastDoor_Leaf` + luz blanca clínica), corredor de paneles clínicos con arcos de descontaminación, servidores, escritorios médicos, vitrina de cultivo fracturada con esporas y `Mechanism_Gate1` abriendo `Gate1_BioBulkhead_Leaf`.
  2. **Sector 02 — Galería de Cultivo en 2 plantas (`Y = 0.0` y `+3.600 m`, `PowerA -> PowerB -> PumpHold [80 s] -> Yard`):** atrio de doble altura (`9.2 m`) con `4` cilindros monumentales de cultivo (`2` cian intactos y `2` ámbar fracturados por hongos), `2` escaleras calibradas (`18.435°`) hacia la pasarela de observación superior con barandas continuas sin huecos (`Panel_PowerA` en `+3.60 m` y `Panel_PowerB` en `0.0 m`). Durante `PumpHold`, `LabSequence.cs` anima la purga lumínica y el vapor del núcleo antes de abrir `Gate2_RooftopBulkhead_Leaf`.
  3. **Sector 03 — Rampa cubierta (`11.31°`) -> Azotea y Helipuerto `H` (`Y = +3.600 m`, `Yard -> ExtractionHold [95 s] -> Evacuate -> SealExit`):** salida a cielo abierto de mañana despejada sobre el cañón fluvial, presa hidroeléctrica y silueta urbana lejana. Al activar `Panel_HelipadBeacon`, `LabSequence.cs` aproxima `Hero_ExtractionHeli` sobre el cañón con rotores girando y foco de búsqueda hasta aterrizar en `(-14.0, 3.60, 149.2)` mientras los muros bajos de contención (`1.65 m` visuales + bloqueo superior) permiten observar el descenso durante el combate. En `Evacuate` abre `Gate3_HelipadBlast_Leaf` (`Y = 3.60 -> 8.20 m`), las balizas cambian a verde extracción, el equipo corre a `Evacuation_HelipadZone` (`Z = 141.2`) y `Gate3` sella detrás.
- **Acabado `VISUAL-PARITY-01` integrado:** `3` `ReflectionProbe` por sector, haces de luz volumétricos suaves (`Lab_VolumetricCone.asset`), partículas ambientales de esporas (`PF_LabSpores_S01/02`) y vapor presurizado (`PF_LabSteam_Core0/1`), `0` lluvia.
- **Cinemáticas persistentes (`CinemachineTrack` + `AnimationTrack`):**
  - `Game/Assets/_Project/Timeline/Mission05_Intro.playable` (`8.60 s`, saltable): continuidad desde la esclusa interior hacia el ala de triaje y panorámica de la galería de cultivo.
  - `Game/Assets/_Project/Timeline/Mission05_Outro.playable` (`9.00 s` + `Mission05_HeliLiftoff.anim`): despegue real de `Hero_ExtractionHeli` desde el helipuerto `H` y retirada sobre el cañón y la ciudad lejana cerrando la campaña.

## 3. Hito 5C · Integración en campaña y validación ejecutada en Play Mode

- Añadida `Assets/_Project/Scenes/Mission05.unity` en `EditorBuildSettings.asset` (`7` escenas habilitadas).
- Añadido `MissionId.Mission05_NucleoLaboratorio = 4` en `MissionCatalog.cs`, botón `05 NÚCLEO DEL LABORATORIO` en `FrontEnd.cs`/`MainMenu.unity` (`5` botones uniformes), botón `05 LAB` en `LobbyMenu.cs`/`MainMenu.unity` (`0.000..0.700` despejado de dificultad), portada `Game/Assets/_Project/UI/Art/NucleoLaboratorio.png` (`1920 × 1080`) en `MainMenu` y `MissionLoading.unity`, subtítulo de pausa `"NÚCLEO DEL LABORATORIO  /  LABORATORIO NORTE"` en `SessionPresenter.cs`, y guarda nula en `CinematicPresenter.Finish()` al descargar escenas en transición.

| Prueba ejecutada | Resultado medido |
| --- | --- |
| Auditoría `NavMesh` y materiales de entorno | PASS · **`32/32` spawns válidos**, **`22/22` anclas/suministros válidos**, **`6/6` rutas `PathComplete`**, **`0` materiales no emisivos/vidrio sin `_BaseMap`** |
| Auditoría flood-fill de vacíos (`0.75 m` en los 3 sectores) | PASS · **`7 480` celdas comprobadas**, **`0` caídas al vacío** (sellada costura Este `S01/S02` en `Z = 42.0`) |
| Selector Individual `MainMenu` (`01`–`05`) + `Preparación` (`NucleoLaboratorio.png`) | PASS · `5` botones alineados, `Mission05Level` habilitado, ficha en `2` líneas limpia y carga vía `MissionLoading` -> `Mission05.unity` |
| Arranque en Esclusa + Pausa (`SessionPresenter`) | PASS · jugador grounded en `(0.00, 0.02, -3.50)` y pausa `"NÚCLEO DEL LABORATORIO  /  LABORATORIO NORTE"` |
| Barrido de cámara `360°` (`420°/s`) en `6` muros/rincones de los 3 sectores | PASS · **`1 003 / 1 003` frames** (`171 / 147 / 162 / 139 / 186 / 198`), **`0` solapamientos de pared/techo** |
| Escaleras `18.435°` + Rampa a azotea `11.31°` | PASS · `STAIR_WEST_UP` `572` f (`falseJump = 0`), `ROOF_RAMP_UP` `816` f (`falseJump = 0`) |
| Combate con horda en azotea + `Evacuate` + `SealExit` + `Mission05_Outro` despegue + `RPC_Retry` | PASS · `8` infectados activos a **`177.7 FPS` promedio**, `Gate3Y = 8.20` (`Evacuate`) -> `3.60` (`Success`), despegue real de `Hero_ExtractionHeli` sobre el cañón con balizas verdes y subtítulo final, `RPC_Retry` restaura `Stage = Advance` y `(0.00, 0.02, -3.50)` |
| Continuación directa `Mission04 -> Mission05` con carryover | PASS · `TryGetNextPlayable(Mission04) = Mission05_NucleoLaboratorio`, `M04_BEFORE_NEXT: Rifle(21/90) + Bat + 2 medkits + 45 HP` -> `M05_AFTER_NEXT: sameRunner = True, Rifle(21/90) + Bat + 2 medkits + 100 HP` |
| Console Unity | PASS · `0` errores propios en ejecución completa de `Mission05` (añadida guarda nula en `CinematicPresenter.Finish` tras detectar una `MissingReferenceException` al descargar `Mission04` durante intro) |

### Evidencia visual revisada (`Docs/Tests/Evidence/MISSION05/`)
- Selector de `5` misiones y ficha de preparación: [M05_QA_LevelSelect.png](Evidence/MISSION05/M05_QA_LevelSelect.png) · [M05_QA_Preparation.png](Evidence/MISSION05/M05_QA_Preparation.png)
- Vistas de los 3 sectores y helipuerto: [M05_View01_AirlockTriage.png](Evidence/MISSION05/M05_View01_AirlockTriage.png) · [M05_View02_CultureAtrium.png](Evidence/MISSION05/M05_View02_CultureAtrium.png) · [M05_View03_RooftopHelipad.png](Evidence/MISSION05/M05_View03_RooftopHelipad.png) · [M05_View04_HelipadClose.png](Evidence/MISSION05/M05_View04_HelipadClose.png)
- Play Mode en vivo (Sector 01, Pasarela `+3.6 m`, Defensa azotea y Despegue final en Outro): [M05_QA_Sector01_Start.png](Evidence/MISSION05/M05_QA_Sector01_Start.png) · [M05_QA_Sector02_Bridge.png](Evidence/MISSION05/M05_QA_Sector02_Bridge.png) · [M05_QA_Sector03_HeliApproach.png](Evidence/MISSION05/M05_QA_Sector03_HeliApproach.png) · [M05_QA_Outro_Liftoff.png](Evidence/MISSION05/M05_QA_Outro_Liftoff.png)

## Cómo comprobar la función

1. Abrir `Game/` en Unity `6000.5.6f1`, cargar `MainMenu.unity` y entrar en **Play Mode**.
2. Seleccionar **Campaña individual -> `05 NÚCLEO DEL LABORATORIO` -> Iniciar misión** y comprobar:
   - Intro `Mission05_Intro.playable` desde la esclusa interior hacia la galería de cultivo (saltable con `Espacio`/`Enter`).
   - Sector 01 (Ala de Triaje): paneles clínicos, arcos de descontaminación, vitrina fracturada con esporas y apertura de `Gate1`.
   - Sector 02 (Galería de Cultivo): subida y bajada corriendo (`Shift`) por ambas escaleras a la pasarela `+3.6 m` (`PowerA`), bajada al núcleo central (`PowerB`) y purga animada durante el aguante de `80 s`.
   - Sector 03 (Azotea y Helipuerto): subida por la rampa hacia la cubierta soleada, transmisión de baliza, aproximación y aterrizaje del helicóptero durante los `95 s`, apertura de la compuerta del helipuerto, cruce al punto de embarque, sellado y cinemática de despegue `Mission05_Outro.playable`.
3. En **Campaña cooperativa -> Crear sala**, comprobar los `5` botones de misión (`01` a `05`) y en victoria de `Mission04` pulsar **`Siguiente misión · Núcleo del laboratorio`** para verificar el paso directo conservando equipo y sesión.

## Pendiente para el usuario

- Partida humana completa de principio a fin en `Mission05.unity` para aprobar ritmo, iluminación interior/azotea, combate en dos alturas y cierre de campaña.
- Validación cooperativa en `2+` clientes sobre Photon Cloud (`05 LAB` en sala, sincronización de `LabSequence.cs` y transición `Mission04 -> Mission05`).
- Decisión de siguiente paso (pase global `VISUAL-PARITY-01` o generación de build Windows x64 final con los 5 capítulos).
