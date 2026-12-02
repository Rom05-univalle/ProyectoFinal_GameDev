# MISSION04-PLAN · Diseño aprobado y cierre técnico de Nivel 4 («Viaducto roto»)

Plan ejecutado y cerrado técnicamente en Play Mode el 2026-12-02 (`MISSION04-01`). Ver registro completo de producción, mediciones y evidencia en [MISSION04-01](../Tests/MISSION04-01.md).

> **Decisiones cerradas con el autor:** (1) Ambientación «Viaducto roto» al amanecer neblinoso frío-dorado con llovizna residual fina (`PF_StormRain`, `115` exterior / `0` interiores); (2) Capítulo intermedio (reservando el interior del Laboratorio para `Mission05`); (3) Tren héroe `Hero_MetroTrain_Assembly` frenando al salir del túnel norte ante el tramo colapsado; (4) `3` sectores en S reutilizando `MissionDirector.cs` (`60 / 80 / 95 s`) con verticalidad real de 2 plantas en Torre de Señalización (`+3.60 m`) y puente basculante `26 m` sincronizado con `ViaductSequence.cs` (`-64° -> 0°`) hasta la Esclusa Blindada exterior del Laboratorio; (5) Validación completa en Play Mode sin build Windows.

---

## 1. Continuidad narrativa desde `Mission03`

- **Cierre actual de `Mission03` («Línea subterránea»):** el escuadrón aborda el tren héroe de evacuación en el andén «Línea Norte», las puertas corredizas se cierran, los faros iluminan el túnel norte y el tren acelera internándose en la red subterránea rumbo al siguiente destino camino al **Laboratorio lejano** ([CAMPAIGN-ENV-01](CAMPAIGN-ENV-01.md)).
- **Arranque diegético obligatorio de `Mission04`:** la intro (`Mission04_Intro.playable`, `~8–9 s`, saltable) debe abrir directamente con la **llegada o detención forzada del mismo tren de metro** saliendo del túnel norte hacia la nueva zona (estación exterior/trinchera ferroviaria, terminal de enlace o puente/patio ferroviario dañado), preservando coherencia visual con `Hero_MetroTrain_Assembly`.

---

## 2. Decisiones abiertas para confirmar con el autor (1 ronda breve antes de construir)

1. **Ambientación e identidad visual del Nivel 4 (evitando repetir fábrica, avenida o túnel subterráneo):**
   - **Opción A — «Terminal exterior / Patio ferroviario en cuarentena» (puente hacia el complejo científico):** el tren sale del túnel a cielo abierto bajo niebla crepuscular/amanecer lluvioso y se detiene ante un puente/desvío ferroviario colapsado; el equipo cruza cocheras de trenes, pasarelas elevadas de control y el perímetro de contención del Laboratorio.
   - **Opción B — «Hospital de campaña / Perímetro de cuarentena»:** el tren llega a la estación terminal bajo un distrito sanitario militarizado; el escuadrón sube a la superficie, cruza carpas médicas de triaje, patio de ambulancias y control biométrico hacia la entrada del Laboratorio.
   - **Opción C — «Perímetro del Laboratorio / Puente de acceso» (capítulo clímax o penúltimo):** el tren emerge directamente en la trinchera de carga exterior del Laboratorio (arquitectura de hormigón brutalista, torres de ventilación, puestos de descontaminación y puente de acceso principal).
2. **Estructura de campaña (`4` capítulos cerrando historia vs `5` capítulos):**
   - ¿`Mission04` es un capítulo intermedio (dejando el interior del Laboratorio para un posible `Mission05`) o cierra la llegada/acceso al Laboratorio como capítulo 4?
3. **Variación de objetivos/ritmo respecto a `Mission01–03` (reutilizando `MissionDirector.cs`):**
   - Mantener trazado guiado en L/S en `3` sectores (`~60 / 80 / 95 s` o tiempos ajustados) con identidad propia por sector:
     - *Sector 01:* salida del tren accidentado/detenido -> despejar primer bloqueo.
     - *Sector 02:* búsqueda/activación dual (`PowerA` + `PowerB`) con elevación o pasarela para romper monotonía plana.
     - *Sector 03:* aguante final con lectura diegética clara (sin puertas de garaje fuera de lugar) y cierre cinemático real.
   - Decidir si `Mission04` incorpora una variación táctica ligera (p. ej. zona protegible/descontaminación o foco de presión nuevo) o prioriza terminar rápido el nivel jugable reutilizando la base estable actual.
4. **Clima y paleta (`VP_Mission04.asset`):**
   - Contrastar frente a `Mission01` (noche/tormenta industrial ámbar), `Mission02` (tarde fría lluviosa) y `Mission03` (penumbra subterránea fluorescente/emergencia): p. ej. **amanecer neblinoso frío-oclusivo con luces de baliza/sodio** o **lluvia crepuscular con reflectores militares**.

---

## 3. Estándar técnico y lecciones obligatorias heredadas (`PRODUCTION_REVIEW.md`)

Todo lo siguiente se aplica desde el día 1 en `Mission04` sin reabrir sistemas ya validados:

- **No tocar:** mallas/rigs de los `4` operadores, `Player.prefab`, `WeaponGrip.cs` ni el SDK `Game/Assets/Photon/`.
- **Reutilizar intacto:** `MissionDirector.cs`, `GameSession.cs`, `MissionCatalog.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `EnvironmentWearLit.shader`, `ShoulderCamera.cs` (Opción A ya blindada), `PlayerMotor.cs` / `PlayerPresentation.cs` (sprint en rampas/escaleras ya estabilizado) y sistemas `COOP-FEEDBACK-01/02` (respiro `14 s`, desangrado `60 s` + espectador, curación `F`/`H`, recarga automática, paso directo `Mission03 -> Mission04`).
- **Arte 3D en Blender 5.2.3 LTS (`Tools/Art/build_mission04_kit.py` -> `ArtSource/Environment/` -> `Game/Assets/_Project/Art/Environment/`):**
  - Modelos mid-poly detallados y no cúbicos; `qa_check.py --profile game` con `0` errores en `100 %` de los FBX.
  - Atlas PBR `2048 × 2048` en `EnvironmentWearLit.shader` (GPU Instancing, humedad/charcos, Vertex Color, proyección triplanar vertical `U = X + Y, V = Z`).
  - Señalética opaca `BarlowCondensed` (`ZWrite On`, `Cull Back`) y coherencia diegética absoluta en cierres y puertas.
- **Colisiones, cámara y navegación:**
  - Todo muro visual cercano a zonas transitables debe tener `BoxCollider` (`Layer 0`) **al ras exacto de su cara frontal visible** (prohibido dejar fachadas huecas `0.5 m` delante del colisionador).
  - Cierres físicos creíbles + muros respaldo `>= 4.5 m`, `AntiClimbVolume` en `Layer 2` sin voladizos laterales, y colisionadores de techo/dintel bajo luminarias si hay interiores bajos.
  - Si hay escaleras o rampas: `BoxCollider` inclinado calibrado al milímetro sobre las narices de peldaños y prueba obligatoria de **sprint (`Shift`, `5.4 m/s`)** subida/bajada + salto real (`Space`).
  - `NavMeshSurface` horneado con `100 %` de spawns/recursos válidos, `0` pasos estrechos (`0.05–1.05 m`) y `PathComplete` en toda la ruta.
- **Integración de campaña:**
  - Añadir `Mission04.unity` a `EditorBuildSettings.asset`.
  - Activar entrada en `MissionCatalog.cs` (`Playable = true`, subtítulos propios, portada nueva), `MainMenu.unity` (`FrontEnd.cs` + `LobbyMenu.cs` / `LobbyRoom.cs`), `MissionLoading.unity`, `SessionPresenter.cs` y transición directa `Mission03 -> Mission04` en el mismo `NetworkRunner`.
- **QA Play Mode obligatorio antes de aprobar:**
  - `0` errores propios en Console, FPS estables con `10–12` infectados activos, giros `360°` (`420°/s`) pegado a paredes y rincones de `90°` con `0` solapamientos de cámara, sprint subida/bajada en rampas/escaleras con `0` poses falsas `Jump`, `RPC_Retry` limpio y transición directa `Mission03 -> Mission04`.

---

## 4. Hitos sugeridos de ejecución para `Mission04`

1. **Hito 4A — Cierre de diseño + Kit modular Blender:** confirmar ambientación/sectores con el autor, producir kit modular PBR `2048 px` (`qa_check.py` `0` errores), perfil `VP_Mission04.asset` y registro en `Docs/ASSETS.md`.
2. **Hito 4B — Montaje `Mission04.unity`, colisiones, `NavMesh` y cinemáticas:** construir escena persistente en L/S, colisionadores al ras, `NavMeshSurface`, `Mission04_Intro.playable` (llegada del tren de `Mission03`) y `Mission04_Outro.playable`.
3. **Hito 4C — Integración campaña/menú/sala y QA Play Mode exhaustivo:** `MissionCatalog`, `EditorBuildSettings`, portada, continuación directa `Mission03 -> Mission04`, batería completa de Play Mode (combate, rampas, cámara `360°`, retry) y actualización documental.
