# CAMPAIGN-ENV-01 · Hito D — Biblioteca urbana en Blender y Nivel 2 jugable (`Mission02` · «Avenida cortada»)

**Fecha:** 2026-11-25  
**Base Git previa:** `4a34635` (Hito C cerrado)  
**Motor y herramientas:** Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`), Blender `5.2.3 LTS`

---

## 1. Biblioteca modular urbana reutilizable (`CityStreets_Kit`)

Producida de forma reproducible desde [build_city_streets_kit.py](../../Tools/Art/build_city_streets_kit.py) hacia la fuente editable `ArtSource/Environment/CityStreets_Kit.blend` y exportada a `Game/Assets/_Project/Art/Environment/City/` con `export_asset.py --preset unity`.

### Atlas PBR compartidos (`2048 × 2048`, GPU Instancing, `LineaDeRuptura/EnvironmentWearLit`)
- `M_CityVehiclesProps_Atlas.mat`: `T_CityVehiclesProps_{BaseColor,Normal,MetallicSmoothness,AO,Emission}.png` (9 modelos de vehículos, mobiliario y boca de metro).
- `M_CityArchitecture_Atlas.mat`: `T_CityArchitecture_{BaseColor,Normal,MetallicSmoothness,AO,Emission}.png` (5 modelos de calzada, aceras y fachadas).
- Señalética diegética opaca (`ZWrite On`, `Cull Back`, tipografía del proyecto `BarlowCondensed-SemiBold.ttf`): `M_Sign_MetroLineaNorte.mat` (`T_Sign_MetroLineaNorte.png`) y `M_Sign_PasajeComercial.mat` (`T_Sign_PasajeComercial.png`).

### Resultados de QA en Blender (`qa_check.py --profile game`, `eps=0.001`, `tol=0.005`)

| Modelo FBX | Atlas | Triángulos | `qa_check` | Errores |
| --- | --- | ---: | --- | ---: |
| `City_CarSedan.fbx` | VehiclesProps | 2.216 | PASS | 0 |
| `City_CargoVan.fbx` | VehiclesProps | 2.564 | PASS | 0 |
| `City_TransitBus.fbx` | VehiclesProps | 2.648 | PASS | 0 |
| `City_StreetLamp.fbx` | VehiclesProps | 368 | PASS | 0 |
| `City_TrafficLight.fbx` | VehiclesProps | 912 | PASS | 0 |
| `City_QuarantineBarricade.fbx` | VehiclesProps | 708 | PASS | 0 |
| `City_BusStopShelter.fbx` | VehiclesProps | 748 | PASS | 0 |
| `City_ElectricalCabinet.fbx` | VehiclesProps | 848 | PASS | 0 |
| `City_MetroEntrance_Hero.fbx` | VehiclesProps | 1.948 | PASS | 0 |
| `City_RoadStraight.fbx` | Architecture | 484 | PASS | 0 |
| `City_SidewalkCurb.fbx` | Architecture | 552 | PASS | 0 |
| `City_Facade_Shopfront.fbx` | Architecture | 3.404 | PASS | 0 |
| `City_Facade_Apartment.fbx` | Architecture | 2.864 | PASS | 0 |
| `City_Facade_CornerPassage.fbx` | Architecture | 1.164 | PASS | 0 |

**Total:** `14/14` modelos aprobados con `0` errores QA y `0` advertencias de exportación FBX.  
Renders de revisión Cycles:
- [CityStreets_VehiclesProps_beauty.png](Evidence/CAMPAIGN-ENV-01/CityStreets_VehiclesProps_beauty.png)
- [CityStreets_ArchMetro_beauty.png](Evidence/CAMPAIGN-ENV-01/CityStreets_ArchMetro_beauty.png)

---

## 2. Montaje de `Mission02.unity` («Avenida cortada»)

Escena persistente en `Game/Assets/_Project/Scenes/Mission02.unity` (Build Settings índice `3`), estructurada en trazado guiado en **L/S** para culling natural y control de líneas de visión:

1. **Sector 1 — Avenida cortada (`+Z`, `X ∈ [-8.2, +8.2]`, `Z ∈ [-6, +56]`):** salida desde fachada/persiana industrial enlazada con el cierre de `Mission01`, autos sedán, furgoneta de cuarentena, parada de autobús con iluminación cálida, farolas, semáforo, barricadas y autobús volcado bloqueando físicamente el frente (`Z = 52.8`), obligando el giro al Este hacia el cartel luminoso `PASAJE COMERCIAL` y su cabina eléctrica de control (`holdDuration = 40 s`).
2. **Sector 2 — Pasaje comercial y subestación lateral (interior techado en L, `X ∈ [11, 46.5]`, `Z ∈ [38, 56]`):** desvío cubierto con ladrillo modular, vigas/columnas, tubos fluorescentes físicos, generador diésel y dos gabinetes eléctricos (`Panel_AlarmCut` y `Panel_ExitPower`, `pumpHoldDuration = 45 s`), tres alcobas de servicio fuera de vista para entradas fúngicas y techo sólido en capa `0` que silencia la lluvia en interiores.
3. **Sector 3 — Plaza de la boca del metro (`+Z`, `X ∈ [26, 58]`, `Z ∈ [58, 108]`):** apertura nuevamente bajo la lluvia con autobús, furgoneta, sedanes, barricadas, farolas y la boca héroe `City_MetroEntrance_Hero` rematada por el cabezal arquitectónico `METRO · LÍNEA NORTE`, generador de respaldo, gabinete de control (`extractionHoldDuration = 60 s`), verja motorizada con `GateHardware` y vestíbulo subterráneo de evacuación y sellado rumbo a Nivel 3.

### Sistemas enlazados
- **Cierres físicos + respaldo:** perímetro cerrado por edificios, autobús/barricadas y `16` muros `BoxCollider` invisibles de respaldo (`altura = 6.5 m`, >= `4.5 m`) que impiden salir del mapa.
- **Atmósfera y post-procesado:** `Global Volume -> Assets/Settings/VP_City.asset` (ACES, Bloom contenido, SplitToning frío/ámbar, Vignette `0.18`), niebla exponencial urbana (`0.0115`), `PF_StormRain.prefab` (`StormRainRig.cs`), `Main Camera` con `renderPostProcessing = true` y FXAA.
- **NavMesh:** horneado con `NavMeshSurface` sobre colisionadores físicos (`29/29` puntos de spawn fúngico fuera de vista sobre NavMesh y con ruta completa; ruta continua `PlayerStart -> Evacuation_Metro` verificada con `PathComplete`, `14` esquinas).
- **Cinemáticas y portada:** `Mission02_Intro.playable` (`7.6 s`, 2 planos), `Mission02_Outro.playable` (`4.4 s`, encuadre del acceso sellado `METRO · LÍNEA NORTE`) y portada `Game/Assets/_Project/UI/Art/AvenidaCortada.png` (`1920 × 1080`) enlazada en `MainMenu.unity` (`FrontEnd` + `LobbyMenu`) y `MissionLoading.unity` (`MissionLaunch`).

---

## 3. Validación ejecutada en Play Mode

Se ejecutó un recorrido completo real en Play Mode desde `MainMenu.unity`:

1. **Inicio desde `MainMenu`:** selección de `02 AVENIDA CORTADA` -> Preparación -> `MissionLoading.unity` -> `Mission02.unity` (`MissionId = Mission02_AvenidaCortada`, `15` suministros iniciales generados, `CinemachineBrain` activo tras `Mission02_Intro`).
2. **Progresión completa de etapas:** `Advance -> Hold (40 s) -> Exit (Gate1Y = 5.65) -> PowerA (CkptSerial = 2) -> PowerB -> PumpHold (45 s) -> Yard (Gate2Y = 5.17, CkptSerial = 3) -> ExtractionHold (60 s) -> Evacuate (Gate3Y = 6.08) -> SealExit -> Success`.
3. **Oclusión dinámica de lluvia (`StormRainRig`):** Sector 1 Avenida `320.0` partículas/s -> Sector 2 Pasaje techado `0.0` partículas/s -> Sector 3 Plaza del metro `320.0` partículas/s (y cubierta bajo marquesina del metro `True`).
4. **Checkpoint Normal (`RPC_Retry`):** al caer en Sector 1 tras cruzar `Checkpoint_Ave` (`CkptSerial = 1`), `RPC_Retry()` restauró al operador exactamente en `(0.00, 0.25, 23.00)` con `Stage = Advance` y `HP = 100` sin reiniciar desde el principio.
5. **Defensa con 10 infectados simultáneos y FPS:** durante `ExtractionHold` en la Plaza del Metro se alcanzaron **`10/10` infectados activos simultáneos** saliendo de los callejones fúngicos con un promedio medido de **`104.4 FPS`** sobre `90` cuadros consecutivos en el Editor (lluvia activa, ACES, SSAO y reflejos húmedos).
6. **Cierre, recompensas y regreso a menú:** `SealExit` bajó la verja del metro y disparó `Success` -> `Mission02_Outro.playable` reproducido (`OutroPlayed = True`, `SuccessPresented = True`) -> otorgamiento de créditos de clase (`MissionReward = 35`, `ResultBalance = 45`) -> botón `Volver al inicio` regresó limpiamente a `MainMenu.unity`.
7. **Corrección visual en QA:** en la inspección de capturas se detectó sangrado Z de `TextMesh` (`GUI/Text Shader`) en los letreros `PASAJE COMERCIAL` y `METRO · LÍNEA NORTE`; se sustituyeron por placas opacas URP/Lit con texturas propias `BarlowCondensed` (`ZWrite On`, `Cull Back`) y se re-verificó `0` sangrado tanto de frente como desde el interior del pasaje.
8. **Console de Unity:** `0` errores y `0` advertencias propios del proyecto (solo los 5 avisos de suscripción de AI Toolkit de Unity).
9. **Integridad de alcance:** `0` cambios en personajes jugables, rigs o `WeaponGrip.cs`.

### Evidencia visual
- Inicio jugable en Avenida con lluvia: [M02_Play_02_Intro.png](Evidence/CAMPAIGN-ENV-01/M02_Play_02_Intro.png)
- Sector 2 Pasaje interior seco e infectados entrando por el arco: [M02_Play_03_Passage.png](Evidence/CAMPAIGN-ENV-01/M02_Play_03_Passage.png)
- Sector 3 Plaza del Metro en defensa con lluvia y horda activa: [M02_Play_04_MetroPlaza_Horde.png](Evidence/CAMPAIGN-ENV-01/M02_Play_04_MetroPlaza_Horde.png)
- Cierre `Mission02_Outro` con acceso `METRO · LÍNEA NORTE` sellado: [M02_Play_05_Outro.png](Evidence/CAMPAIGN-ENV-01/M02_Play_05_Outro.png)
- Verificación final de placas opacas sin sangrado Z: [M02_Verify_Signs_Avenue.png](Evidence/CAMPAIGN-ENV-01/M02_Verify_Signs_Avenue.png), [M02_Verify_Signs_PassBack.png](Evidence/CAMPAIGN-ENV-01/M02_Verify_Signs_PassBack.png), [M02_Verify_Signs_Metro.png](Evidence/CAMPAIGN-ENV-01/M02_Verify_Signs_Metro.png)

---

## 4. Pendiente para prueba jugable del autor

1. Abrir `MainMenu.unity`, entrar a Operaciones y comprobar la ficha y portada de `02 AVENIDA CORTADA`.
2. Jugar el recorrido completo a pie en Normal (Avenida -> Pasaje comercial -> Plaza del Metro), validando ritmo de los 3 aguantes, cobertura detrás de vehículos, sensación de combate bajo lluvia y visibilidad nocturna.
3. Probar una sesión cooperativa de dos clientes seleccionando `02 AVENIDA CORTADA` en `LobbyRoom`.
