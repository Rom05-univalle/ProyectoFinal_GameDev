# CHAR-POLISH-01 · Estabilización de cabeza al correr y refinamiento facial/visual de Médico y Granadero

Registrado el 2026-11-24 por indicación del autor. **Bloqueo previo obligatorio:** completar y validar estas tres correcciones antes de continuar con la creación/integración de nuevos escenarios (`CAMPAIGN-ENV-01`).

Cumple obligatoriamente [CHARACTER_PIPELINE.md](../CHARACTER_PIPELINE.md), [PRODUCTION_REVIEW.md](../PRODUCTION_REVIEW.md) y `AGENTS.md` Regla 17 (rig `+Z`, `bindHeadYawCorrection = 0`, pesos 360° continuos en cintura, `Chest -> Chest` en Avatar Humanoid, reconstrucción desempaquetada en `Player.prefab`, `qa_check.py --profile game` con `0` errores y capturas reales en Play Mode).

## Avance observado el 24 de noviembre

- **Movimiento.** El cambio local de `WeaponGrip.cs` amortigua el giro lateral y la inclinación del cuello y estabiliza la orientación de la cabeza al portar armas. Afecta a la presentación compartida de los cuatro operadores. Queda comprobar el resultado al correr y apuntar con cada uno.
- **Modelos.** Hay cambios locales en las esculturas, los modelos de exportación, los scripts de arte y seis mapas de textura por personaje. Ugeer incorpora trabajo en el pelo recogido y el material del visor. Granadero incorpora trabajo en el rostro, el cabello y la barba. Para ambos, el SHA-256 del FBX en `ArtSource/Exports` coincide con el del FBX entregado en `Game/Assets`.
- **Integración.** En la revisión contra `a7a7982` estos cambios seguían sin commit. El diff local no incluía `Player.prefab`. Quedan por acreditar la reconstrucción de ambas variantes, la comprobación de avatares y sockets y la regresión visual en Play Mode. Las capturas de ART-UG-06 y ART-GR-03 corresponden a las versiones anteriores.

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
