# CHAR-POLISH-01 · Estabilización de cabeza al correr y refinamiento facial/visual de Médico y Granadero

**Estado: COMPLETADO Y CERRADO PARA ESTA ETAPA (2026-11-25).**  
El autor aprobó congelar los cuatro operadores en su estado actual (con posibles pulidos menores a futuro) para desbloquear de inmediato [CAMPAIGN-ENV-01](CAMPAIGN-ENV-01.md) (mejora de Nivel 1 + creación jugable de Nivel 2). Evidencia completa y métricas de Play Mode en [Docs/Tests/CHAR-POLISH-01.md](../Tests/CHAR-POLISH-01.md).

Cumple [CHARACTER_PIPELINE.md](../CHARACTER_PIPELINE.md), [PRODUCTION_REVIEW.md](../PRODUCTION_REVIEW.md) y `AGENTS.md` Regla 17 (rig `+Z`, `bindHeadYawCorrection = 0`, pesos 360° continuos en cintura, `Chest -> Chest` en Avatar Humanoid, `qa_check.py --profile game` con `0` errores y capturas reales en Play Mode).

## Resultado cerrado el 25 de noviembre

- **Estabilización de cabeza (`WeaponGrip.cs`):** `StabilizeHead(body, aim)` amortigua yaw/roll en `Neck` y estabiliza `Head` en `ApplyPose`, `ApplyAxePose` y `ApplyGrenadePose` sin pelear contra la inclinación natural de `Sprint_Loop`. Medido en Play Mode en las 17 combinaciones de sprint (`5.40 m/s`) de los 4 operadores: `yawSwing` `0.95°–1.44°`, `rollSwing` `0.23°–0.45°`, `Aim` sostenido `-0.14°..-0.37°` (`0` giros invertidos).
- **Médico / Ugeer (`v4`):** conserva rostro y gafas balísticas claras mejorados (`M_Ugeer_Visor`), casco FAST con NVG negro, melena corta en capas bajo el casco hasta la nuca baja, cuello fino femenino, polera táctica gris pizarra de manga corta restaurada, chaleco portaplacas coyote con cruz roja médica, silueta femenina entallada y piernas ligeramente más llenas (`71.352` tris cuerpo + `1.040` visor, `0` errores QA, `51` huesos + `Chest`, `0` huesos nulos en `Player.prefab`).
- **Granadero (`v3`):** cráneo, pómulos y cuello con interpolación cúbica $C^1$ y anillos uniformes (sin escalón horizontal de luz en URP), cabello corto integrado sin artefactos en la frente, barba corta con línea curva natural sobre mejillas y orejas 3D anatómicas visibles en todos los ángulos (`69.932` tris, `0` errores QA, `51` huesos + `Chest`, `0` huesos nulos en `Player.prefab`).

---

## 1. Estabilizar cabeza al correr con arma (los 4 operadores)

- **Observación del autor:** al correr con arma equipada (detectado en `Fusilero` y `Bombero`; revisar también `Granadero` y `Médico/Ugeer`), la cabeza rebota o gira ligeramente de un lado a otro.
- **Diagnóstico confirmado en código:** en `Game/Assets/_Project/Player/Scripts/WeaponGrip.cs`:
  - `ApplyPose()` (líneas 542-543) solo ejecuta `FaceView(body, aim)` cuando `motor.Crouching || aim`.
  - `ApplyAxePose()` (líneas 357-358) solo ejecuta `FaceView(body, false)` cuando `motor.Crouching || swingPhase >= 0f`.
  - Durante locomoción normal/carrera sin apuntar (`!motor.Crouching && !aim`), `head.rotation` hereda sin amortiguación la oscilación lateral de yaw/roll del clip `Sprint_Loop` / `Run_Loop` de Quaternius.
- **Solución técnica prevista:**
  - Añadir estabilización de cabeza en `WeaponGrip.cs` durante caminata/carrera armada (`!motor.Dodging && vitals.Alive && !vitals.Healing`), mezclando suavemente `head.rotation` hacia `body.rotation * neutralHead` (peso calibrado `~0.75–0.85` en carrera, tanto en `ApplyPose()` como en `ApplyAxePose()`), respetando `bindHeadYawCorrection = 0` en los 4 rigs `+Z`.
  - Verificar que no rompa `Aim` sostenido (`WeaponFacing = true`), `Crouch`, `Dodge`/`Roll`, `Reload`, `Heal` ni ataques cuerpo a cuerpo.
- **Criterio de aceptación:** en Play Mode con los 4 operadores corriendo con Pistola, Fusil, Machete, Bate y Hacha, la cabeza mantiene mirada estable al frente sin vaivén lateral ni giro invertido (`180°`), comprobado en cámara sobre el hombro y vista frontal/lateral.

---

## 2. Médico / Ugeer — Aproximar modelo 3D al retrato actual en juego

- **Referencia autorizada (obligatoria):** usar el retrato actual del juego [operador-1.jpg](../../Game/Assets/_Project/UI/Art/Especialidades/operador-1.jpg), **NO** la lámina externa previa de `ArtSource/Characters/Ugeer/References/`.
- **Diferencias clave observadas entre `operador-1.jpg` y `ART-UG-06` actual:**
  1. **Cabello:** en `operador-1.jpg` el cabello va **recogido bajo el casco** (sin melena larga suelta cayendo sobre hombros y espalda).
  2. **Cabeza, casco y gafas:** casco táctico FAST oliva/coyote con montura NVG frontal negra, headset táctico con micrófono de varilla y barbuquejo ajustado; **gafas balísticas transparentes / ligeramente ahumadas de marco fino** (sustituyendo el visor grueso ámbar) que dejen ver con claridad ojos, cejas y puente nasal.
  3. **Rostro femenino:** facciones asiáticas naturales y sobrias fieles a `operador-1.jpg` (mandíbula suave, pómulos proporcionados, nariz y labios naturales).
  4. **Torso y vestimenta superior:** **camiseta sin mangas (tank top) gris carbón ajustada** (hombros y brazos descubiertos, reemplazando la polera de manga corta con abdomen descubierto), **chaleco portaplacas oliva/coyote** con 3 cargadores frontales, **tijeras de trauma médicas** visibles en el pecho y pouch médico inferior; mantener vendas tácticas enrolladas en ambos antebrazos.
- **Archivos implicados:** `Tools/Art/ugeer_sculpt.py`, `Tools/Art/export_ugeer.py`, `ArtSource/Characters/Ugeer/Ugeer_Medic.blend`, `Game/Assets/_Project/Art/Characters/Ugeer/`, `Player.prefab` (`Visual Ugeer`).
- **Criterio de aceptación:** `qa_check.py --profile game` con `0` errores, PBR `2048 × 2048`, `Ugeer_MedicAvatar` (`Chest -> Chest`, `maxPosDiff = 0`), reconstrucción desempaquetada en `Player.prefab` (`bindHeadYawCorrection = 0`, sockets en espacio de palma intactos) y validación visual en Play Mode + comparativa frente a `operador-1.jpg`.

---

## 3. Granadero — Mejorar escultura y acabado de cabeza y rostro

- **Referencia autorizada:** alinear cabeza y rostro con el retrato actual en juego [operador-0.jpg](../../Game/Assets/_Project/UI/Art/Especialidades/operador-0.jpg) (los rostros de Fusilero y Bombero resultan satisfactorios para el autor; el de Granadero no convence todavía).
- **Objetivos concretos de mejora en `Grenadier` (`ART-GR-03` -> `ART-GR-04`):**
  1. **Proporciones craneales y mandíbula:** mejorar estructura de frente, arco superciliar marcado, pómulos, nariz recta masculina y mandíbula cuadrada definida.
  2. **Cabello y barba:** esculpir cabello corto masculino con volumen superior peinado hacia atrás/arriba y laterales cortos (fade), más barba corta recortada y bigote integrados con textura PBR `2048 × 2048` limpia (sin aspecto borroso o pintado plano).
  3. **Expresión y lectura a cámara:** ojos, párpados, cejas y transición cuello/collarín táctico (throat mic) legibles tanto en retrato/frente como en cámara de juego.
- **Archivos implicados:** `Tools/Art/grenadier_sculpt.py`, `Tools/Art/build_grenadier.py`, `Tools/Art/export_grenadier.py`, `ArtSource/Characters/Grenadier/Grenadier.blend`, `Game/Assets/_Project/Art/Characters/Grenadier/`, `Player.prefab` (`Visual Grenadier`).
- **Criterio de aceptación:** `qa_check.py --profile game` con `0` errores, PBR `2048 × 2048`, `GrenadierAvatar` (`Chest -> Chest`, `maxPosDiff = 0`), reconstrucción desempaquetada en `Player.prefab` preservando `GR-ABILITY-01` (granada `Q`) y sockets en espacio de palma, más validación visual Play Mode con los 4 operadores.

---

## Orden de ejecución al retomar

1. **Estabilización de cabeza en `WeaponGrip.cs`** (impacta a los 4 operadores; validación rápida en Play Mode).
2. **Médico / Ugeer (`operador-1.jpg`)** en Blender 5.2.3 LTS -> QA `0` errores -> reimportación/rebuild en `Player.prefab` -> Play Mode.
3. **Granadero (cabeza/rostro `operador-0.jpg`)** en Blender 5.2.3 LTS -> QA `0` errores -> reimportación/rebuild en `Player.prefab` -> Play Mode (regresión de los 4 operadores).
4. Commit limpio y aprobación visual del autor -> retomar integración de escenarios (`CAMPAIGN-ENV-01` Hito B en `Mission01.unity`).
