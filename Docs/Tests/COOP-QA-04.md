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

## Pendiente para prueba jugable cooperativa (usuario + amigo)

1. Disparar sobre autos, esquinas, muros y suelos rodeando las marcas de bala y sangre en `360°` para validar que ya no flotan ni se ven planas como papel.
2. Probar el inicio de `Mission04` en cooperativo (1–4 jugadores dentro del vagón al frenar el tren, salida fluida al andén) y el final de cualquier nivel (sin acciones residuales, sin infectados sueltos y jugadores ocultos limpiamente en la Outro).
3. Recorrer sectores iniciales de `Mission01`–`Mission05` observando grupos de infectados parados/merodeando y su reacción al acercarse, disparar o lanzar granadas.
