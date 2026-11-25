# Guía y proceso estándar de creación e integración de personajes

Documento operativo permanente para crear, mejorar, riggear, hornear, integrar y validar personajes jugables en **Línea de Ruptura** (`ProyectoFinal_GameDev`, Blender `5.2.3 LTS` + Unity `6000.5.6f1`, URP `17.5.0`, Photon Fusion `2.1.3`). Reúne todas las lecciones aprendidas de `ART-UG-01..06`, `ART-GR-01..03`, `ART-RF-01..02` y `ART-FF-01..03` para impedir que se repitan defectos ya resueltos.

---

## 1. Preparación, referencias y silueta real

1. **Hojas de referencia obligatorias:** guardar en `ArtSource/Characters/<Nombre>/References/` al menos turnaround ortográfico (frente, perfil, espalda) y, si aplica, detalles 3/4 y utilería separada.
2. **Prohibido clonar complexiones:** no escalar ni recolorear el mismo cuerpo base para personajes con físicos distintos. Cada personaje debe respetar su estructura ósea, anchura de hombros, cuello, cintura, rostro y caída de ropa frente a sus láminas.
3. **Escala comparativa:** contrastar en Blender la altura y hombros frente al resto del elenco antes de hornear (`Ugeer` ~1.75–1.79 m, `Granadero`/`Fusilero`/`Bombero` ~1.84–1.86 m, pies asentados exactamente en `Z = 0.0000 m`).

---

## 2. Modelado, escultura y calzado (estándar mínimo)

1. **Separar fuente de escultura y malla de juego:** seguir el patrón de `Tools/Art/firefighter_sculpt.py` + `Tools/Art/export_firefighter.py` (`<Nombre>_Sculpt.blend` editable -> malla de juego horneada `<Nombre>.blend`).
2. **Botas y pies obligatorios (prohibidas las suelas planas):**
   - Prohibido reutilizar la suela en plancha rectangular de la plantilla original.
   - Esculpir botas reales fieles a la referencia: suela con relieve/tacos, bloque de tacón, arco/puente, puntera reforzada, caña, lengüeta, ojales/cordones y transición natural del dobladillo del pantalón.
3. **Anatomía y ropa limpia en poses extremas:**
   - Nuca y cuello anatómicos continuos (criterio `4eeb5d5`), sin solapes ni collares postizos que se desprendan al agacharse o apuntar.
   - **Perfiles faciales/cuello $C^1$ sin micro-anillos (`CHAR-POLISH-01`):** usar interpolación cúbica monótona (`interpolate_smooth` / PCHIP) y distribución uniforme de anillos Z en cabeza, rostro y cuello; nunca mezclar puntos de control exactos en `sorted(set(...))` con interpolación lineal porque genera anillos de décimas de milímetro con saltos bruscos de normal visibles como rayas horizontales bajo luz direccional URP.
   - **Respetar silueta y prendas aprobadas:** al refinar el rostro o cabello de un personaje ya aprobado, no sustituir prendas aceptadas (ej. polera táctica y chaleco) ni engrosar el cuello femenino por sobreajuste a una foto de retrato. En hombros descubiertos, calcular los pesos `Chest -> Shoulder -> UpperArm` proyectando sobre un eje lateral de hombro (`~0.94 X, -0.34 Z`) y no sobre el vector diagonal del brazo en pose A, para evitar esquinas duras al adelantar los brazos.
   - Ropa con pliegues y volumen real; equipo táctico, cinturones y tirantes con pesos coherentes al segmento que los sostiene. En toda la cintura 360° (espalda lumbar, abdomen, camiseta y tirantes, `Z ≈ 1.02–1.34 m`), aplicar un gradiente suave de 3 huesos (`Hips -> Spine -> Chest`, sin cortes bruscos `0.95 -> 0.00`) para evitar pellizcos lumbares/abdominales o tirantes flotando al agacharse; en `WeaponGrip.BalanceTorso`, repartir la corrección entre `Spine` y `Chest` en lugar de concentrarla en un solo hueso.
4. **Revisión visual previa al horneado:** generar láminas de frente, perfil, espalda, primer plano de rostro/nuca, primer plano de botas, brazos abajo y agachado profundo ANTES de pasar a UV y bake.

---

## 3. Retopología, UV, PBR Cycles 2048 px y QA en Blender

1. Aplicar `blender-core` y todas las skills locales de Blender (`.agents/skills/blender-*`) antes de cada etapa.
2. **Limpieza y presupuesto:** malla de juego de ~25k–45k triángulos, `0` n-gons, `0` caras degeneradas, `0` non-manifold, `0` normales invertidas, `0` z-fighting, `0` islas flotantes, `scale = [1, 1, 1]`, `ground_z = 0.0`. Si capas de ropa/botas quedan muy próximas, aplicar separación mínima (`separate_surface_contacts`).
3. **UV y horneado Cycles 2048 × 2048:**
   - UV limpia en `[0, 1]`, `0 %` solapamiento, mayor densidad en rostro, manos e insignias.
   - Hornear en **CPU** si OptiX devuelve albedo vacío en el equipo; generar `Albedo` (sRGB), `Normal` (OpenGL, lineal), `Roughness`, `AO`, `Metallic` y `UnitySmoothness` (`R = Metallic`, `A = 1 - Roughness`).
   - Revisar visualmente cada mapa exportado y configurar `M_<Nombre>.mat` (`Universal Render Pipeline/Lit`, `_Smoothness = 1.0`).
4. **Puerta QA obligatoria:** ejecutar `.agents/skills/blender-asset-qa/scripts/qa_check.py --objects <Body> --profile game` (`pass = true`, `errors = []`, `unweighted_verts = 0`, `verts_over_4_influences = 0`).

---

## 4. Exportación FBX unificada e importación en Unity

1. **Convención única de exportación (`+Z`):** exportar siempre con el preset `unity_skeletal` (`Armature.localEulerAngles ≈ (270, 0, 0)`, `Hips ≈ (90, 0, 0)`, mirando hacia `+Z` en bind pose). Guardar en `ArtSource/Exports/<Nombre>.fbx` y `Game/Assets/_Project/Art/Characters/<Nombre>/<Nombre>.fbx`.
2. **Git LFS:** registrar el `.blend` y ambos `.fbx` en `.gitattributes` antes de commitear.
3. **Importador Humanoid en Unity:**
   - `animationType = Human`, `avatarValid = true`, `avatarHuman = true`.
   - **Regenerar el Avatar cuando cambien huesos o proporciones de manos/dedos** (`ART-UG-04`, `ART-RF-02`): si Unity conserva el `humanDescription.skeleton` anterior en `.fbx.meta`, los dedos/muñecas quedan desfasados respecto a la nueva malla. Reiniciar a `None` -> `Human` (`CreateFromThisModel`), comprobar **`Chest -> Chest`** (el autoasignado de Unity suele omitirlo) y verificar `maxPosDiff ≈ 0` frente a los nodos del FBX.
   - Remapear el material del `ModelImporter` hacia `M_<Nombre>.mat` y preservar `.meta`.

---

## 5. Integración en `Player.prefab` (cero errores clásicos)

1. **Reconstruir la variante desempaquetada al actualizar un FBX:** si un nuevo `.fbx` cambia orientación de rig o proporciones de huesos, **nunca** conservar los huesos desempaquetados anteriores en `Player.prefab`. Instanciar desde el nuevo `.fbx`, desempaquetar, transferir `WeaponSocket` y `Botiquín en mano`, reasignar `Animator.avatar`, **`Animator.runtimeAnimatorController = MannequinGameplay`** (`cullingMode = AlwaysAnimate`, `applyRootMotion = false`) y `PlayerPresentation`.
2. **Orientación de cabeza (`WeaponGrip.bindHeadYawCorrection`, Regla 17 de `AGENTS.md`):**
   - Nunca copiar este valor desde otro personaje por suposición.
   - Usar `0` si el rig entra en bind pose mirando a `+Z` (`Visual`, `Visual Ugeer` desde `ART-UG-04`, `Visual Grenadier` desde `ART-GR-03`, `Visual Rifleman` y `Visual Firefighter`: los cuatro operadores actuales usan `+Z`).
   - Usar `180` únicamente si un rig heredado o futuro entrara mirando a `-Z` (como ocurría en `Visual Grenadier` antes de `ART-GR-03`).
3. **Paridad de sockets en espacio de palma (`WeaponSocket` y `Botiquín en mano`):**
   - Los rigs `+Z` tienen `RightHand`/`LeftHand` rotados `180°` sobre su eje longitudinal respecto a los rigs `-Z`. Copiar `WeaponSocket` en local crudo deja las armas invertidas 180° en la mano (torciendo la muñeca al apuntar y volteando el arma al recargar o correr).
   - Transformar siempre `WeaponSocket` y `Botiquín en mano` usando equivalencia en espacio de palma (`targetPalmWorld * Inverse(refPalmWorld)`) y comprobar que en `rightPalmBasis`:
     - `Pistol` y `Rifle`: `fwd ≈ (0, 0, +1)`, `up ≈ (+1, 0, 0)`.
     - `Machete` y `Bat`: `fwd ≈ (+1, 0, 0)`, `up ≈ (0, 0, +1)`.
   - Al calibrar el encaje de la pistola de una variante, ajustar el nodo del arma con la malla, la boca, el fogonazo y el apoyo de la mano izquierda bajo la misma transformación. Revisar el contacto del guante y la alineación de la boca en guardia, carrera, apuntado sostenido, disparo y recarga. El ajuste de escala y posición de Ugeer se midió para su mano. [ART-UG-05](Tests/ART-UG-05.md).
4. **Cero referencias nulas:** comprobar todos los campos serializados de `PlayerPresentation` (incluidos `axePrimaryGrip` y `axeSupportGrip`) y `WeaponGrip` (`rifleForegrip`, `pistolMuzzle`, `rifleMuzzle`, `pistolSupportGrip`, `rifleStock`).

---

## 6. Estándar de posturas, agachado, voltereta y combate cuerpo a cuerpo

1. **Agachado táctico (`Crouch` vs `CrouchWalk`):**
   - Al agacharse quieto, usar siempre el estado **`Crouch`** (`Crouch_Idle_Loop` con una rodilla abajo y pie izquierdo adelantado), nivelando el torso superior en `WeaponGrip.BalanceTorso` entre `8°` y `16°` (inclinación táctica ligera que evita encorvamiento excesivo y compresión abdominal sin verse rígido), repartiendo la corrección entre `Spine` (`45 %`) y `Chest` (`85 %` del resto) y apoyando únicamente la bota delantera (`PlantFoot(AvatarIKGoal.LeftFoot)`) en `OnAnimatorIK`.
   - **Prohibido** usar mezclas espejo (`CrouchCentered`) que promedian ambas piernas en una sentadilla ancha artificial.
   - Reservar `CrouchWalk` exclusivamente cuando `motor.Velocity.sqrMagnitude > 0.3f`.
2. **Carrera (`Run` / `Sprint_Loop`) sin cabeza hacia atrás, doblez en S ni vaivén lateral:**
   - **Prohibido** activar `BalanceTorso` al correr o caminar normal con armas cuerpo a cuerpo: tirar de `Spine`/`Chest` hacia atrás contra `Sprint_Loop` produce a la vez una curva en S en abdomen/espalda y lanza la cabeza hacia atrás (porque `Sprint_Loop` ya eleva el cuello para compensar la inclinación atlética). `BalanceTorso` solo debe actuar en `Crouch` o durante golpes cuerpo a cuerpo de una mano (`combat.MeleeRecovering`).
   - **Estabilización de cuello y cabeza (`WeaponGrip.StabilizeHead`, `CHAR-POLISH-01`):** ejecutar `StabilizeHead(body, aim)` en `ApplyPose`, `ApplyAxePose` y `ApplyGrenadePose` para amortiguar el vaivén lateral del clip de carrera (`Neck` conserva `pitch` `-10°..22°`, amortigua `yaw * 0.10` y `roll * 0.08` al `90 %`; `Head` estabilizada al frente al `96 %` en locomoción, `94 %` agachado y `90 %` al apuntar). Objetivo verificado en Play Mode: `< 1.5°` de oscilación de yaw y `< 0.5°` de roll corriendo a `5.4 m/s` con cualquier arma.
3. **Armas cuerpo a cuerpo de una mano (`Bat` y `Machete`):**
   - Desactivar `SwordHold` en reposo/marcha (`Layer 1 = 0` en `PlayerPresentation.fullBody`) para eliminar el encorvamiento del torso, pero **nunca** dejar el brazo colgando sin pose: `WeaponGrip.FitOneHandMelee` posiciona el codo derecho ligeramente flexionado a la derecha del cuerpo, llevando el **Bate** inclinado arriba-adelante-afuera (`~+59°` en `Idle`, `~+43°` en `Run`) y el **Machete** en guardia diagonal ascendente en `Visual Ugeer`, `Visual Rifleman` y `Visual Grenadier` mediante `WeaponGrip.macheteGuardLift = 45` (`~+35°..+37°` en `Idle`/`Crouch`/`CrouchWalk`, `~+30°..+31°` en `Run`, criterio `ART-UG-05`, `ART-RF-02` y `ART-GR-03`), sin atravesar cintura, abdomen ni muslos en `Idle`, `Walk`, `Run`, `Crouch` y `CrouchWalk`. Al atacar (`combat.MeleeRecovering`) o rodar (`motor.Dodging`), ceder de inmediato a `BatSwingUpper`/`MeleeUpper` y al barrido de `Roll`.
4. **Armas largas a dos manos (ej. hacha de rescate):**
   - Respetar la quiralidad de `rightPalmBasis` (`+right = pulgar`) y `leftPalmBasis` (`-right = pulgar`): `Cross(shaft, inward)` en mano derecha (`inward = rotation * Vector3.left`) y `Cross(inward, shaft)` en mano izquierda (`inward = rotation * Vector3.right`), garantizando nudillos hacia afuera y palmas pegadas al mango en ambas manos, con cierre de dedos (`CurlAxeFingers`).
   - Guardia compacta pegada al torso con codo izquierdo flexionado (`readyOffset.z ≈ 0.24`, `readyShaft.z ≈ 0.14`).
   - Ataque dedicado a dos manos alineado con la dirección natural del agarre (en el hacha, **arriba-izquierda -> abajo-derecha**), usando agarre deslizado (*axe-slide grip*: mano izquierda desliza a `12.5 cm` de la derecha para que ningún brazo se despegue en todo el arco) y transferencia de peso de cuerpo completo (`hipsShift` + `hipsYaw` con contrarrotación de muslos `-65 %` + `Spine`/`Chest` yaw/pitch/roll), escalado a `0.35x` al agacharse.
5. **Voltereta (`Dodge` / `Roll`) y caída (`Down`) sin armas flotantes ni brazos esposados atrás:**
   - Todo prop compartido no emparentado a `RightHand` (como `Rescue Axe in hand`) debe seguir explícitamente la palma derecha (`ComputeHandAxePose`) mientras el personaje rueda o cae (`!vitals.Alive`); **nunca** hacer `return` temprano dejándolo flotando en el aire.
   - Los keyframes del propio clip `Roll` (`50 %–80 %`) empujan ambos brazos detrás de la cadera/espalda al levantarse. Por ello, liberar el modo de giro al `46 %` de `Roll` (apenas termina la inversión y el torso sube `>= 0.14 m`) y barrer **Hacha**, **Bate** y **Machete** hacia adelante rodeando por fuera la cadera derecha (`+body.right * 0.12–0.14 m * sin(pi * t)`), reconectando la mano izquierda del hacha solo cuando el arma ya pasó al frente (`carryT > 0.25`).
6. **Armas de fuego en recarga y sprint:**
   - Usar rutinas dedicadas (`FitRifle`, `FitPistolReload`) y porte recto al correr para que las armas nunca se descuadren de la mano cuando cede el apuntado.

---

## 7. Registro consolidado de errores resueltos (prohibido repetir)

| Error histórico | Causa raíz real | Prevención obligatoria |
| --- | --- | --- |
| Cabeza girada 90°/180° al apuntar o agacharse | Copiar `bindHeadYawCorrection` entre rigs `+Z` y `-Z` o conservar huesos desempaquetados viejos | Comprobar bind pose real (`+Z = 0`, `-Z = 180`), reconstruir variante en `Player.prefab` y validar con `WeaponFacing = true` sostenido |
| Pistola/fusil invertidos al apuntar, recargar o correr | Copiar `WeaponSocket` en local crudo entre rig `-Z` y rig `+Z` | Transformar `WeaponSocket` y `Botiquín en mano` en espacio de palma (`fwd=(0,0,+1)`, `up=(+1,0,0)`) |
| Botas feas tipo plancha plana | Reutilizar plantilla antigua de pies | Esculpir bota completa con suela/tacos/tacón/cordones reales en `<Nombre>_Sculpt.blend` |
| Pellizco en espalda/abdomen y tirante flotando | Escalón de pesos `Hips 0.95 -> 0.00` en cintura + corrección en un solo hueso `Spine` | Gradiente suave 360° `Hips -> Spine -> Chest` en toda la cintura + reparto `Spine`/`Chest` en `BalanceTorso` |
| Sentadilla ancha antinatural al agacharse | Estado espejo `CrouchCentered` | Usar siempre `Crouch` táctico (una rodilla) + `PlantFoot(LeftFoot)` + `pitch 8°..16°` |
| Cabeza echada hacia atrás al correr | `BalanceTorso` tirando de `Spine` hacia atrás contra `Sprint_Loop` | Nunca activar `BalanceTorso` durante `Idle`/`Walk`/`Run` |
| Bate y machete atravesando cintura/abdomen | Desactivar `SwordHold` dejando el brazo derecho colgando con eje hacia `-X` | Aplicar `FitOneHandMelee` con brazo derecho flexionado y arma despejada por fuera |
| Hacha flotando en el aire durante la voltereta | `ApplyAxePose` hacía `return` temprano con `motor.Dodging` en un prop no emparentado a `RightHand` | Acoplar a palma derecha (`ComputeHandAxePose`) en `Dodge` y `Down` |
| Armas cuerpo a cuerpo "esposadas atrás" al levantarse de `Roll` | Keyframes del clip `Roll` (`50 %–80 %`) empujan los brazos detrás de la cadera al ponerse de pie | Liberar giro al `46 %` de `Roll` y barrer el arma al frente rodeando por fuera la cadera derecha |
| Mano izquierda despegada del hacha o nudillos al revés | Producto cruz invertido para palma izquierda y agarre fijo fuera de alcance en el giro | Quiralidad `Cross(inward, shaft)` en izquierda + *axe-slide grip* (`12.5 cm`) + ataque natural `arriba-izquierda -> abajo-derecha` |
| Personaje congelado sin animaciones al equipar hacha | Referencias `axePrimaryGrip`/`axeSupportGrip` sin asignar o `Animator.runtimeAnimatorController` vacío | Comprobar todas las referencias serializadas en `PlayerPresentation`/`WeaponGrip` antes de Play Mode |
| Cabeza rebotando o girando de lado a lado al correr con arma | `FaceView` solo actuaba en `Crouch`/`Aim`, dejando `Neck`/`Head` heredar el vaivén lateral de `Sprint_Loop` | Aplicar `WeaponGrip.StabilizeHead` en `ApplyPose`/`ApplyAxePose`/`ApplyGrenadePose` (amortiguar yaw/roll de `Neck` conservando `pitch` `-10°..22°`) |
| Escalón horizontal de luz en mejillas o cuello bajo URP | Interpolación lineal en `HEAD_PROFILE` + `sorted(set(...))` generando micro-anillos con salto de pendiente | Usar interpolación cúbica $C^1$ (`interpolate_smooth`) y anillos Z estrictamente uniformes |
| `WinError 1224` al hornear/exportar PNG, FBX o `.blend` con Unity abierto | `shutil.copy2`/`shutil.move` sobrescribe en sitio archivos mapeados en memoria por Unity | Escribir a archivo `.tmp` en el mismo directorio y sustituir atómicamente con `os.replace` |
| Orejas 3D casi invisibles o barba en franja horizontal plana | Base de oreja enterrada dentro del semiancho del cráneo y línea de barba constante en altura | Anclar la oreja en la pared externa del cráneo (`+1.2–1.5 cm` de proyección) y curvar la línea de mejilla bajando hacia la comisura |

---

## 8. Checklist obligatorio de validación en Unity Play Mode

Antes de declarar listo un personaje y subirlo a `main`, comprobar visualmente en Play Mode desde `MainMenu` -> `Clases` -> `Preparación` -> `Mission01` (sin generar build Windows salvo entrega o prueba de dos procesos):

- [ ] Console con `0` errores de compilación y `0` excepciones (`NullReferenceException` / `UnassignedReferenceException`).
- [ ] Activación estricta de un único visual por jugador y conservación de IDs `OperatorClass` (`0..3`).
- [ ] **Cabeza al apuntar (Regla 17):** sostener `WeaponFacing = true` de forma continua con pistola y fusil, inspeccionando la cámara sobre el hombro (`nuca mirando al frente hacia la retícula`, nunca girada 90°/180°).
- [ ] **Carrera (`Run`):** perfil lateral con cuerpo a cuerpo y armas de fuego comprobando inclinación atlética natural, cabeza recta al frente y cintura/abdomen lisos.
- [ ] **Agachado táctico (`Crouch` y `CrouchWalk`):** frente, ambos perfiles y cámara del jugador quieto en `Crouch` (una rodilla abajo, pie izquierdo firme, torso `~16°`, espalda y abdomen sin pellizcos, cabeza al frente) y caminando en `CrouchWalk`.
- [ ] **Voltereta (`Dodge`):** secuencia real (`0.12 s`, `0.26 s`, `0.34 s`, `0.40 s`, `0.48 s`, `0.58 s`) con armas cuerpo a cuerpo y de fuego comprobando que ninguna flota ni queda atrás de la espalda al incorporarse.
- [ ] **Todas las armas:** `Pistol` (reposo, carrera, apuntado, recarga), `Rifle` (reposo, carrera, apuntado, recarga, `CrouchWalk`), `Bat` y `Machete` (reposo, carrera, agachado, ataque sin atravesar cintura), arma específica de clase y `Botiquín en mano` al curarse.
- [ ] **Botas en suelo:** primer plano de las botas esculpidas apoyadas limpiamente sin hundirse ni flotar.
- [ ] **Regresión:** breve verificación de los 4 personajes (`Granadero`, `Médico`, `Fusilero`, `Bombero`).
