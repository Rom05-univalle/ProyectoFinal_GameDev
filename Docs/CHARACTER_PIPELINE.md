# Guía y proceso estándar de creación e integración de personajes

Documento operativo permanente para crear, mejorar, riggear, hornear, integrar y validar personajes jugables en **Línea de Ruptura** (`ProyectoFinal_GameDev`, Blender `5.2.3 LTS` + Unity `6000.5.6f1`, URP `17.5.0`, Photon Fusion `2.1.3`). Reúne todas las lecciones aprendidas de `ART-UG-01..03`, `ART-GR-01..02`, `ART-RF-01` y `ART-FF-01..03` para impedir que se repitan defectos ya resueltos.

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
   - Comprobar explícitamente el mapeo de **`Chest -> Chest`** (el autoasignado de Unity suele omitirlo).
   - Remapear el material del `ModelImporter` hacia `M_<Nombre>.mat` y preservar `.meta`.

---

## 5. Integración en `Player.prefab` (cero errores clásicos)

1. **Reconstruir la variante desempaquetada al actualizar un FBX:** si un nuevo `.fbx` cambia orientación de rig o proporciones de huesos, **nunca** conservar los huesos desempaquetados anteriores en `Player.prefab`. Instanciar desde el nuevo `.fbx`, desempaquetar, transferir `WeaponSocket` y `Botiquín en mano`, reasignar `Animator.avatar`, **`Animator.runtimeAnimatorController = MannequinGameplay`** (`cullingMode = AlwaysAnimate`, `applyRootMotion = false`) y `PlayerPresentation`.
2. **Orientación de cabeza (`WeaponGrip.bindHeadYawCorrection`, Regla 17 de `AGENTS.md`):**
   - Nunca copiar este valor desde otro personaje por suposición.
   - Usar `0` si el rig entra en bind pose mirando a `+Z` (`Visual`, `Visual Rifleman`, `Visual Firefighter`).
   - Usar `180` únicamente si el rig entra mirando a `-Z` (`Visual Ugeer`, `Visual Grenadier`).
3. **Paridad de sockets en espacio de palma (`WeaponSocket` y `Botiquín en mano`):**
   - Los rigs `+Z` tienen `RightHand`/`LeftHand` rotados `180°` sobre su eje longitudinal respecto a los rigs `-Z`. Copiar `WeaponSocket` en local crudo deja las armas invertidas 180° en la mano (torciendo la muñeca al apuntar y volteando el arma al recargar o correr).
   - Transformar siempre `WeaponSocket` y `Botiquín en mano` usando equivalencia en espacio de palma (`targetPalmWorld * Inverse(refPalmWorld)`) y comprobar que en `rightPalmBasis`:
     - `Pistol` y `Rifle`: `fwd ≈ (0, 0, +1)`, `up ≈ (+1, 0, 0)`.
     - `Machete` y `Bat`: `fwd ≈ (+1, 0, 0)`, `up ≈ (0, 0, +1)`.
4. **Cero referencias nulas:** comprobar todos los campos serializados de `PlayerPresentation` (incluidos `axePrimaryGrip` y `axeSupportGrip`) y `WeaponGrip` (`rifleForegrip`, `pistolMuzzle`, `rifleMuzzle`, `pistolSupportGrip`, `rifleStock`).

---

## 6. Estándar de posturas, agachado y combate cuerpo a cuerpo

1. **Agachado táctico (`Crouch` vs `CrouchWalk`):**
   - Al agacharse quieto, usar siempre el estado **`Crouch`** (`Crouch_Idle_Loop` con una rodilla abajo y pie izquierdo adelantado), nivelando el torso superior con `WeaponGrip.BalanceTorso` y apoyando únicamente la bota delantera (`PlantFoot(AvatarIKGoal.LeftFoot)`) en `OnAnimatorIK`.
   - **Prohibido** usar mezclas espejo (`CrouchCentered`) que promedian ambas piernas en una sentadilla ancha artificial.
   - Reservar `CrouchWalk` exclusivamente cuando `motor.Velocity.sqrMagnitude > 0.3f`.
2. **Postura erguida cuerpo a cuerpo:**
   - No aplicar `SwordHold` encorvado en reposo/marcha (deforma el abdomen). Mantener la capa superior desactivada (`Layer 1 = 0`) en reposo/marcha con armas cuerpo a cuerpo y acotar la inclinación en `BalanceTorso` (`<= 9°–12°`).
3. **Armas largas a dos manos (ej. hacha de rescate):**
   - Respetar la quiralidad de `rightPalmBasis` (`+right = pulgar`) y `leftPalmBasis` (`-right = pulgar`): `Cross(shaft, inward)` en mano derecha (`inward = rotation * Vector3.left`) y `Cross(inward, shaft)` en mano izquierda (`inward = rotation * Vector3.right`), garantizando nudillos hacia afuera y palmas pegadas al mango en ambas manos, con cierre de dedos (`CurlAxeFingers`).
   - Implementar un ataque dedicado a dos manos con giro repartido entre `Spine` y `Chest`, arco amplio y pico de corte alineado a `MeleeImpactTimer`, sin reutilizar clips de una mano.
4. **Armas de fuego en recarga y sprint:**
   - Usar rutinas dedicadas (`FitRifle`, `FitPistolReload`) y porte recto al correr para que las armas nunca se descuadren de la mano cuando cede el apuntado.

---

## 7. Checklist obligatorio de validación en Unity Play Mode

Antes de declarar listo un personaje y subirlo a `main`, comprobar visualmente en Play Mode desde `MainMenu` -> `Clases` -> `Preparación` -> `Mission01`:

- [ ] Console con `0` errores de compilación y `0` excepciones (`NullReferenceException` / `UnassignedReferenceException`).
- [ ] Activación estricta de un único visual por jugador y conservación de IDs `OperatorClass` (`0..3`).
- [ ] **Cabeza al apuntar (Regla 17):** sostener `WeaponFacing = true` de forma continua con pistola y fusil, inspeccionando la cámara sobre el hombro (`nuca mirando al frente hacia la retícula`, nunca girada 90°/180°).
- [ ] **Agachado táctico:** frente, perfil y cámara del jugador quieto en `Crouch` (una rodilla abajo, pie izquierdo firme, torso nivelado, cabeza al frente) con fusil/pistola y arma cuerpo a cuerpo, más transición a `CrouchWalk`.
- [ ] **Recarga y movimiento con armas:** recarga de pistola y fusil + carrera con pistola, comprobando muñeca natural y cañón recto.
- [ ] **Cuerpo a cuerpo:** perfil erguido en reposo (sin deformación abdominal), primer plano de manos en el mango (nudillos hacia afuera, dedos cerrados) y 4 fases del ataque.
- [ ] **Botas en suelo:** primer plano de las botas esculpidas apoyadas limpiamente sin hundirse ni flotar.
- [ ] **Regresión:** breve verificación de los 4 personajes (`Granadero`, `Médico`, `Fusilero`, `Bombero`) y cooperativo en dos procesos cuando corresponda.
