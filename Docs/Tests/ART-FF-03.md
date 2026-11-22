# ART-FF-03 — Escultura PBR, integración en `Player.prefab` y corrección de animaciones/hacha de Bombero

Fecha: 2026-11-21
Agentes: Codex (escultura, botas esculpidas, horneado PBR 2048 px y base de `ApplyAxePose`) + Antigravity (cierre de integración en `Player.prefab`, corrección de swing del hacha, orientación de cabeza y validación completa en Play Mode)
Revisión base: `83be8e4` (`art(bombero): conservar escultura y evidencia previa al horneado`)
Herramientas: Blender 5.2.3 LTS + Unity 6000.5.6f1 (URP 17.5.0, Fusion 2.1.3, Coplay `unityMCP` 10.3.0)

## 1. Mejoras de arte de Codex conservadas

- Nuevo modelo esculpido en `ArtSource/Characters/Firefighter/Firefighter.blend` (`Tools/Art/build_firefighter.py`, `Tools/Art/firefighter_sculpt.py`, `Tools/Art/export_firefighter.py`) con complexión atlética fiel a `Firefighter_Turnaround.png`, pliegues reales de camiseta y pantalón, rostro esculpido y botas con suela dentada, tacón y cordones (eliminando la suela plana anterior).
- Exportado a `ArtSource/Exports/Firefighter.fbx` (con regla Git LFS en `.gitattributes`) y `Game/Assets/_Project/Art/Characters/Firefighter/Firefighter.fbx` (`43894` triángulos, `0` errores en `qa.json`, `0` vértices sin peso, `uv_overlap = 0 %`, `ground_z = 0.0`, `Firefighter_Rig` mirando a `+Z` en bind pose).
- Seis mapas PBR `2048 × 2048` horneados en Cycles CPU (`T_Firefighter_BC`, `N`, `AO`, `M`, `R`, `UnitySmoothness`) cableados en `M_Firefighter.mat` (`Universal Render Pipeline/Lit`, `_BumpScale = 0.65`, `_Smoothness = 1.0`) y remapeados en `ModelImporter` de `Firefighter.fbx`.

## 2. Defectos encontrados tras el corte de cuota y correcciones aplicadas

1. **Sin animaciones y congelamiento al llevar el hacha:**
   - **Causa:** `PlayerPresentation.cs` incorporaba `[SerializeField] private Transform axePrimaryGrip` y `axeSupportGrip`, pero `Player.prefab` no se había actualizado aún; cada frame lanzaba `UnassignedReferenceException` abortando `LateUpdate()` y bloqueando todas las transiciones del `Animator`.
   - **Solución:** Se crearon los marcadores persistentes `PrimaryGrip (0, -0.208, 0)` y `SupportGrip (0, +0.063, 0)` bajo `Rescue Axe in hand` (coordenadas exactas de `Docs/Tests/Evidence/ART-FF-03/agarre.json`) y se cablearon en `PlayerPresentation`, añadiendo además guarda contra nulos en `WeaponGrip.ApplyAxePose`.
2. **Cabeza girada 90/180 grados al apuntar y desfase de huesos:**
   - **Causa:** `Visual Firefighter` en `Player.prefab` conservaba la jerarquía desempaquetada del FBX anterior (`rot = (90,0,0)`, `hipsRot = (270.2,180,180)`, `bindHeadYawCorrection = 180`), mientras el nuevo `Firefighter.fbx` entra en `(270,0,0)` mirando a `+Z` (`hipsRot = (89.8,180,180)`), produciendo desfases de `21°–180°` en hombros, manos, pies y cabeza.
   - **Solución:** Se reconstruyó `Visual Firefighter` de forma persistente desde el nuevo `Firefighter.fbx`, conservando `WeaponSocket`, `Botiquín en mano`, `MannequinGameplay.controller`, `FirefighterAvatar` válido (`Chest` mapeado) y fijando `bindHeadYawCorrection = 0` conforme a la Regla 17 de `AGENTS.md`.
3. **Inclinación excesiva cuerpo a cuerpo, agarre izquierdo invertido y ataque a una mano del hacha (revisión posterior del autor):**
   - **Causas:** `SwordHold` en la capa superior inclinaba el torso ~40° hacia adelante deformando el abdomen al llevar armas cuerpo a cuerpo; `WeaponGrip.FitAxeHand` usaba `Vector3.Cross(shaft, inward)` para ambas manos (invirtiendo la muñeca izquierda con nudillos hacia adentro) y `ApplyAxePose` soltaba el hacha a una sola mano sobre `BatSwingUpper`.
   - **Solución:** En `PlayerPresentation.cs`, las armas cuerpo a cuerpo en reposo/marcha y el hacha completa corren sobre la capa base erguida (`fullBody` con capa superior a peso `0` salvo `HitReaction`), y `WeaponGrip.BalanceTorso` limita la inclinación también con machete y bate (`<= 9°–12°`). En `WeaponGrip.ApplyAxePose`, se corrigió la simetría de ambas manos (`rightInward = rotation * Vector3.left`, `leftInward = rotation * Vector3.right`, `Cross(inward, shaft)` en la izquierda para nudillos hacia afuera y palma hacia adentro), se añadió cierre de dedos alrededor del mango (`CurlAxeFingers`) y se reemplazó el swing por un ataque dedicado **a dos manos** en diagonal (elevación sobre hombro derecho -> corte explosivo sincronizado con `MeleeImpactTimer` -> remate abajo-izquierda -> recuperación) con giro de torso y ambas manos fijas al mango durante todo el recorrido.
   - **Evidencia añadida:** `unity-axe2h-profile.png`, `unity-axe2h-hands-closeup.png`, `unity-axe2h-windup.png`, `unity-axe2h-impact.png`, `unity-axe2h-follow.png`, `unity-axe2h-machete-profile.png`.

4. **Arco amplio y rápido del ataque de hacha + corrección de orientación de armas al recargar/moverse (revisión del autor):**
   - **Causa del giro de armas:** `WeaponSocket` y `Botiquín en mano` en `Visual Firefighter` y `Visual Rifleman` habían sido copiados en coordenadas locales crudas desde `Visual Grenadier` (rig `-Z`) hacia rigs `+Z` cuya mano derecha rota `180°` sobre su eje (`up = -0.997` en espacio de palma en lugar de `+1.000`). Al apuntar el IK torcía la muñeca 180°, y al recargar pistola o correr el arma quedaba desalineada; además `WeaponGrip.ApplyPose` devolvía temprano durante `combat.Reloading` con pistola dejando el clip genérico de fusil.
   - **Correcciones:**
     - Se calibraron `WeaponSocket` y `Botiquín en mano` en espacio de palma exacto (`fwd = (0,0,+1)`, `up = (+1,0,0)`) en `Visual Firefighter` y `Visual Rifleman` dentro de `Player.prefab` (y se registró la regla en `Docs/PRODUCTION_REVIEW.md`).
     - Se añadió `WeaponGrip.FitPistolReload` (pistola firme y ligeramente inclinada al pecho mientras la mano izquierda busca cargador en cintura y lo inserta) y porte controlado de pistola al correr.
     - Se rehizo el ritmo y recorrido del corte a dos manos en `WeaponGrip.ApplyAxePose` (sin alterar daño ni alcance): carga rápida y alta sobre hombro derecho (`+44°` repartidos entre `Spine` y `Chest`), corte diagonal explosivo sincronizado con `MeleeImpactTimer`, barrido amplio hasta cadera izquierda (`-46°`), breve detención con peso y recuperación rápida a `0.86`.
   - **Evidencia añadida:** `unity-ff-power-windup.png`, `unity-ff-power-midchop.png`, `unity-ff-power-slash.png`, `unity-ff-power-follow.png`, `unity-ff-pistol-reload.png`, `unity-ff-pistol-aim-fixed.png`, `unity-ff-rifle-reload.png`, `unity-rf-pistol-reload.png`.

5. **Agachado estático táctico con una rodilla y guía estándar de producción (`Docs/CHARACTER_PIPELINE.md`):**
   - **Causa:** `PlayerPresentation.cs` forzaba `CrouchCentered` (mezcla espejo 50/50 de `Crouch_Idle_Loop` heredada de `ART-UG-03`) en todos los personajes custom, produciendo una sentadilla simétrica ancha poco natural.
   - **Corrección:** Se restauró `Crouch` (`Crouch_Idle_Loop` táctico con una rodilla abajo) para el agachado estático en los 4 personajes manteniendo `BalanceTorso` (torso recto sin inclinación lateral) y apoyo IK solo en la bota delantera (`LeftFoot`), dejando `CrouchWalk` exclusivamente al caminar agachado. Se documentó el flujo completo en `Docs/CHARACTER_PIPELINE.md` y se enlazó desde `AGENTS.md` (Regla 17) y `Docs/PRODUCTION_REVIEW.md`.
   - **Evidencia añadida:** `unity-ff-crouch-front.png`, `unity-ff-crouch-profile.png`, `unity-ff-crouch-axe.png`, `unity-rf-crouch-front.png`, `unity-ug-crouch-front.png`.

6. **Corrección de pellizco lumbar/abdominal y tirante flotante al agacharse:**
   - **Causa:** Corte abrupto de pesos en `Z = 1.15 m` (`Hips: 0.95 -> 0.00` de golpe hacia `Spine`/`Chest`) en `Firefighter_Body`, agravado porque `WeaponGrip.BalanceTorso` aplicaba el 100 % de la corrección de torso solo sobre `Spine`.
   - **Corrección:** Se suavizaron los `4514` vértices de toda la cintura 360° (espalda, tirante y abdomen en `Z = 1.00–1.36 m`) en `Firefighter.blend` y `Firefighter_Sculpt.blend` con gradiente continuo `Hips -> Spine -> Chest` (`qa_check.py`: `pass = true`, `0` errores, `0` vértices sin peso/`>4` influencias), se reexportó `Firefighter.fbx` y se repartió `WeaponGrip.BalanceTorso` entre `Spine` (`45 %`) y `Chest` (`55 %`) con inclinación natural de agachado (`24°`).
   - **Evidencia añadida:** `unity-ff-back-crouch-axe-right.png`, `unity-ff-back-crouch-axe-left.png`, `unity-ff-back-crouch-rear3q.png`, `unity-ff-back-crouch-rifle.png`.
7. **Postura al correr sin cabeza echada hacia atrás, cintura lisa y hachazo a dos manos de gran recorrido (210°):**
   - **Causa:** `WeaponGrip.BalanceTorso` seguía activándose con `holdingMelee` al correr, tirando de `Spine`/`Chest` hacia atrás contra la inclinación natural de `Sprint_Loop`. Eso creaba una curva en S en abdomen/espalda y hacía que la compensación de cuello de `Sprint_Loop` lanzara la cabeza hacia atrás. Además, el hachazo previo tenía demasiado poca amplitud visible desde la cámara sobre el hombro y un ritmo lento.
   - **Corrección (solo animación/IK en `WeaponGrip.cs`, sin tocar daño ni alcance):**
     - `BalanceTorso` dejó de pelear con `Idle`/`Walk`/`Run` (solo actúa en `Crouch`, preservando inclinación natural `5°..34°` sin tirón lumbar, o durante golpes cuerpo a cuerpo de una mano). Al correr con cualquier arma el torso mantiene inclinación atlética natural hacia adelante y la cabeza mira recta al frente.
     - `ApplyAxePose` implementa ahora técnica real de deslizamiento de mano superior (*axe-slide grip*: mano izquierda desliza a `10.5 cm` de la derecha al iniciar el golpe y regresa al recuperar) para mantener ambos puños cerrados y pegados al mango durante un barrido rápido de 210° (`> 2.6 m` de recorrido de filo en `0.22 s`, recuperación completa a `0.66`), con carga alta sobre el hombro derecho, látigo amplio por fuera del hombro derecho, corte diagonal frontal-izquierdo y remate bajo-izquierdo totalmente legible desde la cámara de juego.
   - **Evidencia añadida:** `unity-bombero-run-axe-fixed.png`, `unity-bombero-crouch-smooth-fixed.png`, `unity-bombero-axe-cleave-1-windup.png`, `unity-bombero-axe-cleave-2-apex.png`, `unity-bombero-axe-cleave-3-slash.png`, `unity-bombero-axe-cleave-4-follow.png`, `unity-bombero-axe-cleave-side-apex.png`, `unity-bombero-axe-cleave-side-slash.png`.
8. **Hachazo invertido natural (arriba-izquierda -> abajo-derecha) con transferencia de peso corporal:**
   - **Motivo:** Alinear el arco del golpe con el agarre en guardia del Bombero (mano izquierda alta, mano derecha baja) y sumar impulso corporal real sin tocar daño ni alcance.
   - **Cambio en `WeaponGrip.ApplyAxePose`:**
     - Dirección invertida: carga limpia arriba-izquierda (sin cruce ni clipping de brazo derecho frente al pecho), látigo abierto por la izquierda, corte diagonal frente-derecha con el filo guiando el tajo y remate amplio abajo-derecha completamente visible desde la cámara sobre el hombro derecho.
     - Movimiento de cuerpo completo en `LateUpdate`: desplazamiento y torsión de cadera (`hipsShift` + `hipsYaw` `-18° -> +20°`, escalado a `0.35x` al agacharse) con contrarrotación de muslos (`-65 %`) para mantener las botas plantadas en el suelo, sumado a torsión, inclinación y balanceo lateral en `Spine`/`Chest` (`torsoYaw -46° -> +48°`, `torsoPitch -12° -> +20°`, `torsoRoll +9° -> -11°`, `~126°` de giro corporal total) y deslizamiento suave de mano izquierda (`12.5 cm`) manteniendo ambos puños cerrados sobre el mango.
   - **Evidencia añadida:** `unity-bombero-axe-lr-1-windup.png`, `unity-bombero-axe-lr-2-slash.png`, `unity-bombero-axe-lr-3-follow.png`, `unity-bombero-axe-lr-side-windup.png`, `unity-bombero-axe-lr-side-follow.png`.
9. **Guardia de hacha más pegada al cuerpo y agachado menos encorvado (`WeaponGrip.cs`):**
   - **Guardia (`ApplyAxePose`):** se acercó `readyOffset.z` (`0.31 -> 0.24`, corriendo `0.28 -> 0.23`) y se redujo la proyección frontal del mango (`readyShaft.z`: `0.34 -> 0.14`, corriendo `0.46 -> 0.27`), flexionando más el brazo izquierdo y pegando el hacha de forma natural al torso sin recortar pecho.
   - **Agachado (`BalanceTorso`):** se redujo el límite superior de inclinación en `Crouch` de `34°` a `16°` (`Clamp(pitch, 8f, 16f)`), manteniendo una inclinación táctica ligera sin encorvar demasiado ni comprimir el abdomen con hacha, pistola o fusil.
   - **Evidencia añadida:** `unity-bombero-guard-tight-side.png`, `unity-bombero-guard-tight-front.png`, `unity-bombero-crouch-axe-upright.png`, `unity-bombero-crouch-axe-leftside.png`, `unity-bombero-crouch-pistol-upright.png`.
10. **Hacha acoplada a la mano en voltereta (`Dodge`) / caída (`Down`), agarre natural de bate y machete, y auditoría integral de todas las armas:**
    - **Causa (hacha flotando en voltereta):** `Rescue Axe in hand` es un prop compartido bajo la raíz de `Player` (no hijo de `RightHand`), y `WeaponGrip.ApplyAxePose` hacía `return` temprano cuando `motor.Dodging || !vitals.Alive`, dejando el hacha suspendida en el aire a la altura del pecho mientras el personaje rodaba.
    - **Causa (bate y machete atravesando la cintura):** Al desactivar `SwordHold` en `Idle`/`Walk`/`Crouch` para evitar el encorvado, `Bat` y `Machete` quedaron con el brazo derecho colgando y la punta del bate/machete orientada hacia `-X` atravesando abdomen y cintura.
    - **Corrección (`WeaponGrip.cs`):**
      - En `ApplyAxePose`, durante `motor.Dodging` o `!vitals.Alive`, el hacha sigue la palma derecha (`right.Hand` + `rightPalmBasis`/`rightPalmContact`) con dedos cerrados alrededor del mango, acompañando toda la voltereta sin flotar ni interferir con la animación `Roll`/`Death01`.
      - Nuevo `FitOneHandMelee(body, weapon)` en `ApplyPose` (cuando no ataca ni rueda): coloca brazo derecho con codo ligeramente flexionado a la derecha del torso, llevando el **Bate** inclinado arriba-adelante-afuera (postura natural lista para golpear) y el **Machete** adelante-afuera con el filo hacia abajo, sin atravesar cuerpo ni muslos en `Idle`, `Walk`, `Run`, `Crouch` ni `CrouchWalk`; al atacar cede de inmediato a `BatSwingUpper`/`MeleeUpper`.
    - **Auditoría visual completa (5 hojas de contacto en Play Mode, 0 errores Console):**
      - `unity-bombero-audit-1-axe-dodge.png` (`Axe`: Idle, Run, Crouch, CrouchWalk, Dodge mid-roll, transición).
      - `unity-bombero-audit-2-bat.png` (`Bat`: Idle, Run, Crouch, CrouchWalk, Attack, Dodge mid-roll).
      - `unity-bombero-audit-3-machete-axecrouch.png` (`Machete`: Idle, Run, Crouch, CrouchWalk, Attack + `Axe` Crouched Attack).
      - `unity-bombero-audit-4-guns.png` (`Machete` Crouch, `Bat` Dodge, `Pistol` Aim/Run, `Rifle` Aim/CrouchWalk).
      - `unity-bombero-audit-5-reloads-dodge.png` (`Pistol` Reload, `Rifle` Reload, `Rifle` Dodge mid-roll).
11. **Transición limpia de voltereta (`Dodge`) -> guardia con hacha sin brazos hacia atrás (`WeaponGrip.cs`):**
    - **Causa:** Al expirar `motor.Dodging` mientras el clip `Roll` seguía saliendo o con el torso aún inclinado/rodando, `ApplyAxePose` reactivaba de golpe el IK a dos manos en un solo frame, tirando de ambos brazos hacia atrás de la espalda para agarrar el hacha.
    - **Corrección:** `IsRolling()` + verificación de torso erguido (`(shoulders - hips).y >= 0.24 m`) mantienen el agarre de una sola mano derecha durante todo el giro real (`Roll < 75 %`), y al ponerse de pie (`>= 75 %`) mezclan suavemente (`axeCarryBlend` en `0.16 s`) la subida del hacha desde la mano derecha hasta la guardia frontal, reconectando la mano izquierda solo cuando el hacha ya está al frente (`carryT > 0.25`).
    - **Evidencia añadida:** `unity-bombero-axe-roll-sequence.png` (6 cuadros en tiempo real: `0.12 s`, `0.26 s`, `0.40 s`, `0.50 s`, `0.58 s`, `0.72 s`).
12. **Corrección de brazos esposados atrás en la segunda mitad del clip `Roll` (hacha, bate y machete):**
    - **Causa:** Los keyframes del propio clip `Roll` (`50 %–80 %`) empujan ambos brazos detrás de la cadera/espalda al levantarse del suelo, dejando hacha, bate y machete horizontales detrás de la espalda justo al incorporarse (`t = 0.40 s`).
    - **Corrección (`WeaponGrip.cs`):** se adelantó la liberación del giro en `IsRolling()` al `46 %` de `Roll` (apenas termina la inversión y los pies tocan el suelo, con umbral de torso `>= 0.14 m`) y se añadió barrido lateral con despeje por fuera de la cadera derecha (`+body.right * 0.14 m * sin(pi * t)`), además de `RollStandupWeight()` (`46 % -> 72 %`) para adelantar también **Bate** y **Machete** por el costado derecho al pararse.
    - **Evidencia añadida:** `unity-bombero-axe-roll-clean.png`, `unity-bombero-bat-roll-clean.png` (`0.12 s`, `0.26 s`, `0.34 s`, `0.40 s`, `0.48 s`, `0.58 s`: en `0.34 s` y `0.40 s` el arma ya está al frente y nunca queda atrás de la espalda).

## 3. Verificación en Play Mode (`MainMenu` -> `Mission01`)

Console en Unity cerró con `0` errores de compilación y `0` excepciones de gameplay.

| Caso | Observado |
| --- | --- |
| Hacha en reposo y cámara (`unity-ff-axe-idle.png`, `unity-ff-axe-cam.png`) | `eq = Axe`, `isIdle = True`, `isSwordHold = True`, ambas manos sobre el mango (`rDist = 0.061 m`, `lDist = 0.060 m`), filo rojo al frente, botas esculpidas sobre suelo (`unity-ff-boots-closeup.png`). |
| Golpe de hacha `BatSwingUpper` (`unity-ff-axe-swing-1/2/3.png`) | Elevación limpia (`t = 0.21`, `axeUp = (+0.34, +0.69, +0.64)`) y corte diagonal completo (`t = 0.36`, `axeUp = (+0.01, +0.68, +0.73)`), sin torsión de muñeca ni brazo atravesando el torso. |
| Agachado con hacha y fusil (`unity-ff-axe-crouch.png`, `unity-ff-rifle-crouch.png`) | `CrouchCentered` activo, botas asentadas (`minY = 0.0000 m`, `maxY = 1.3426 m`), cabeza mirando al frente (`headFwd = (+0.035, +0.027, +0.999)` con hacha y `(+0.075, +0.055, +0.996)` con fusil). |
| Apuntado sostenido con pistola y fusil (Regla 17) | `WeaponFacing = True`: `unity-ff-pistol-cam-aim.png` (`headFwd = (+0.166, -0.002, +0.986)`) y `unity-ff-rifle-cam-aim.png` (`headFwd = (+0.240, -0.001, +0.971)`), nuca alineada al frente hacia la retícula con fogonazo visible. |
| Regresión de los 4 operadores | `Bombero` (`+0.989`), `Fusilero` (`+0.986`), `Granadero` (`-0.986`, rig 90° + corr 180) y `Ugeer` (`-0.986`, rig 90° + corr 180), todos con su orientación correcta y un único visual activo. |

## 4. Evidencia (`Docs/Tests/Evidence/ART-FF-03/`)

- Blender (Codex): `uniforme.png`, `rostro.png`, `nuca.png`, `agachado.png`, `brazos-abajo.png`, `agarre.png`, `agarre-Left.png`, `agarre-Right.png`, `qa.json`, `geometria.json`, `agarre.json`.
- Unity Play Mode: `unity-ff-axe-idle.png`, `unity-ff-axe-cam.png`, `unity-ff-axe-swing-1.png`, `unity-ff-axe-swing-2.png`, `unity-ff-axe-swing-3.png`, `unity-ff-axe-crouch.png`, `unity-ff-pistol-cam-aim.png`, `unity-ff-pistol-aim.png`, `unity-ff-rifle-cam-aim.png`, `unity-ff-rifle-aim.png`, `unity-ff-rifle-crouch.png`, `unity-ff-boots-closeup.png`.

## 5. Pendiente de aceptación humana

1. Probar en juego real con **Bombero** desde `MainMenu` -> `Clases` -> **«Abrir paso»**: locomoción, golpe de hacha contra infectados en reposo y agachado, cambio a pistola/fusil, apuntado sostenido y contacto visual de las nuevas botas.
2. Evaluar si este nuevo estándar de escultura y botas (`Firefighter_Sculpt.blend` / `firefighter_sculpt.py`) se replica a continuación en **Fusilero**, **Granadero** y **Médico (Ugeer)**.
