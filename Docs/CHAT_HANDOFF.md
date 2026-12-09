# Continuación en chats nuevos, métodos verificados y reparto de agentes

Actualizado el 2026-12-08. Abrir la raíz `ProyectoFinal_GameDev` en el agente y `Game/` en Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`, Cinemachine `3.1.7`) + Blender `5.2.3 LTS`. Git y el vault (`Docs/`) permiten retomar en un chat nuevo sin copiar el historial.

## 1. Estado actual en `main` (HEAD `3eae141`)

Los **5 capítulos jugables encadenados** (`Mission01`–`Mission05`), los `4` operadores (`Ugeer/Medic`, `Grenadier`, `Rifleman`, `Firefighter`) y el bloque de pulido pre-presentación están integrados y validados en Play Mode (`0` errores propios):

- `0b80a21` / `0db7dca`: núcleos de cultivo de `Mission05` remodelados en Blender (esmeralda intactos / morado cristalino rotos), `VP_Mission05` reparado (`postExposure = 0.85`), atmósfera crepuscular, azotea/helipuerto mejorados, `4` cámaras animadas en `Mission05_Intro/Outro` + rotores continuos, `22` letreros y `Prop_SafetySign` renovados.
- `36eab09`: `14` compuertas variadas por bioma con balizas blindadas en jambas (sin barras planas ni solapes sobre carteles), Z-fighting de escaleras eliminado en `Mission04`/`Mission05`, hitbox de headshot ajustada (`SlowInfected.prefab` `Head hitbox = 0.145 m`), carryover entre misiones que conserva armas/munición/vida y reinicia habilidades de clase (granadas, cajas de Fusilero, piso de botiquines del Médico).
- `20b4f01`: `100 %` de rectángulos rojos/naranjas/amarillos horneados eliminados en `9` atlas (`Tools/Art/remove_all_red_yellow_rectangles.py`); luz solar exterior en `Mission05` ocluida dinámicamente dentro de sectores cerrados (`LabSequence.cs` `camZ <= 97.5` -> rampa `97.5..109.0`).
- `2202641`: aura/reborde blanco ligero (`PickupAuraOutline.shader`, `M_PickupWhiteAura.mat`) como hijos `AuraOverlay` en los `8` meshes recogibles de `WorldPickup.prefab` (armas, botiquines y cajas de munición fijas/portátiles).
- `4dd80b7`: animación táctica en `5` fases al usar botiquín (`H` / `F` / `E`) en `WeaponGrip.ApplyHealPose` + base limpia `Idle_Loop` en Layer 1 `Heal`, `Botiquín en mano` reasentado en palma izquierda (`scale 0.76`, cruz arriba) y malla persistente `SM_Prop_BandageRoll.asset` (`Venda en mano`) en mano derecha de los `4` operadores.
- `3eae141`: corrección de moonwalk del jugador (`MoveRate < 0` al retroceder apuntando + `WeaponGrip.ApplyLocomotionAlignment` + estado `Jog`), velocidad de infectados `+8 %` (`4.10 -> 4.43 m/s`), `InfectedGameplay.controller` ampliado a `13` estados (`Shamble`, `4` carreras, `5` ataques) y `5` variantes fúngicas desnudas/delgadas (`Tools/Art/build_infected_variants.py`, `15` mapas PBR `1024 px`, `M_Infected_*` en `SlowInfected.prefab`).

## 2. Modo de trabajo acordado para el siguiente chat (Ahorro de cuota semanal)

- **Antigravity actúa SOLO como Director, Creador de Prompts para Codex y Validador** (revisión de `git diff`, Console, capturas/Play Mode y cumplimiento de `AGENTS.md`). **No realiza implementaciones largas de código, prefabs ni Blender** para conservar su límite semanal.
- **Codex ejecuta todas las implementaciones** (C#, Animator, prefabs, Blender y texturas) siguiendo los prompts acotados que Antigravity diseña con archivos exactos, restricciones, contratos y criterios de aceptación.
- **Control único del editor (`AGENTS.md` Regla 3):** nunca editar Unity o Blender en paralelo entre ambos agentes. Ciclo limpio: Antigravity redacta prompt -> Codex implementa y guarda -> autor avisa -> Antigravity valida (Console, Play Mode/capturas, diff y documentación) y aprueba commit o genera prompt de corrección puntual.

## 3. Cola priorizada tras el playtest humano del 8 de diciembre de 2026

Ejecutar en este orden exacto (mejoras incrementales, **sin rediseños desde cero**):

1. **P1 — Voltereta / Dodge (`PlayerMotor.cs`, `PlayerVitals.cs`, `MannequinGameplay.controller`, `WeaponGrip.cs`):**
   - **Problema actual:** `dodgeSpeed = 5.4f` es idéntica a `runSpeed = 5.4f` (recorre lo mismo que correr, no compensa gastar `28` de resistencia) y `dodgeDamageMultiplier` solo mitiga daño sin invulnerabilidad breve.
   - **Objetivo:** aumentar velocidad/distancia de desplazamiento de la voltereta respecto a correr (p. ej. impulso efectivo `~7.0–7.6 m/s` o curva de impulso inicial manteniendo control de colisiones sin atravesar paredes), añadir **invulnerabilidad muy breve (i-frames)** durante el núcleo de la rodada (p. ej. primeros `0.24–0.30 s` de los `0.55 s` del dodge, sincronizada por `DodgeTimer` autoritativo en `PlayerVitals.TakeDamage`), y pulir la fluidez de la animación de voltereta.
   - **Restricción crítica (Regla 17e):** prohibido reintroducir bugs previos de armas durante el giro: los props deben permanecer acoplados a la mano derecha durante la rodada y barrer limpio por el costado derecho al incorporarse (`Roll >= 46 %`), sin armas flotando, atravesando el cuerpo ni brazos trabados detrás de la espalda. Validar visualmente con `Pistol`, `Rifle`, `Bat`, `Machete` y `Axe`.

2. **P2 — Velocidad de infectados (revertir o bajar ligeramente):**
   - **Archivos:** `Game/Assets/_Project/Missions/Prefabs/SlowInfected.prefab` (`NavMeshAgent.speed`) y `Game/Assets/_Project/Missions/Scripts/EnemyAgent.cs`.
   - **Objetivo:** bajar desde `4.43 m/s` (`4.25–4.61 m/s`) de vuelta a la velocidad anterior (`4.10 m/s`) o ligeramente menor (`~3.90–4.05 m/s`), manteniendo una variación muy sutil por ID (`0.97–1.03×`) para evitar pasos robóticos sincronizados.

3. **P3 — Caminata normal del jugador (volver a la anterior conservando fin del moonwalk):**
   - **Archivos:** `Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs` (y revisar `PlayerAudio.cs`).
   - **Objetivo:** el autor prefirió la caminata normal anterior (`Walk` / `Walk_Loop`) frente al estado `Jog` (`Jog_Fwd_Loop`) añadido en `3eae141`. Volver a usar `Walk` para caminar sin sprintar, **conservando intacto** el arreglo de moonwalk (`MoveRate < 0` al retroceder apuntando en `Walk` y `CrouchWalk`, `ApplyLocomotionAlignment` en `WeaponGrip.cs` y pasos en reversa).

4. **P4 — Infectados: corregir carrera en diagonal y mejorar lectura/contraste visual del cuerpo:**
   - **Carrera en diagonal (`InfectedGameplay.controller`, `AnimationLibrary_Standard.fbx.meta`, `Infected_Common.fbx.meta`, `EnemyPresentation.cs`):** algunos infectados corren visualmente en diagonal en vez de recto hacia el jugador. Revisar `orientationOffsetY` / `loopBlendOrientation` / `keepOriginalOrientation` de `Infected_Rush_Loop`, `Sprint_Loop`, `Walk` y el estado espejo `RunRushMirror`, así como `torsoRoll` en `EnemyPresentation.cs`, asegurando que los `4` estilos de carrera avancen **rectos** en `+Z` alineados con `NavMeshAgent.desiredVelocity`.
   - **Cuerpo demasiado oscuro / uniforme / plano (`Tools/Art/build_infected_variants.py`, `T_Infected_*`, `M_Infected_*`):** en escena los infectados se ven muy negros y con torso/piernas uniformes o planos. Elevar luminosidad y contraste anatómico real (piel necrótica más clara/variada, separación nítida entre hueso/costillas/músculo ensangrentado/hongos/grime en piernas, menos negro plano en extremidades, normal map y variación de rugosidad más legibles bajo luz tenue de `Mission05`/`Mission03`/`Mission01`). Aprovechar para resolver los últimos `6`/`9` pares coplanares internos de raíz de placa en `CrownStalker` y `GauntClaw` (`5/5` `qa_check.py pass = True`) sin mover `Infected_Common_Rig` ni `Head hitbox (0.145 m)`.

5. **Backlog posterior (solo si queda margen antes de la presentación):**
   - Ampliar duración general de la campaña, alargar cinemáticas y enriquecer la narrativa/historia cuando se cierre el pulido actual.

## 4. Métodos y gotchas verificados (ahorran tokens e intentos fallidos)

- **Regla de oro de `execute_code` en `unityMCP` (Coplay 10.3.0):**
  - El código corre dentro del cuerpo de un método CodeDom C# 6: **no usar `using` arriba**, calificar namespaces completos (`UnityEngine.`, `UnityEditor.`, `UnityEditor.Animations.AnimatorController`).
  - Nunca usar `??` sobre `GetComponent<T>()` (Unity devuelve fake-null); usar `if (c == null) c = ...`.
  - En Unity `6000.5.6f1`, usar `FindObjectsByType<T>(FindObjectsInactive.Include)` sin `FindObjectsSortMode` para evitar `CS0618`.
- **Arranque de misión en Play Mode por MCP:**
  - `MissionLaunch.ResetLaunchState()` limpia `MissionLaunch.Pending` al entrar en Play Mode. Entrar primero en Play Mode en `MainMenu.unity`, después asignar `MissionLaunch.Pending = new MissionLaunch.Request(Fusion.GameMode.Single, "qa", false, 1, OperatorClass.Medic, (MissionId)4)` y llamar `SceneManager.LoadScene(...)`.
- **Capturas con `SkinnedMeshRenderer` en Play Mode:**
  - Llamar `cam.Render()` sincrónicamente en el mismo tick tras modificar huesos muestra matrices de skinning viejas. Capturar siempre desde `EditorApplication.update` después de varios frames reales con la acción viva en `LateUpdate`.
- **Pipeline Blender `5.2.3 LTS` (`AGENTS.md` Regla 14):**
  - Ejecutar siempre mediante `python .agents/skills/blender-core/scripts/run_in_blender.py --blend <ruta.blend> <script.py>`.
  - Nunca entrar a Sculpt Mode en headless (`-b`). Para cuerpos desnudos sobre rigs existentes, usar `Voxel Remesh` + `DATA_TRANSFER` (`POLYINTERP_NEAREST`) preservando `<= 4` influencias normalizadas.
  - Pasar siempre `qa_check.py --profile game` y revisar visualmente un render Cycles antes de importar a Unity.
- **Limpieza Git antes de commit:**
  - Unity suele tocar `M_VFX_MuzzleCrown.mat` y `M_VFX_MuzzleSpear.mat` en Play Mode; revertirlos con `git checkout -- ...` si no forman parte de la tarea.

## 5. Prompt listo para iniciar el nuevo chat de Antigravity (Director + Validador para Codex)

```text
Retoma ProyectoFinal_GameDev en modo DIRECTOR / CREADOR DE PROMPTS PARA CODEX + VALIDADOR (NO hagas implementaciones largas de código, prefabs ni Blender tú mismo salvo revisiones, diagnósticos breves, validaciones Play Mode/Console/capturas y cierres documentales).

Lee primero:
- AGENTS.md (Reglas 1–17; responder en estilo Caveman en español, cero emojis, enlaces file:/// clicables)
- Docs/STATE.md
- Docs/CHAT_HANDOFF.md
- Docs/Tests/COOP-QA-04.md

Comprueba `git status --short`, `git log -n 5 --oneline` y conexión de `unityMCP`.

Objetivo de esta sesión (cola priorizada del playtest del 8 de diciembre de 2026):
1. [PRIMERO] Mejorar la voltereta/dodge: recorrer claramente más distancia/velocidad que corriendo, añadir invulnerabilidad muy breve (i-frames) durante el núcleo de la rodada y pulir la animación sin reintroducir bugs de armas (nada flotando, atravesando el cuerpo ni brazos trabados atrás; mejora incremental, no rediseño desde cero).
2. Bajar la velocidad de los infectados de vuelta a la anterior (`4.10 m/s`) o un poco menos.
3. Revertir la caminata normal del jugador (sin sprint) a la anterior (`Walk_Loop`), conservando el arreglo de moonwalk y alineación de strafe/retroceso.
4. Corregir los infectados que corren demasiado en diagonal (deben correr recto hacia el jugador) y mejorar sus modelos/texturas para que no se vean tan negros ni con el cuerpo uniforme/plano (manteniendo 5 variantes, rig y Head hitbox 0.145 m intactos).

Tu flujo conmigo en este chat:
- Para cada punto (empezando ahora mismo por el punto 1: voltereta/dodge), inspecciona brevemente los archivos exactos implicados si hace falta y entrégame UN prompt claro, autocontenido y quirúrgico listo para copiar y pegar en Codex (con archivos exactos, cambios concretos, restricciones de Regla 17 y criterios de aceptación).
- Cuando Codex termine y yo te avise, valida en Unity (compilación, Console, Play Mode, capturas visuales y `git diff`), indícame si aprueba o si hace falta un ajuste puntual para Codex, y cierra documentación/commit cuando corresponda.

Empieza ahora verificando estado del repo y entregándome el primer prompt para Codex sobre la voltereta/dodge.
```
