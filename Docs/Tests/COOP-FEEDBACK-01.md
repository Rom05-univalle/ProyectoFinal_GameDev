# COOP-FEEDBACK-01 — Mejoras post-playtest cooperativo (8 puntos)

- **Fecha:** 26 de noviembre de 2026
- **Entorno:** Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`), Blender `5.2.3 LTS`
- **Build Windows:** No generada en esta entrega por instrucción explícita del autor.
- **Límites respetados:** Sin modificar mallas/rigs de los 4 personajes jugables ni `WeaponGrip.cs`. Sin scripts desechables de setup en runtime.

## Cambios implementados

1. **Nombre de operador editable en `MainMenu` (arriba a la derecha):**
   - `ClassProfile.PlayerName` persistido en `PlayerPrefs` (`SanitizeName`, máximo `14` caracteres, por defecto `"Operador"`).
   - Tarjeta persistente `OperatorNameCard` arriba a la derecha en `Home` de `MainMenu.unity` conectada a `FrontEnd.playerNameInput`.
   - Sincronización inmediata del nombre al entrar a sala (`LobbyRoom.RPC_SetProfile` / `RPC_SetReady`), visualización en plazas (`Mateo (Tú)`) y replicación en partida mediante `[Networked] NetworkString<_16> PlayerMotor.DisplayName`.

2. **Placa flotante de nombre sobre compañeros en partida:**
   - Nuevo componente `Game/Assets/_Project/Player/Scripts/PlayerNameplate.cs` y jerarquía persistente `OverheadNameplate` en `Player.prefab`.
   - Oculta en el jugador local y durante cinemáticas (`CinematicPresenter.Playing`).
   - Orientada a `Camera.main` con escalado por distancia; muestra nombre, clase en mayúsculas o estado carmesí `CAÍDO · NECESITA REANIMACIÓN` y barra de salud en vivo.

3. **Respiro de spawn tras finalizar un aguante:**
   - En `MissionDirector.cs`, al cerrar cualquier defensa (`Hold`, `PumpHold`, `ExtractionHold`) se activa `CheckpointBreatherTimer = 14 s` y `WaveTimer = 7.5 s`.
   - Durante el respiro se reduce el cupo simultáneo (`2 + jugadores extra`), el tamaño de grupo (`1`) y el intervalo (`9.5 s`) para permitir curarse, recargar y reanimar antes del siguiente sector.

4. **Postura de caído a 4 puntos de apoyo y arrastre lento (`WASD`):**
   - Producidas en Blender `5.2.3 LTS` con `Tools/Art/build_downed_crawl_anims.py` (sin modificar el `.blend` CC0 original): fuente editable `ArtSource/Animations/DownedCrawl.blend` y exportación Unity Humanoid `Game/Assets/_Project/Animations/DownedCrawl.fbx` con los clips en bucle `Downed_AllFours_Idle` (`1.97 s`) y `Downed_AllFours_Crawl` (`1.30 s`), apoyo de manos y rodillas en `Z = 0`.
   - Conectados en `MannequinGameplay.controller` (`Down` -> `Downed_AllFours_Idle`, `DownCrawl` -> `Downed_AllFours_Crawl` controlado por `MoveRate`).
   - En `PlayerMotor.cs`, `PlayerPresentation.cs`, `ShoulderCamera.cs` y `SessionPresenter.cs`: arrastre lento con `WASD` (`crawlSpeed = 1.25 m/s`, cápsula baja `0.72 m`, cámara baja `0.68 m`, armas ocultas al estar caído, inmovilización automática cuando un aliado te reanima y aviso HUD `"CAÍDO · WASD arrastrarte · Espera ayuda"`).

5. **Curar compañeros heridos con tu botiquín (`F` y `H` inteligente):**
   - Nuevo botón de red `PlayerButton.HealAlly` enlazado a `F` en `PlayerCommand.cs` y `LocalInputReader.cs`.
   - En `PlayerVitals.cs`: `NearbyInjuredAlly()`, `BeingHealedByAlly()`, `ReceiveHeal()`, `HealingTarget` y `HealingAlly`. Pulsar `F` (o `H` si tienes `100` de salud cerca de un aliado herido) aplica tu botiquín y tus bonificaciones de Médico (`N2/N3/N4`) al compañero; cancela si el aliado se aleja `> 3.2 m`.
   - Avisos en `SessionPresenter.cs` para curador y objetivo (`"F · Curar a <Nombre> (botiquín)"`, `"Curando compañero"`, `"<Nombre> te está curando"`).
   - Diagrama `Game/Assets/_Project/UI/Art/ControlsKeyboardMap.png` actualizado con rejilla `15.0U` alineada, `F · Curar al.` y `WASD · Desplazarse / arrastrarse caído`.

6. **Flujo cooperativo directo a sala y selección exclusiva del anfitrión:**
   - En `FrontEnd.cs`, pulsar `CAMPAÑA COOPERATIVA` lleva directo a `Preparación` (crear o unirse a sala por código) sin elegir misión antes.
   - En `LobbyRoom.cs` y `LobbyMenu.cs` (`MainMenu.unity`), solo el anfitrión dispone de los controles de misión (`01 ABRIR PASO` / `02 AVENIDA CORTADA`) y dificultad (`NORMAL` / `DIFÍCIL`) dentro de `Sala`; los clientes ven la selección sincronizada y su explicación en modo solo lectura.

7. **Selector claro de dificultad (`NORMAL` / `DIFÍCIL`) y retirada del check de machete:**
   - Sustituida la casilla ambigua `hard` por botones resaltados `NORMAL` y `DIFÍCIL` con tarjeta explicativa clara (puntos de control, penalización y recompensa) tanto en Preparación individual como en Sala cooperativa.
   - Oculta y retirada del flujo la opción `"Empezar con machete equipado"`.

8. **Continuación directa a la siguiente misión sin salir de la sala:**
   - `MissionCatalog.TryGetNextPlayable` enlaza `Mission01` -> `Mission02`.
   - Botón `Siguiente misión · Avenida cortada` integrado en `ResultPanel` de `Mission01.unity` y `Mission02.unity` (`SessionPresenter.nextMission`), habilitado en victoria para Solo y Anfitrión cooperativo.
   - `MissionDirector.RPC_NextMission()` guarda `(Class, ClassLevel, DisplayName)` en `LobbyTravel.Members`, limpia los `PlayerObject` anteriores y carga la siguiente escena sobre el mismo `NetworkRunner` persistente (`DontDestroyOnLoad` + reenganche en `GameSession.Start()` para anfitrión y clientes).

## Validación ejecutada

| Prueba | Resultado | Evidencia |
| --- | --- | --- |
| Compilación C# Unity (`12` scripts nuevos/actualizados) | `0` errores, `0` advertencias | Console limpio |
| Blender QA poses `Downed_AllFours_Idle` y `Downed_AllFours_Crawl` | Palmas planas, rodillas/pies en `Z = 0`, cabeza al frente | [Blender_DownedIdle_QA.png](Evidence/CAMPAIGN-ENV-01/Blender_DownedIdle_QA.png), [Blender_DownedCrawl_QA.png](Evidence/CAMPAIGN-ENV-01/Blender_DownedCrawl_QA.png) |
| Nombre de operador en portada `MainMenu` | Campo `Mateo` visible arriba a la derecha, guardado en `PlayerPrefs` | [Coop2_01_MainMenuName.png](Evidence/CAMPAIGN-ENV-01/Coop2_01_MainMenuName.png) |
| Selector `NORMAL` / `DIFÍCIL` sin check de machete (Solo) | Botones resaltados y explicación legible | [Coop2_02_DifficultySelect.png](Evidence/CAMPAIGN-ENV-01/Coop2_02_DifficultySelect.png) |
| Flujo `CAMPAÑA COOPERATIVA` directo a código de sala | Salta Operaciones, textos sin recortes | [Coop2_03_CoopDirectPrep.png](Evidence/CAMPAIGN-ENV-01/Coop2_03_CoopDirectPrep.png) |
| Controles de anfitrión en `Sala` (`01`/`02` y `NORMAL`/`DIFÍCIL`) | Cambios en vivo + nombre `Mateo (Tú)` | [Coop2_04_LobbyHostControls.png](Evidence/CAMPAIGN-ENV-01/Coop2_04_LobbyHostControls.png) |
| Placa sobre compañero caído + postura a 4 puntos + arrastre `WASD` | `Sofía` / `CAÍDO · NECESITA REANIMACIÓN` nítida sobre pose a 4 puntos; arrastre vivo verificado (`13.30 m` a `1.25 m/s`, cámara `0.86 m`, HUD caído sin solape) | [Coop2_05_NameplateAndAllFours.png](Evidence/CAMPAIGN-ENV-01/Coop2_05_NameplateAndAllFours.png) |
| Curación a aliado + respiro post-aguante en `Mission01` | `ReceiveHeal(45)` verificado (`40 -> 85 HP`); `WaveTimer = 7.50 s` al terminar aguante | Play Mode `Mission01` |
| Panel `Controles` en Pausa actualizado | Teclado `15.0U` alineado sin desbordes ni recortes, `F · Curar al.` y `WASD` | [Coop2_06_ControlsF.png](Evidence/CAMPAIGN-ENV-01/Coop2_06_ControlsF.png) |
| Transición directa `Mission01 -> Mission02` desde pantalla de victoria | Clic en `Siguiente misión · Avenida cortada` cargó `Mission02` con `RunnerRunning = True`, `Stage = Advance`, `DisplayName = Mateo`, `HP = 100` | [Coop2_07_NextMissionResult.png](Evidence/CAMPAIGN-ENV-01/Coop2_07_NextMissionResult.png) |

## Anexo 2026-11-28 — Recarga automática al vaciar cargador

- **Cambio en `Game/Assets/_Project/Combat/Scripts/PlayerCombat.cs`:** al quedar el arma de fuego equipada con `Magazine == 0` y `Reserve > 0` (tras finalizar `AttackTimer` del último disparo, al cambiar a un arma vacía o al reponer munición en estación), inicia `ReloadTimer` automáticamente mientras el jugador esté vivo y no esté curando, reanimando ni esquivando. Pulsar `R` sigue permitiendo recarga manual parcial en cualquier momento.
- **Validación en Play Mode (`Mission01`, `0` errores propios en Console):**
  - `0/48` sin pulsar `R`: recarga automática completada a `12/36` (`ReloadCompleteSerial: 0 -> 1`).
  - `5/36` sin pulsar `R`: permanece en `5/36` (`Reloading = False`).
  - `5/36` pulsando `R`: recarga manual completada a `12/29` (`ReloadCompleteSerial: 1 -> 2`).
  - `0/0` sin reserva: `Reloading = False` (sin bucle).

## Pendiente para prueba jugable del autor

1. Probar en 2 o más equipos reales (cuando el autor pida compilar el nuevo ejecutable):
   - Edición de nombre y visibilidad de placas sobre compañeros a corta y media distancia.
   - Curación mutua con `F` / `H` en partida real entre 2 clientes y verificación de bonificaciones de Médico.
   - Arrastre caído con `WASD` + bloqueo al ser reanimado por un compañero.
   - Cambio de misión y dificultad por el anfitrión en `Sala` visto desde un cliente, y paso directo `Mission01 -> Mission02` con varios jugadores en sala.
   - Sensación del respiro de `14 s` tras cerrar los aguantes de bomba y evacuación.
