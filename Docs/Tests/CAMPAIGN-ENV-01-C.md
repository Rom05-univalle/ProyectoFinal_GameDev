# Registro de prueba · CAMPAIGN-ENV-01 (Hito C — Base multimisión reutilizable)

- **ID:** CAMPAIGN-ENV-01-C
- **Fecha:** 2026-11-25
- **Agente:** Antigravity (Gemini 4 Neon)
- **Editor:** Unity 6000.5.6f1 (URP 17.5.0, Photon Fusion 2.1.3)
- **Archivos:** `MissionCatalog.cs`, `MissionDirector.cs`, `MissionLaunch.cs`, `LobbyRoom.cs`, `LobbyMenu.cs`, `FrontEnd.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `MissionAudio.cs`, `GameSession.cs`, `MainMenu.unity`, `MissionLoading.unity`, `Mission02.unity` (escena base persistente en Build Settings), `EditorBuildSettings.asset`.

## Cambios verificados

1. **`MissionCatalog`:** catálogo inmutable de capítulos (`Mission01_AbrirPaso`, `Mission02_AvenidaCortada`, `Mission03_LineaSubterranea`), textos de Operaciones/Preparación/Sala/Carga, etiquetas de objetivo e interacción por etapa y subtítulos de intro/cierre por misión.
2. **Enrutamiento dinámico y sincronización cooperativa:** `MissionLaunch.Request` incluye `MissionId`, `MissionLoading.unity` presenta sector/título/arte/resumen de la misión elegida y carga su escena dinámicamente. `LobbyRoom` replica `[Networked] MissionId SelectedMission` para anfitrión y clientes y lanza `MissionCatalog.Get(SelectedMission).ScenePath`.
3. **Selector en `FrontEnd` y `LobbyMenu`:** `01 ABRIR PASO` y `02 AVENIDA CORTADA` habilitados con vista previa dinámica en `Ficha de operación`, `Preparación` y `Sala`; `03 EN DESARROLLO` deshabilitado como referencia de continuidad.
4. **`MissionDirector` reutilizable:** parametrizado por `MissionId`, planos orientables (`accessTrigger`, `checkpoint`, `yardCheckpoint`, vector `extractionForward` calculado hacia `evacuationPoint` para mapas en L/S), `retrySpawnPoint`, duraciones configurables por defensa (`holdDuration`, `pumpHoldDuration`, `extractionHoldDuration`, `defensePrepSeconds`) y conservación intacta de checkpoints Normal, reinicio Difícil, pagos por etapa y progresión de las 4 clases.

## Resultados en Play Mode

- **Selector `Operaciones` (`Evidence/CAMPAIGN-ENV-01/HitoC_01_LevelSelect.png`):** `01 ABRIR PASO` (`interactable=True`), `02 AVENIDA CORTADA` (`interactable=True`), `03 EN DESARROLLO` (`interactable=False`). Cambio de ficha e imagen (`AbrirPaso` <-> `OvergrownCity`) verificado.
- **Lanzamiento Individual `Mission02`:** `MainMenu -> MissionLoading -> Mission02`, `HasPlayer=True`, `MissionDirector.MissionId=Mission02_AvenidaCortada`, `Interaction='Abrir el paso al pasaje comercial'`, `Objective='01 / AVENIDA · Avanza por el bloqueo y activa el desvío'`, `CinematicPresenter introTitle='AVENIDA CORTADA'`.
- **Sala cooperativa `LobbyRoom` (`Evidence/CAMPAIGN-ENV-01/HitoC_02_Lobby_M02.png`):** sala `HITOCM02` en modo Host replicó `LobbyRoom.SelectedMission=Mission02_AvenidaCortada`, mostró `NIVEL 2 / AVENIDA CORTADA`, aceptó `Ready` -> `CanLaunch=True` y lanzó `Mission02` en modo `Host` (`HasPlayer=True`).
- **Regresión `Mission01`:** `MainMenu -> MissionLoading -> Mission01`, `HasPlayer=True`, `MissionId=Mission01_AbrirPaso`, `Interaction='Activar la compuerta'`, `IntroTitle='ABRIR PASO'`.
- **Console:** `0` errores propios del proyecto en toda la secuencia.

## Pendientes para Hito D y usuario

- Hito D sustituye la geometría base de `Mission02.unity` por el escenario urbano completo creado en Blender (`CityStreets_Kit`) con recorrido en L/S, iluminación, lluvia y NavMesh propio.
- Pendiente del usuario: prueba cooperativa con dos clientes confirmando que el cliente remoto ve `NIVEL 2 / AVENIDA CORTADA` al unirse a la sala del anfitrión.
