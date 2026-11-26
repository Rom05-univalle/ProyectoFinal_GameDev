# PRE-DEMO-POLISH-01 · Pulido jugable, balance, lluvia, continuidad Misión 1–2 y anti-exploit

**Fecha:** 2026-11-25  
**Base Git previa:** `00d3c97` (`CAMPAIGN-ENV-01` Hito D)  
**Motor:** Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`)

---

## 1. Cambios implementados, cómo se hicieron y qué aportan

| Área | Qué se cambió | Cómo se implementó | Aporte al gameplay / experiencia |
| --- | --- | --- | --- |
| **Vehículos sin exploit** | Impedir subir a techos de autos/furgonetas/buses sin bloquear disparos ni visibilidad, más respaldo en IA. | En todos los vehículos de `Mission01` (`2`) y `Mission02` (`8`) se añadió un hijo `AntiClimbVolume` (`BoxCollider` hasta `Y ≈ 3.85 m`) en **Layer 2 (`Ignore Raycast`)**: `CharacterController` choca y no puede trepar, mientras balas (`hitMask = 513`), melé, granadas, lluvia e IA ignoran Layer 2. Adicionalmente `EnemyAgent.cs` proyecta objetivos elevados al `NavMesh` cercano (`2.6 m`) y usa alcance horizontal (`1.70 m`) + vertical (`1.55 m`). | Elimina el exploit de subirse al coche para volverse intocable, conservando intacta la cobertura y la posibilidad de disparar sobre el capó. |
| **Director continuo, adaptativo y escalado coop (1–4)** | Generación continua de infectados en todas las fases, alivio breve solo tras checkpoint, ajuste por salud/estrés y escalado real de 1 a 4 jugadores sin frenar oleadas cuando el jugador ve el campo completo. | En `MissionDirector.cs`: `SpawnWave` escala cupo, ráfaga y cadencia con `totalPlayers` (`1..4`): defensa `8–12` (solo) hasta `14–18` (4 jugadores) y recorrido `4–7` (solo) hasta `10–13` (4 jugadores); `CheckpointBreatherTimer` aplica `6.5 s` de respiro tras un checkpoint; si el equipo está tocado (`<= 35` HP, promedio `<= 48` o aliado caído) reduce ~25% la presión sin vaciar el mapa. `TrySpawnEnemy` añade segunda pasada al punto válido más lejano (`12–44 m`) y respaldo entre listas de spawns si todos los ingresos primarios quedan a la vista. | Mantiene ritmo tenso y constante tanto en solitario como en cooperativo de 4 personas, sin zonas vacías por mirar al fondo del mapa. |
| **Checkpoints seguros (sin reaparecer donde moriste)** | Morir en Fase 1 reinicia en el inicio de misión (`PlayerStart`); morir en Fase 2 o 3 reaparece en el punto seguro de entrada del sector. | `MissionDirector.cs` desactiva por defecto el checkpoint temprano de Fase 1 (`useEarlyCheckpoint = false`) y `SaveTeamCheckpoint` / `ResolveCheckpointSpawn` guardan la posición sobre el ancla segura (`destination` / `yardCheckpoint`) con separación lateral en cooperativo y salud mínima restaurada de `65` HP. | Corrige la sensación de reaparecer en el lugar exacto de la muerte y evita bucles imposibles al reintentar en Normal. |
| **Munición y rol exclusivo de Fusilero** | Solo **Fusilero** lleva cajas portátiles (`G`); las **Estaciones de munición** fijas pasan a ser ilimitadas. | `PlayerCombat.InitialCrates` devuelve `0` para Granadero/Médico/Bombero y `1` (`2` en N3) para Fusilero (`OperatorClass.Technician`), con cargas de caja de campaña escaladas a `max(2, jugadores)`. `WorldPickup.TryTake` no consume usos ni destruye `AmmoSupply.Station`. `SessionPresenter.cs` oculta `G CAJAS` en HUD a clases sin cajas y muestra `Munición ilimitada` en estaciones; `ClassMenu.cs` actualiza la descripción N3 de Fusilero. | Da identidad clara al Fusilero en cooperativo y evita quedarse sin munición en partidas de 3–4 jugadores. |
| **Tiempos de defensas equilibrados** | Duraciones más parejas y mayor recorrido jugable. | `Mission01`: `60 s / 90 s / 95 s` (antes `45 / 105 / 85`, `+15 s` primera puerta y `-15 s` segunda). `Mission02`: `60 s / 80 s / 95 s` (antes `40 / 45 / 60`). Añadidos `NavMeshObstacle` dinámicos (`carving = true`) a las `3` persianas de `Mission02`. | Ritmo más equilibrado entre defensas y mayor duración total por capítulo rumbo al objetivo de 15+ minutos. |
| **Lluvia sin traspasar techos + cristal visible en tragaluz M1** | Eliminar fugas de gotas en techos, bordes de puerta y saltos, e instalar vidrio visible en la abertura del techo de la Galería de bombas de `Mission01`. | `StormRainRig.cs` y `PF_StormRain.prefab` activan `ParticleSystem.collision` en 3D contra Layer 0 con `lifetimeLoss = 1.0` (cada gota muere al impactar un techo o cristal) y validan refugio con `Raycast + SphereCast` sobre cámara y jugador (`fadeSpeed = 18`). En `Mission01` (`02_ServiceGallery`) se instalaron paneles traslúcidos `M_SkylightGlass.mat` con montantes metálicos y `BoxCollider` en Layer 0 más sellado de `Access_RoofCollider` y `Gallery_RoofCollider`; en `Mission02` se sellaron los arcos de `CornerPassage`. | Cero lluvia atravesando techos y coherencia visual inmediata en la entrada de luz de la Galería de bombas. |
| **Helipuerto abierto en inicio de `Mission01`** | Reemplazar el arranque encerrado en caseta por una plataforma exterior de aterrizaje conectada al hangar. | Se sustituyó `StartWall` (`Z = -8`) por un pórtico abierto de hangar (`7.4 × 4.2 m`) hacia un helipuerto exterior abierto al cielo (`Z = -20..-8`) con marca `H`, 4 balizas ámbar, furgoneta de servicio, barreras y muros de respaldo (`6.5 m`). `PlayerStart` y `IntroHeli.anim` / `IntroCamera.anim` quedaron alineados sobre el helipuerto; `NavMesh` reconstruido (`29/29` spawns y ruta continua `Helipad -> Gate1`). | Hace 100% comprensible dónde aterrizó y se retiró el helicóptero antes de entrar al complejo. |
| **Continuidad visual exacta `Mission01 -> Mission02`** | Misma estética de edificios y transición exacta entre la salida de Nivel 1 y el inicio de Nivel 2. | En `Mission01` se ocultaron los bloques grises antiguos de `IndustrialDistrict` (`Landscape_*`) y se rodeó todo el complejo con los edificios `CityStreets_Kit` (`City_Facade_Apartment`, `City_Facade_Shopfront`, farolas, vehículos y horizonte urbano más allá de la salida), colocando la placa `SALIDA · AVENIDA URBANA`. En `Mission02` se reemplazó el fondo trasero de `PlayerStart` por la persiana metálica industrial cerrada espejo de `Mission01` con generador, baliza, contenedor y placa `DESPACHO INDUSTRIAL · SECTOR 01`. | Ambos niveles se sienten como un único distrito urbano continuo sin saltos de estilo ni de espacio. |
| **Sistema de guardado verificado** | Comprobación de persistencia de puntos, mejoras y clase equipada. | Confirmado en `ClassProfile.cs`: guarda automáticamente por clase en `PlayerPrefs` (`PlayerPrefs.Save()`) con recibos anti-duplicado (`lastReward`) y copia de seguridad `.backup` automática ante corrupción. | Garantiza que los puntos y desbloqueos se conserven entre partidas para la prueba grupal. |

---

## 2. Validación ejecutada en Play Mode (Unity `6000.5.6f1`)

Se ejecutó una batería automatizada real en Play Mode abarcando `MainMenu -> Mission01 -> Mission02`:

1. **Persistencia (`ClassProfile`):** leídos datos persistentes reales (`Selected = Technician`, `Grenadier = 25 pts`, `Medic = 245 pts`, `Rifleman = 245 pts`, `Scout = 90 pts`).
2. **Rol de cajas portátiles (`FieldCrates`):**
   - Médico en `Mission01`: `FieldCrates = 0` (oculto en HUD).
   - Fusilero en `Mission02`: `FieldCrates = 1` (visible en HUD).
3. **Estación de munición ilimitada:** dos recargas consecutivas (`take1 = Supply`, `take2 = Supply`) mantuvieron `usesBefore = 4`, `usesAfter = 4`, `ready = True`.
4. **Anti-escalada de vehículos (`Mission02`, `Ave_Sedan_01`):** `Layer2 = True`, `PlayerClimbBlocked = True`, `BulletOverRoofBlocked = False`.
5. **Checkpoints sin reaparecer en muerte:**
   - `Mission01` caída en Fase 1 (`Z = 18`): `CkptActiveBeforePhase2 = false` -> `RPC_Retry()` reapareció en helipuerto `(0.00, 0.03, -12.80)`.
   - `Mission02` caída en Sector 2 (`X = 34`): `RPC_Retry()` reapareció en ancla segura de entrada al pasaje `(13.20, 0.16, 43.00)` con `HP = 100`.
6. **Lluvia y cristal de tragaluz:** `Rain3DCollision = True` (`collision.enabled = true`, `lifetimeLoss = 1.0`). En `Mission01`: Helipuerto `320` -> Acceso `0.0` -> Galería bajo cristal `0.0` -> Patio `320`.
7. **Tiempos y Director continuo en campo abierto:**
   - `Mission01` `Hold1 = 60.0 s`; `Mission02` `Hold1 = 60.0 s`, `ExtractionHold = 95.0 s`.
   - En Plaza del Metro mirando el campo abierto: **`12/12` infectados activos simultáneos** a **`176.6 FPS`** promedio (`60` cuadros).
8. **Console de Unity:** `0` errores y `0` advertencias propios del proyecto (solo los 5 avisos `NoSubscription` de AI Toolkit).
9. **Alcance preservado:** `0` modificaciones en personajes jugables, rigs ni `WeaponGrip.cs`; sin build Windows generada todavía.

### Evidencia visual
- Helipuerto e intro del helicóptero en `Mission01`: [M01_Polish_01_Helipad.png](Evidence/CAMPAIGN-ENV-01/M01_Polish_01_Helipad.png) · [M01_Play_Polish_01_HelipadIntro.png](Evidence/CAMPAIGN-ENV-01/M01_Play_Polish_01_HelipadIntro.png)
- Tragaluz con cristal visible y montantes en Galería de bombas: [M01_Polish_02_GalleryGlass.png](Evidence/CAMPAIGN-ENV-01/M01_Polish_02_GalleryGlass.png) · [M01_Play_Polish_02_GalleryGlass.png](Evidence/CAMPAIGN-ENV-01/M01_Play_Polish_02_GalleryGlass.png)
- Patio de `Mission01` unificado con edificios `CityStreets_Kit` y placa `SALIDA · AVENIDA URBANA`: [M01_Polish_03_YardCityStyle.png](Evidence/CAMPAIGN-ENV-01/M01_Polish_03_YardCityStyle.png) · [M01_Play_Polish_03_YardSkyline.png](Evidence/CAMPAIGN-ENV-01/M01_Play_Polish_03_YardSkyline.png)
- Inicio de `Mission02` frente a la salida industrial espejo `DESPACHO INDUSTRIAL · SECTOR 01`: [M02_Polish_01_OriginDispatch.png](Evidence/CAMPAIGN-ENV-01/M02_Polish_01_OriginDispatch.png)

---

## 3. Pendiente para tu prueba jugable previa al ejecutable

1. Jugar `Mission01` desde `MainMenu` con Médico o Granadero (confirmar helipuerto inicial, lluvia cortada al entrar al hangar, cristal visible en Galería, edificios unificados y `0` cajas portátiles `G`).
2. Jugar `Mission02` con Fusilero (confirmar persiana industrial detrás al iniciar, imposibilidad de trepar autos disparando libre sobre el capó, estación fija ilimitada, caja portátil `G`, presión continua de infectados y reaparición al inicio/checkpoint).
3. Confirmar si aprobamos estos ajustes para generar la build Windows de mañana.
