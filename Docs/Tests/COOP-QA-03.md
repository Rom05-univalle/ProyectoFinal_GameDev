# COOP-QA-03 — Correcciones post-playtest cooperativo (combate, decals, audio, sala persistente, Mission02 y Mission04)

Fecha: 2026-12-07
Rama / base: `main` sobre `558b70f` (con `MISSION05-01` integrado sin regresiones).

## Alcance y cambios aplicados

1. **Balance de daño, headshots sin audio exagerado y ragdoll inerte en balas (`PlayerCombat.cs`, `PlayerAudio.cs`, `EnemyAgent.cs`, `EnemyPresentation.cs`)**
   - Retirados `AudioCue.Headshot` y `AudioCue.HeadConfirm` de `PlayerAudio.PlayImpact`: la confirmación de headshot queda solo en feedback visual (`HitMarker` X roja y reacción de impacto).
   - Ajustado el balance de armas contra infectados (`90` HP):
     - Fusil: `30` cuerpo / `66` cabeza (`2.20×`) -> baja con 2 tiros a la cabeza o 1 cabeza + 1 cuerpo.
     - Pistola: `20` cuerpo / `45` cabeza (`2.25×`) -> baja exacta con 2 tiros a la cabeza (sin baja de 1 tiro).
     - Cuerpo a cuerpo: `1.65×` en cabeza.
   - Bajas por arma de fuego colapsan inertes en el sitio (`impulseSpeed = 1.15 / 1.55 m/s`, `upLift = 0f`, cedimiento suave del torso `0.25×` sin lanzar cuerpos). Bajas cuerpo a cuerpo caen de forma natural (`2.1 / 2.6 m/s`, `upLift = 0.18f`). Las explosiones de granada conservan el impulso dramático completo (`8.5–16.5 m/s`, `upLift = 3.8–8.2 m/s`).

2. **Eliminación definitiva de frases robóticas habladas (`IndustrialSoundBank.asset`, `Game/Assets/_Project/Audio/Clips/`)**
   - Eliminados los últimos 4 clips TTS hablados que restaban (`VoicePainMale4.wav`, `VoicePainFemale4.wav`, `VoiceDownMale2.wav`, `VoiceDownFemale2.wav` y sus `.meta`) y limpiadas las referencias en `IndustrialSoundBank.asset`.
   - Quedan únicamente los 8 quejidos humanos no verbales CC0 (`VoicePainMale1..3`, `VoicePainFemale1..3`, `VoiceDownMale1`, `VoiceDownFemale1`); `55/55` cues activos con `0` clips nulos.

3. **Decals de sangre y marcas de bala en espacio mundo sin efecto plano ni recortes (`ImpactMarks.cs`, `CombatImpactFx.cs`, `ImpactMarks.prefab`, `M_VFX_BloodDecal.mat`, `M_VFX_ScorchCrater.mat`)**
   - Corregida la causa raíz del efecto de "sticker de papel" que giraba con la cámara: `BloodPool` y `ScorchPool` en `ImpactMarks.prefab` pasan de `m_RenderAlignment: 0` (`View`) a `1` (`World`), ambos materiales pasan a `_Cull: 2` (una cara hacia afuera) y los quads se orientan con `Quaternion.LookRotation(-hit.normal)` a `0.008 m` de la superficie.
   - Añadida validación `HasSolidFlatSupport` (4 esquinas coplanares `Dot >= 0.94f`) y filtro `IsBlockedSurface` para rechazar barandas, vehículos, barricadas, cajas, pilares, farolas y señalética donde las manchas quedaban flotando o partidas.

4. **Sala cooperativa: roles únicos sin numeración y retorno sin cerrar sala (`LobbyRoom.cs`, `LobbyMenu.cs`, `FrontEnd.cs`, `SessionPresenter.cs`, `MissionDirector.cs`)**
   - Cambio libre de clase en sala mientras no se esté listo, sin etiquetas numéricas `(2 en equipo)`; si una clase está ocupada se muestra `"En uso"` y se bloquean `Marcar listo` (`LobbyRoom.CanSetReady`) e `Iniciar` (`LobbyRoom.HasDuplicateClasses`) hasta resolver duplicados.
   - Añadido `MissionDirector.RPC_ReturnToLobby()` y botón de anfitrión `"Volver a la sala"` que mantiene vivo el `NetworkRunner`, reabre la sala en Photon (`IsOpen = true`), conserva nombres/clases con `Ready = false` y devuelve a anfitrión y clientes a `MainMenu` / `LobbyMenu` (`FrontEnd.ResumeFromMission`).

5. **Correcciones de geometría y colisiones en `Mission04.unity`**
   - Recortado `S01_WestParapet_6` (`Z = 52.00..56.40`) eliminando el saliente hueco de `5.6 m` hacia Sector 02, ensanchados los colisionadores de parapetos al grosor visual (`0.96 m`) y añadidos `S02_LandingRailSGap_West_Col` / `East_Col`.
   - Añadidos 4 parapetos visibles de hormigón + baranda (`S03_NorthFlankParapet_W/E`, `S03_NorthAbutmentParapet_W/E`) cerrando los flancos abiertos sobre el río (`Z = 111.75` y `Z = 138.10`).
   - Expandidos `S03_LabFacade_WallW/E` y `S03_TowerPierW/E_Col` al ras exacto de los pilares visuales (eliminado el pilar atravesable junto al marco amarillo) y añadido `BoxCollider` en `LabInner_SecurityConsole`.
   - Eliminado Z-fighting de suelo en el umbral de la esclusa (`S03_NorthAbutmentDeck` recortado a `maxZ = 145.900`, `S03_AirlockFloor` en `topY = +0.0060`).
   - Reasentados `13/21` `BG_PineCluster_*` sobre la superficie de los riscos (sin pinos incrustados en roca) y rehorneado `NavMeshSurface`.

6. **Correcciones de nivel y escalera real de metro en `Mission02.unity`**
   - Sellado el hueco explotable entre `Ave_Blockade_Bus` y `Ave_Blockade_J1/J2` con bloques alineados y colisionadores `Ave_BusNookSeal_W/E`.
   - Eliminados los 15 pares de Z-fighting de losas coplanares (`Post-fix Z-fighting pairs: 0`).
   - Elevados los 15 muros de los 5 callejones de spawn a `12.0 m` y añadidos 5 puentes superiores de fachada (`Y = 4.8..12.0 m`) eliminando remates cortados y huecos de cielo.
   - Reemplazado el interior plano de `Plaza_MetroEntrance_Hero` por la escalera descendente `Metro_Stairwell_Descent`: descanso superior (`+0.14 m`), 14 peldaños con franjas amarillas antideslizantes (`M_MetroStair_Nosing.mat`), rampa caminable continua `Metro_StairRampCol` (`+0.14 -> -2.24 m`), 3 pasamanos metálicos (`M_MetroStair_Handrail.mat`), vestíbulo inferior (`-2.24 m`), muros y techo inclinado de hormigón modular continuo (`M_LabConcreteTiled`), luminarias fluorescentes (`M_MetroStair_Fluoro.mat`) y letrero `ANDÉN PRINCIPAL · LÍNEA NORTE`. Recortado `Plaza_CurbSafetyFloor_Col` (`maxZ = 100.70`) que cubría la abertura de la escalera y rehorneado `NavMeshSurface`.

## Verificación técnica ejecutada

- **Compilación y Play Mode (`Mission02` lanzado desde `MainMenu`, `0` errores propios y `0` advertencias en Console; solo 5 mensajes preexistentes `NoSubscription` de Unity AI):**
  - `ImpactMarks.prefab`: `BloodPool` y `ScorchPool` verificados con `alignment = World`, `_Cull = 2`.
  - Filtro de decals en vivo: `IsBlockedSurface(Plaza_Road_3) = False`, `IsBlockedSurface(Ave_Blockade_Bus) = True`, `HasSolidFlatSupport(road) = True`, `HasSolidFlatSupport(bus) = False`.
  - `IndustrialSoundBank.asset`: `55` cues, `0` clips nulos, `8` clips de voz exclusivamente no verbales (`VoicePainMale1..3`, `VoicePainFemale1..3`, `VoiceDownMale1`, `VoiceDownFemale1`).
  - Integración de red/sala confirmada: `LobbyRoom.CanSetReady`, `LobbyRoom.HasDuplicateClasses`, `MissionDirector.RPC_ReturnToLobby` presentes junto con los `5` niveles incluyendo `Mission05_NucleoLaboratorio`.
  - `Mission02` en Play Mode: `Ave_BusNookSeal_W/E` activos; raycast de suelo y `NavMesh` sobre `Metro_Stairwell_Descent` confirmados (`Z = 101.4 -> Metro_TopLanding y = 0.14`, `Z = 105.4 -> Metro_StairRampCol y = -1.04`, `Z = 109.5 -> Metro_BottomVestibule y = -2.24`, ruta `top -> bottom = PathComplete`).
- **Evidencia visual revisada (`Docs/Tests/Evidence/COOP-QA-03/`):**
  - [Mission02_BusNook.png](Evidence/COOP-QA-03/Mission02_BusNook.png) — hueco del autobús sellado.
  - [Mission02_AlleyCap.png](Evidence/COOP-QA-03/Mission02_AlleyCap.png) — callejones cerrados a `12 m` con puente superior.
  - [Mission02_MetroStairs_Steps.png](Evidence/COOP-QA-03/Mission02_MetroStairs_Steps.png) — 14 peldaños con franjas amarillas, 3 pasamanos, muros continuos y letrero subterráneo.
  - [Mission04_S02_ParapetFixed.png](Evidence/COOP-QA-03/Mission04_S02_ParapetFixed.png) — parapeto de Sector 02 sin saliente hueco.
  - [Mission04_S03_RiverParapets.png](Evidence/COOP-QA-03/Mission04_S03_RiverParapets.png) — barandas cerrando flancos sobre el río y pinos asentados en los riscos.
  - [Mission04_S03_AirlockFloorAndPillar.png](Evidence/COOP-QA-03/Mission04_S03_AirlockFloorAndPillar.png) — umbral de la esclusa del laboratorio sin Z-fighting y pilares sólidos.

## Pendiente para prueba jugable cooperativa (usuario + amigo)

1. Crear sala cooperativa con 2+ clientes en Photon Cloud: comprobar cambio libre de roles sin numeración, bloqueo de `Marcar listo` / `Iniciar` con clases duplicadas y retorno al lobby con `"Volver a la sala"` sin disolver la sala.
2. En combate real (`Mission02`, `Mission04`, `Mission05`): validar sensación de headshot solo visual (sin sonido fuerte), 2 headshots con pistola / 1 cabeza + 1 cuerpo con fusil, colapso inerte de infectados por bala frente a proyección por granada, ausencia de frases habladas y comportamiento de manchas de sangre/bala al rodearlas en `360°`.
3. Recorrer `Mission02` (zona del autobús sin exploit, callejones y descenso completo por la escalera del metro al final) y `Mission04` (Sector 02, puente basculante, pilares y esclusa del laboratorio) confirmando fluidez física y visual antes de generar build Windows.
