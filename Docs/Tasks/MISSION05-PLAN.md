# MISSION05-PLAN · Diseño aprobado y plan de producción de Nivel 5 («Núcleo del laboratorio»)

Plan operativo aprobado por el autor el 2026-12-06. Cierra el arco narrativo de la campaña de 5 capítulos (`Mission01` -> `Mission02` -> `Mission03` -> `Mission04` -> `Mission05`) con extracción aérea en la azotea del Laboratorio.

> **Decisiones confirmadas por el autor (2026-12-06):**
> 1. **Cierre final de campaña con extracción aérea:** el capítulo culmina en la azotea/helipuerto del Laboratorio con el regreso del helicóptero de extracción (`Hero_InsertionHeli`), cerrando el arco iniciado en la inserción abortada de `Mission01`.
> 2. **Ambientación clínico-brutalista invadida por hongos (3 sectores en S):** (1) Esclusa interior y Ala de Triaje/Cuarentena -> (2) Galería de Cultivo y Biocontención en 2 plantas reales (`Y = 0.0 m` y `+3.60 m`) con pasarela de observación -> (3) Azotea y Helipuerto de Extracción (`Y = +3.60 m`, cielo abierto de mañana despejada) con secuencia héroe animada (`LabSequence.cs`).
> 3. **Acabado visual `Mission04-02` + `VISUAL-PARITY-01` desde el día 1:** kit modular Blender propio `LabInterior_Kit` + superficies PBR `2048 × 2048` sin costuras (`0` materiales sin `_BaseMap`), `Reflection Probes` por sector, haces de luz suaves, partículas ambientales de bajo coste (esporas y vapor en interiores, sin lluvia), `VP_Mission05.asset`, `0` vacíos, colisionadores al ras y QA completo en Play Mode.

---

## 1. Continuidad diegética y trazado espacial

- **Arranque desde `Mission04`:** el escuadrón inicia en `(0, 0, -2)` dentro de la esclusa interior descontaminada (`ESCLUSA INTERIOR · BIOCONTENCIÓN`), con la compuerta blindada cerrada detrás (`Lab_BlastDoor_Leaf` y luz blanca clínica) conectando directamente con `Mission04_Outro.playable`.
- **Sector 01 — Esclusa y Ala de Triaje (`Z = -6..42`, `X = -14..+14`, `Y = 0.0 m`, techo `5.4 m`):**
  - `Advance -> Hold (60 s) -> Exit`: corredor clínico de hormigón y azulejo técnico, arcos de descontaminación, módulos médicos/servidores como cobertura, primeras vitrinas de cultivo rotas y brotes fúngicos. Activar consola de bioseguridad (`Mechanism_Gate1`) y defender la apertura de la compuerta blindada `Gate1_BioBulkhead_Leaf` (`Z = 42.0`).
- **Sector 02 — Galería de Cultivo en 2 plantas (`Z = 42..96`, `X = -22..+18`, `Y = 0.0` y `+3.60 m`, techo `9.2 m`):**
  - `PowerA -> PowerB -> PumpHold (80 s) -> Yard`: atrio de doble altura con `4` cilindros monumentales de cultivo (`Lab_CultureTube_Hero`: `2` cian intactos, `2` ámbar fracturados por hongos). Dos escaleras calibradas de acero (`18.435°`, sin escalón fantasma, barandas completas con zócalo) suben a la pasarela de observación (`+3.60 m`, `PowerA`: descargar datos de contención) y bajan al núcleo central (`0.0 m`, `PowerB`: activar purga y liberar acceso a azotea). Durante `PumpHold`, `LabSequence.cs` anima el pulso de purga del núcleo y ventilación de vapor antes de abrir `Gate2_RooftopBulkhead_Leaf` (`Z = 96.0`).
- **Sector 03 — Azotea y Helipuerto de Extracción (`Z = 96..154`, `X = -38..+12`, `Y = +3.60 m`, cielo abierto):**
  - `Yard -> ExtractionHold (95 s) -> Evacuate -> SealExit`: rampa interior-azotea suave (`11.5°`, `Y = 0.0 -> +3.60 m`) que desemboca en la cubierta exterior bajo mañana despejada sobre el cañón fluvial y la ciudad lejana. Activar la baliza de comunicaciones (`Panel_HelipadBeacon`) y defender la cubierta mientras `LabSequence.cs` aproxima y aterriza `Hero_InsertionHeli` (rotores girando y foco de búsqueda activo) sobre la plataforma `H` (`Z = 146.5`). Al tocar pista, abre la compuerta blindada del helipuerto (`Gate3_HelipadBlastGate`, `Z = 136.0`), el equipo corre a la zona de embarque junto al helicóptero (`evacuationPoint`), `Gate3` sella detrás y `Mission05_Outro.playable` (`9.0 s`) muestra el despegue y retirada sobre el horizonte cerrando la campaña.

---

## 2. Reglas no negociables heredadas (`PRODUCTION_REVIEW.md` + `AGENTS.md`)

- **No tocar:** mallas/rigs de los 4 operadores, `Player.prefab`, `WeaponGrip.cs` ni `Game/Assets/Photon/`.
- **Reutilizar intacto:** `MissionDirector.cs`, `GameSession.cs`, `LobbyRoom.cs`, `CinematicPresenter.cs`, `EnvironmentWearLit.shader`, `ShoulderCamera.cs` (Opción A), `PlayerMotor.cs`/`PlayerPresentation.cs` (sprint en escaleras/rampas) y carryover `Mission04 -> Mission05`.
- **Arte Blender 5.2.3 LTS:** `Tools/Art/build_lab_interior_kit.py` -> `ArtSource/Environment/LabInterior_Kit.blend` -> FBX en `Game/Assets/_Project/Art/Environment/Lab/`, `qa_check.py --profile game` con `0` errores en `100 %` de los FBX; texturas PBR `2048 × 2048` en `Tools/Art/build_lab_pbr_textures.py` y placas sobrias en `Tools/Art/build_lab_signs.py`.
- **Colisiones y navegación:** `BoxCollider` en `Layer 0` al ras exacto del frente visible de cada muro y prop; colisionadores de techo bajo luminarias en interiores; `AntiClimbVolume` en `Layer 2` sin voladizos; rampas continuas calibradas al milímetro en escaleras y subida a azotea; `NavMeshSurface` con `100 %` de spawns/recursos válidos, `0` huecos/vacíos y `PathComplete` en toda la ruta.
- **QA Play Mode obligatorio:** `0` errores propios en Console, sprint subida/bajada en escaleras y rampa azotea con `0` `notGnd`/`falseJump`, barrido de cámara `360°` (`420°/s`) en `6` muros/rincones con `0` solapamientos, flood-fill `0` vacíos, horda activa con `>= 90 FPS`, aterrizaje de helicóptero sincronizado, `SealExit`, `Outro`, `RPC_Retry` y continuación directa `Mission04 -> Mission05` conservando `NetworkRunner` y carryover.

---

## 3. Hitos de ejecución

1. **Hito 5A — Kit modular `LabInterior_Kit` + PBR `2048 px` + señalética:** producir FBX mid-poly con `qa_check.py` `0` errores, `3` atlas `2048 px`, `6` juegos de superficies PBR `2048 px` sin costuras, `6` placas señaléticas sobrias y `VP_Mission05.asset`.
2. **Hito 5B — Escena `Mission05.unity`, iluminación `VISUAL-PARITY-01`, `LabSequence.cs`, `NavMesh` y cinemáticas:** construir escena persistente en S de 3 sectores, `Reflection Probes`, haces de luz suaves, esporas/vapor ambientales, `LabSequence.cs`, `NavMeshSurface` y `Mission05_Intro.playable` / `Mission05_Outro.playable`.
3. **Hito 5C — Integración en campaña/menú/sala, portada y QA Play Mode:** `MissionCatalog.cs` (`Mission05_NucleoLaboratorio = 4`), `EditorBuildSettings`, `FrontEnd.cs`, `LobbyMenu.cs`, `SessionPresenter.cs`, `MainMenu.unity`, `MissionLoading.unity`, portada `NucleoLaboratorio.png`, validación completa en Play Mode y sincronización de Obsidian/GDD.
