# COOP-QA-04 — Decals 3D reales (`URP DecalProjector`), hitboxes exactas en vehículos, spawn en tren (`Mission04`), continuidad de niveles, cierre limpio e infectados ambientales

Fecha: 2026-12-07
Rama / base: `main` sobre `f9eefaa`.

## Alcance y cambios aplicados

1. **Decals 3D reales para balas, sangre y cráteres (`PC_Renderer.asset`, `Mobile_Renderer.asset`, `ImpactMarks.cs`, `ImpactMarks.prefab`, `CombatImpactFx.cs`, `M_Decal_*.mat`)**
   - Activada la característica nativa `DecalRendererFeature` de URP 6 (`technique = ScreenSpace`, `maxDrawDistance = 95 m`) en `PC_Renderer.asset` y `Mobile_Renderer.asset` para proyectar sobre cualquier shader opaco (`URP/Lit`, `EnvironmentWearLit.shader`, vehículos, paredes, pisos y escaleras).
   - Creados 3 materiales URP Decal persistentes (`Shader Graphs/Decal`) en `Game/Assets/_Project/Art/VFX/Materials/`: `M_Decal_BulletHole.mat` (`T_ScorchCrater.png`, `_DrawOrder = 1`), `M_Decal_BlastScorch.mat` (`_DrawOrder = 0`) y `M_Decal_BloodSplatter.mat` (`T_BloodDecal.png`, `_DrawOrder = 2`).
   - Reescrito `ImpactMarks.cs` con un pool compartido en espacio mundo de `DecalProjector` (`64` marcas/cráteres + `48` manchas de sangre, `startAngleFade = 0.50`, `endAngleFade = 0.84`, desvanecido progresivo por `fadeFactor`) y retirados los quads 2D planos heredados de `ImpactMarks.prefab`. Se elimina el efecto de "hoja de papel" al rodear marcas en `360°`.

2. **Eliminación de hitboxes fantasma en los 11 vehículos (`Mission01.unity`, `Mission02.unity`)**
   - Sustituidos los `BoxCollider` rectangulares sobredimensionados (que dejaban aire sólido sobre capós inclinados y esquinas) por `MeshCollider` exactos vinculados a la malla propia (`City_CarSedan`, `City_CargoVan`, `City_TransitBus`) en los `3` vehículos de `Mission01` y los `8` de `Mission02`, conservando `AntiClimbVolume` en Layer 2 (`Ignore Raycast`) y rehorneando `NavMeshSurface`.

3. **Spawn dentro del tren en `Mission04` y continuidad inicio/fin de niveles (`Mission01`, `Mission02`, `Mission04`, `PlayerMotor.cs`)**
   - **`Mission04.unity`:** retirado `S01_TrainDoorThresholdCol`, ensanchadas las puertas corredizas de `Train_BoardingCar` (`±1.62 m`), añadida la rampa suave `S01_TrainExitRamp` (`0.16 -> 0.00 m`) hacia el andén, movidos `PlayerStart` y `retrySpawnPoint` al interior del vagón `(6.60, 0.20, 0.50)` mirando al oeste (`rotY = -90°`, los 4 slots cooperativos alineados a lo largo del pasillo del vagón), añadido `S01_TrainSpawnSupportCol` al ras del piso del vagón (`topY = 0.155`) y anclaje de spawn durante `CinematicPresenter.ActiveIntro` en `PlayerMotor.cs` para evitar que el frenado del tren empuje o suelte a los jugadores; añadido además el túnel subterráneo profundo `S01_SouthTunnelContinuity` (`Z = -22..-46`) detrás del portal sur conectando visualmente con `Mission03`, y rehorneado `NavMeshSurface` (`PathComplete` desde el interior del vagón al andén).
   - **`Mission02.unity`:** sustituido el muro ciego al pie de `Metro_Stairwell_Descent` por `Metro_ConcourseVista` (pórtico de hormigón, 4 molinetes metálicos y vestíbulo subterráneo iluminado hacia `Z = 127` conectando visualmente con `Mission03`).
   - **`Mission01.unity`:** añadido el horizonte urbano sur `M01_SouthSkylineBackdrop` (`5` edificios) detrás del perímetro del helipuerto de inserción.

4. **Cierre limpio de nivel en victoria y cinemáticas (`MissionDirector.cs`, `PlayerMotor.cs`, `PlayerCombat.cs`, `PlayerVitals.cs`, `PlayerPresentation.cs`, `PlayerNameplate.cs`, `CinematicPresenter.cs`)**
   - Al entrar en `MissionStage.Success`, `MissionDirector.ClearAllEnemiesAndProjectiles()` despawnea de inmediato todos los infectados restantes y granadas activas (sin enemigos rondando ni buggeando durante Outro o Resultados).
   - Al terminar el nivel (`mission.Finished`), se bloquean completamente movimiento, velocidad, apuntado, disparo, recarga, cuerpo a cuerpo, granadas y recepción de daño en autoridad.
   - `PlayerPresentation.cs` y `PlayerNameplate.cs` ocultan limpiamente los modelos, armas, fogonazos y placas flotantes durante `CinematicPresenter.ActiveIntro` y durante `MissionStage.Success` (evitando personajes inmóviles o desubicados tras la evacuación), restaurándolos automáticamente al iniciar gameplay o reintentar.

5. **Grupos ambientales de infectados merodeando/parados antes del combate (`EnemyAgent.cs`, `MissionDirector.cs`, `PlayerCombat.cs`)**
   - Añadido estado `[Networked] Alerted` en `EnemyAgent.cs`: los grupos sembrados por `MissionDirector.SpawnAmbientGroups()` en Sectores 01, 02 y 03 (a `>= 15.5 m` del spawn) inician sin alerta (`0.85 m/s`), alternando postura parada y merodeo lento alrededor de su punto.
   - Se activan en manada (`Alert(true)` con cadena de `9.5 m`) al acercarse un jugador (`<= 6.5 m`), entrar en línea de visión (`<= 15.5 m`), disparar (`21 m` pistola / `28 m` fusil), detonar granadas (`40 m`, dañando todos los `ActiveEnemies`), recibir daño o activar una defensa (`36 m`).

## Verificación técnica ejecutada

- **Compilación y Play Mode (`0` errores propios y `0` advertencias en Console):**
  - **Decals 3D y MeshCollider en `Mission02` (`Ave_Sedan_01`):** raycast sobre el capó impacta en `Y = 0.94 m` (`norm = (0.09, 0.95, -0.30)`) frente al anterior `1.54 m` fantasma; 4 impactos de bala + 1 salpicadura de sangre proyectados mediante `DecalProjector` y revisados desde frente y ángulo rasante lateral (`Decal3D_CarHood_Front.png`, `Decal3D_CarHood_SideAngle.png`: cero flotación y cero aspecto plano de papel).
  - **Spawn en tren y sistemas en `Mission04`:** tras finalizar la Intro, jugador verificado en `(6.60, 0.16, 0.50)` (`rotY = 270`, `deadCenterInCar = True`), ruta `NavMesh` `Train -> Platform = PathComplete`; `8` infectados ambientales sembrados en estado `unalerted` (`speed = 0.85 m/s`), despertando a `4.10 m/s` ante disparo (`AlertInRadius`); `BeginStage(Success)` despawneó todos los enemigos (`ActiveEnemies = 0`).
## Evidencia visual revisada (`Docs/Tests/Evidence/COOP-QA-04/` y `COOP-QA-05/`)

- [Decal3D_CarHood_Front.png](Evidence/COOP-QA-04/Decal3D_CarHood_Front.png) — impactos de bala y sangre proyectados en 3D sobre el capó inclinado.
- [Decal3D_CarHood_SideAngle.png](Evidence/COOP-QA-04/Decal3D_CarHood_SideAngle.png) — vista lateral rasante confirmando cero flotación y cero aspecto de papel.
- [Mission04_TrainSpawn.png](Evidence/COOP-QA-04/Mission04_TrainSpawn.png) — spawn interior del vagón de metro frente a las puertas abiertas hacia el viaducto.
- [Mission02_MetroContinuity.png](Evidence/COOP-QA-04/Mission02_MetroContinuity.png) — descenso del metro con pórtico, molinetes y vestíbulo subterráneo hacia `Mission03`.
- [Mission04_PinesSeated_South.png](Evidence/COOP-QA-05/Mission04_PinesSeated_South.png) y [Mission04_PinesSeated_North.png](Evidence/COOP-QA-05/Mission04_PinesSeated_North.png) — pinos de `Mission04` reasentados sobre triángulos reales de los riscos (`15` anclados `-0.85 m`, `6` flotantes sin soporte ocultados; cero islas flotantes).
- [Mission04_PlayMode_InsideTrain.png](Evidence/COOP-QA-05/Mission04_PlayMode_InsideTrain.png) — vista real de `Main Camera` al terminar la Intro dentro del vagón (`PlayerStart (5.55, 0.20, 0.50)`, `LocalInputReader.SetInitialLook` -> `Yaw = 270°` mirando a las puertas abiertas; `unalerted = 7`, `alerted = 0`, más cercano a `33.4 m`; detección y oleadas pausadas durante `ActiveIntro` en `EnemyAgent.cs` y `MissionDirector.cs`).
- [QA_PineCluster_Review.png](Evidence/COOP-QA-06/QA_PineCluster_Review.png) y [QA_RockyCliff_Review.png](Evidence/COOP-QA-06/QA_RockyCliff_Review.png) — revisión en Blender 5.2.3 LTS de los nuevos pinos multirrama con troncos de `-3.2 m` (sin disco base) y riscos basálticos suavizados (`0` errores `qa_check.py --profile game`).
- [Mission04_OvercastViaduct_Wide.png](Evidence/COOP-QA-06/Mission04_OvercastViaduct_Wide.png) y [Mission04_OvercastPines_PlayerView.png](Evidence/COOP-QA-06/Mission04_OvercastPines_PlayerView.png) — atmósfera tormentosa nublada en `Mission04` (`T_OvercastRainSky_2K.png` `Skybox/Panoramic`, niebla `0.0068`, luz fría difusa `1.05`, `M_ViaductCliffBasalt` `3.5×` y pinos PBR anclados en roca).
- [Mission04_Intro_DoorsClosed_t2s.png](Evidence/COOP-QA-06/Mission04_Intro_DoorsClosed_t2s.png) — puertas del tren cerradas al ras (`±0.715`) en `t = 2.0 s` durante el frenado de `Mission04_IntroTrain_Brake.anim` (abriendo suavemente de `4.3` a `5.6 s` hasta `±1.620`).
- [M04_PinesCheck_S01East.png](Evidence/COOP-QA-07/M04_PinesCheck_S01East.png) y [M04_PinesCheck_S02North.png](Evidence/COOP-QA-07/M04_PinesCheck_S02North.png) — auditoría estricta de pendiente de 7 rayos en `Mission04`: `14` clusters sobre crestas/mesetas (`slopeDelta <= 2.25 m`, `originY = maxHitY + 0.10 m`, `0` enterrados y `0` flotantes) y `7` sobre paredes verticales ocultados.
- [QA_Sedan_Review.png](Evidence/COOP-QA-07/QA_Sedan_Review.png) y [M02_Sedan_FixedWindows.png](Evidence/COOP-QA-07/M02_Sedan_FixedWindows.png) — ventanas del sedán/furgoneta/bus corregidas al ras en Blender 5.2 (`0` errores QA) con cristal automotriz oscuro reflectante (`M_CityVehicleGlass.mat`) en los `11` vehículos de `Mission01`/`Mission02`.
- Portadas y pantallas de carga `1920 × 1080` regeneradas desde las escenas finales con post-procesado URP (`AbrirPaso.png`, `AvenidaCortada.png`, `LineaSubterranea.png`, `ViaductoRoto.png`, `NucleoLaboratorio.png`), `Mission01` actualizado con cielo tormentoso `M_Mission01StormSky.mat` + brillo húmedo (`0` errores en Play Mode) y Z-fighting de suelo en `Mission05.unity` resuelto (`BG_LabWingSouth` bajado `-0.55 m` bajo la losa y `S01_Floor` desplazado `-4 mm` -> `0` pares coplanares, portada `NucleoLaboratorio.png` regenerada limpia).
- [M05_StairLanding_Fixed.png](Evidence/COOP-QA-08/M05_StairLanding_Fixed.png), [M05_Gate2Indicator_Fixed.png](Evidence/COOP-QA-08/M05_Gate2Indicator_Fixed.png) y [M05_S02Floor_NoLightLeak.png](Evidence/COOP-QA-08/M05_S02Floor_NoLightLeak.png) — voladizo superior de `0.90 m` retirado de `Viaduct_CatwalkStair_Hero.fbx` en Blender 5.2 (`0` errores QA, corrige `Mission04` y `Mission05`), `IndicatorStrip` y cerrojos de `Gate1/2/3` en `Mission05` (y biseles en `Gate1/2` de `Mission03`) montados al ras sobre dinteles y jambas sin elementos flotantes, y fugas solares interiores eliminadas mediante sombras `TwoSided`, envolvente `ShadowsOnly` en `Mission05` y `shadowBias/shadowNormalBias` ajustados en `Mission01/02/04/05`.

## Pendiente para prueba jugable cooperativa (usuario + amigo)

1. Disparar sobre autos, esquinas, muros y suelos rodeando las marcas de bala y sangre en `360°` para validar que ya no flotan ni se ven planas como papel.
2. Probar el inicio de `Mission04` en cooperativo (1–4 jugadores dentro del vagón al frenar el tren, salida fluida al andén) y el final de cualquier nivel (sin acciones residuales, sin infectados sueltos y jugadores ocultos limpiamente en la Outro).
3. Recorrer sectores iniciales de `Mission01`–`Mission05` observando grupos de infectados parados/merodeando y su reacción al acercarse, disparar o lanzar granadas.

## Pase `PRE-PRESENTATION-POLISH-02` (7 de diciembre de 2026)

- **Núcleos bio en Blender 5.2 (`LabInterior_Kit.blend` -> `Lab_CultureTube_Hero.fbx` / `Lab_CultureTube_Breached.fbx`):** `qa_check.py --profile game` superado con `0` errores (`3` sub-mallas: marco titanio, vidrio translúcido y núcleo esmeralda/morado); mismas dimensiones `2.76 × 2.76 × 6.80 m` sin cambios de colisionadores.
- **Atmósfera y azotea `Mission05.unity`:** `VP_Mission05.asset` reparado (`0 -> 5` componentes URP activos), cielo crepuscular tormentoso, luces equilibradas y azotea del helipuerto mejorada sin añadir colisionadores jugables.
- **Cinemáticas `Mission05_Intro.playable` y `Mission05_Outro.playable`:** 4 clips de cámara animados (`Mission05_IntroCam1_Airlock.anim`, `Mission05_IntroCam2_Atrium.anim`, `Mission05_OutroCam1_HeliLiftoff.anim`, `Mission05_OutroCam2_Horizon.anim`) evaluados mediante `PlayableDirector.Evaluate()` en puntos de control verificando coordenadas exactas, cero oclusiones por pilares y giro continuo de rotores en `Mission05_HeliLiftoff.anim`.
- **Cartelería y props globales (`Mission01`–`Mission05`):** 22 letreros regenerados con acabado metálico desgastado e iconografía por sector; `Prop_SafetySign.fbx` remodelado (`0` errores QA, `2` sub-mallas) con gráfica de cuarentena en las `12` instancias de `Mission01`/`Mission02`; desgaste y desaturación de pinturas planas amarillas/naranjas/rojas en `T_IndustrialProps_BaseColor.png` y `T_LabRooftop_BaseColor.png`.
- **Consola Unity:** `0` errores de compilación ni propios del proyecto.
- **Evidencia visual:** `Docs/Tests/Evidence/M05_POLISH_AFTER/` (`QA_CultureTube_Hero.png`, `QA_CultureTube_Breached.png`, `10_M02_PasajeSign.png`, `V3_06_M02_SafetySign.png`, `V4_01_IntroAirlock.png` .. `V4_07_OutroHorizon.png`) y portada actualizada `Game/Assets/_Project/UI/Art/NucleoLaboratorio.png`.
- **Pendiente tras el playtest del autor:** valorar ampliación de duración de campaña, cinemáticas más largas y mayor peso narrativo.

## Pase `PRE-PRESENTATION-POLISH-03` (7 de diciembre de 2026)

- **Puertas y balizas en `Mission01`–`Mission05`:** reemplazados todos los rectángulos planos rojos/amarillos/verdes (`14` compuertas) por balizas compactas blindadas con lentes circulares emisivas y luces diegéticas simétricas en jambas, despejando por completo `Sign_GaleriaCultivo` y `Sign_HelipuertoAzotea`. Variado el accionamiento en `GateHardware.cs`/`MissionDirector.cs` (correderas horizontales en `Mission03 Gate1`, `Mission04 Gate2`, `Mission05 Gate1/Gate2`; persianas verticales y compuertas hidráulicas en el resto). Refinadas franjas amarillas de pilares/arcos (`T_LabArch_BaseColor.png` + `Subway`/`Viaduct`/`LabExterior`), `M_Safety`, `CrimsonBand` y `Pass_FluoroTube_0..3`.
- **Escaleras sin titileo (`Mission04` y `Mission05`):** `S02_StairEast_Hero`/`S02_StairWest_Hero` desplazadas `-14 mm` (`Mission05`) y `-10 mm` (`Mission04`) bajo el deck superior eliminando el Z-fighting.
- **Headshot más preciso:** `SlowInfected.prefab` (`Head hitbox` `0.220 -> 0.145 m`) y `PlayerCombat.cs` (`0.08 -> 0.025 m`, `0.26 -> 0.135 m`, melee `0.34 -> 0.20 m`).
- **Reinicio de habilidades entre misiones:** `LobbyRoom.cs`, `MissionDirector.cs`, `GameSession.cs`, `PlayerVitals.cs` conservan armas, munición y vida (`Health`), y reinician granadas (`GrenadierLevels.InitialCharges`), cajas portátiles (`InitialCrates`) y mínimo de botiquín inicial de Médico (`defaultMedkits`).
- **Evidencia visual:** `Docs/Tests/Evidence/M05_POLISH_AFTER/V6_01_M05_Gate1_CleanSignAndBeacons.png` .. `V6_04_M05_DeconArch_NoYellowStrips.png`.

## Pase `PRE-PRESENTATION-POLISH-04` (8 de diciembre de 2026)

- **Eliminación total de rectángulos rojos/amarillos horneados en puertas y props (`Mission01`–`Mission05`):** `Tools/Art/remove_all_red_yellow_rectangles.py` limpió los `9` atlas (`T_LabExterior`, `T_LabRooftop`, `T_LabArch`, `T_LabBioProps`, `T_SubwayArchitecture`, `T_SubwayProps`, `T_ViaductPropsHero`, `T_ViaductStructure`, `T_IndustrialProps`), retirando la franja central roja y la barra inferior amarilla de `Lab_BlastDoor_Leaf` y los parches planos en cajas/contenedores/pilares.
- **Sellado solar total en interiores de `Mission05.unity`:** `LabSequence.cs` apaga `Daylight` mientras la cámara está en los sectores cerrados `S01/S02` (`camZ <= 97.5`) y la enciende suavemente al subir la rampa hacia la azotea (`97.5 -> 109.0`), más `S02_RoofLightSeal` ampliado (`68 × 72 m`) y `coreBreachColor`/`coreCleanColor` actualizados a morado/esmeralda. Ajustado `M_LabCore_Frame` (`Metallic 0.42`) para lectura clara del chasis en sombra.
- **Verificación:** compilación y Play Mode con `0` errores y `0` advertencias propias; evidencia en `V7_01_Gate1_NoRedYellowRects.png` .. `V7_04_M01_Gate_NoRedYellowRects.png`.

## Reborde/aura blanca ligera en recogibles (8 de diciembre de 2026)

- **Shader y material URP:** `Game/Assets/_Project/Art/Materials/PickupAuraOutline.shader` (`UniversalForward` contorno inverted-hull ligero `0.0085 m`, `alpha 0.38` + `SRPDefaultUnlit` Fresnel suave `alpha 0.26`, pulso ligero y fade `26–42 m`) y `M_PickupWhiteAura.mat`.
- **Prefab persistente:** `WorldPickup.prefab` actualizado con `AuraOverlay` (sin sombras ni colisionadores) sobre sus `8` mallas (`SM_Prop_Pistol`, `SM_Prop_Rifle`, `SM_Prop_Machete`, `SM_Prop_Medkit`, `SM_Prop_Bat`, `SM_Prop_AmmoStation`, `SM_Prop_AmmoField`, `Rescue Axe pickup`), cubriendo automáticamente los `5` niveles y cajas desplegadas por Fusilero sin alterar armas equipadas.
- **Verificación:** Play Mode con `0` errores propios; captura en `Docs/Tests/Evidence/M05_POLISH_AFTER/V8_PickupWhiteAura_Showcase.png`.
