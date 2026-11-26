# MULTIPLAYER-COOP-QA-01 — Auditoría multijugador, correcciones de reanimación, prueba real de 2 procesos y build Windows

**Fecha:** 2026-11-26  
**Versión:** Unity 6000.5.6f1, URP 17.5.0, Photon Fusion 2.1.3 Build 2390  
**Scripts actualizados:** `PlayerVitals.cs`, `PlayerMotor.cs`, `PlayerCombat.cs`, `SessionPresenter.cs`, `CinematicPresenter.cs`  
**Build Windows x64 (local, fuera de Git):** `Game/Builds/LineaDeRuptura_Coop/LineaDeRuptura.exe` (`439.4 MB`, empaquetado también en `Game/Builds/LineaDeRuptura_Coop.zip`)

## Auditoría completa de sistemas cooperativos

1. **Salas y sincronización de misión (`LobbyRoom.cs`, `LobbyMenu.cs`, `FrontEnd.cs`):**
   - Creación de sala privada con código (`IsVisible = false`, `EnableClientSessionCreation = false`, capacidad `4`).
   - Selección exclusiva de clase entre los `4` operadores (`Granadero`, `Médico`, `Fusilero`, `Bombero`), estado `Listo` con envío del nivel guardado real (`ClassProfile.Level(local.Class)`), sincronización de misión `[Networked] SelectedMission` (`Mission01` / `Mission02`), bloqueo de entradas tardías al iniciar (`IsOpen = false` + `CheckJoin`) y avisos en español ante errores (`GameNotFound`, `GameClosed`, `GameIsFull`, `GameIdAlreadyExists`).
   - Fijada región `sa` (Sudamérica) en `PhotonAppSettings.asset` local (ignorado por Git) para evitar que jugadores en distintos proveedores de Internet caigan en regiones distintas (`sa` vs `us`) y no encuentren la sala.

2. **Posicionamiento de 4 jugadores (`Mission01.unity`, `Mission02.unity`, `GameSession.cs`):**
   - Verificados los `4` desplazamientos laterales (`0.0`, `+1.2`, `-1.2`, `-2.4 m`) en `PlayerStart`, `retrySpawnPoint`, `destination` y `yardCheckpoint` de ambas misiones: `4/4` sobre `NavMesh` (`d <= 0.03 m`) y `0` colisiones superpuestas.

3. **Progreso y habilidades guardadas (`ClassProfile.cs`, `PlayerCombat.cs`, `PlayerMotor.cs`, `PlayerVitals.cs`, `GrenadeAbility.cs`, `ShoulderCamera.cs`):**
   - Créditos y niveles `N1–N4` de las `4` clases se guardan en disco al instante (`PlayerPrefs.Save()` con respaldo `.backup` y deduplicación por `RewardReceipt` en victorias y derrotas tanto en anfitrión como en clientes).
   - Confirmado el envío del nivel por clase de cada cliente en `RPC_SetReady` y su aplicación autoritativa en `GameSession.PlayerJoined`: granadas (`N1–N4`), botiquín inicial/curación/reanimación rápida de Médico (`N1–N4`), recarga/zoom/cajas `G`/fusil de Fusilero (`N1–N4`) y aguante/voltereta/regeneración/hacha de Bombero (`N1–N4`).
   - Se conservaron sin tocar `companyName` y `productName` en `PlayerSettings` para no alterar las rutas de `PlayerPrefs` existentes.

4. **Correcciones aplicadas tras la auditoría (`5` scripts):**
   - `PlayerVitals.cs`: cambiado `Assisting` a `!AssistTimer.ExpiredOrNotRunning(Runner)` (consistente con el resto de `TickTimer` en proxies) y añadido `BeingAssisted(out float remaining)` para retroalimentación en el HUD del jugador caído.
   - `PlayerMotor.cs`: bloqueado desplazamiento/salto/apuntado mientras `vitals.Assisting` (evita deslizarse arrodillado; permite cancelar con voltereta `Alt` o soltando `E`), giro automático suave hacia el compañero caído y reemplazo del obsoleto `FindFirstObjectByType` por `FindAnyObjectByType` (`0` advertencias de compilación).
   - `PlayerCombat.cs`: bloqueados granadas, recarga, despliegue de cajas y disparos/golpes mientras `vitals.Assisting`.
   - `SessionPresenter.cs`: el jugador caído ahora ve `"CAÍDO · Espera a que un compañero te reanime"` y `"Te están reanimando · X.X s"` cuando un aliado mantiene `E`.
   - `CinematicPresenter.cs`: habilitado salto de intro local (`Mantén Espacio o Enter`) también para clientes cooperativos, evitando que el anfitrión empiece a combatir mientras el cliente sigue en cinemática.

## Prueba real de 2 procesos sobre Photon Cloud (`sa`)

- **Escenario ejecutado:** Anfitrión en Unity Editor Play Mode (`MainMenu` -> sala `COOPQA26`, región `sa`, `Granadero N4`) + Cliente real ejecutando la build generada `Game/Builds/LineaDeRuptura_Coop/LineaDeRuptura.exe` (`--mvp-mode=client --mvp-room=COOPQA26`, `Médico N4`).
- **Resultados comprobados:**
  - Conexión real a Photon Cloud región `sa`: `ActivePlayers = 2`, `LobbyRoom.Members = 2`, asignación exclusiva `Combatant` + `Medic`, cambio de misión sincronizado (`Mission02 -> Mission01`) y lanzamiento conjunto a `Mission01` con `IsOpen = false`.
  - Spawns limpios sin solapamiento: Host `(0.00, 0.03, -12.80)` con `2` granadas (`AssistDur = 5 s`) y Cliente `(1.20, 0.03, -12.80)` con `1` botiquín (`AssistDur = 2.5 s`).
  - **Reanimación en red probada de principio a fin:** se abatió al Cliente (`HP = 0`, `Alive = False`, `MissionDirector.Finished = False`), el Anfitrión detectó `NearbyCasualty() == client` (`1.20 m`), mantuvo `PlayerButton.Assist` intentando desplazarse lateralmente a la vez -> el Anfitrión quedó plantado en el sitio, giró automáticamente a `90.0°` mirando al caído y completó los `5 s`, devolviendo al Cliente remoto a **`Alive = True` y `HP = 35`**.
  - **Consola y logs:** `0` errores propios en Editor Console y `0` errores/excepciones en el log del cliente compilado (`CoopClientTest.log`).

## Pendiente de prueba del usuario

- Probar la build con 2–4 compañeros en equipos/redes distintas usando `Game/Builds/LineaDeRuptura_Coop.zip` (o la carpeta `Game/Builds/LineaDeRuptura_Coop/`), verificar `Mission01` y `Mission02` completos y validar la experiencia de red real entre máquinas separadas.
