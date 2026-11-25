# Prueba CHAR-POLISH-01 · Estabilización de cabeza al correr y refinamiento de Médico y Granadero

Fecha: 2026-11-25 (America/La_Paz).  
Entorno: Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`), Blender `5.2.3 LTS` (Cycles CPU).  
Evidencia: [Docs/Tests/Evidence/CHAR-POLISH-01/](Evidence/CHAR-POLISH-01/).

## 1. Alcance implementado

1. **Estabilización de cuello y cabeza en locomoción (`Game/Assets/_Project/Player/Scripts/WeaponGrip.cs`):**
   - Cachea `Neck` (`neutralNeck`) junto con `Head` (`neutralHead`) usando `bindHeadYawCorrection` (`0` en los 4 rigs `+Z`).
   - Reemplaza `FaceView` condicional por `StabilizeHead(body, aim)` ejecutado en `ApplyPose`, `ApplyAxePose` y `ApplyGrenadePose`.
   - Conserva la inclinación atlética natural del sprint (`pitch` `-10°..22°`, sin pelear contra `Sprint_Loop`), amortigua el cabeceo lateral en `Neck` (`yaw * 0.10`, `roll * 0.08`, mezcla `0.90`) y estabiliza `Head` hacia el frente (`0.96` locomoción, `0.94` agachado, `0.90` apuntado).
2. **Médico / Ugeer (`Tools/Art/ugeer_sculpt.py`, `Tools/Art/export_ugeer.py`, `M_Ugeer_Visor.mat`):**
   - Rostro femenino asiático calibrado con ojos almendrados, cejas legibles, gafas balísticas claras/ahumadas tenues (`M_Ugeer_Visor` alpha `0.16`, smoothness `0.94`, puente nasal negro en V invertida) y casco FAST oliva con montura NVG negra.
   - Melena corta en capas bajo el casco hasta la nuca baja (sin atravesar mochila) + mechones laterales suaves.
   - Tras la revisión del autor, se restauraron la polera táctica ajustada gris pizarra de manga corta (cuello redondo y dobladillo nítido) y el chaleco portaplacas coyote con parche velcro + cruz roja médica (sin bolsa inferior frontal), afinando la base del cuello (`~8.2–8.4 cm`), la cintura femenina y dando `+7–9 %` de volumen atlético a muslos y pantorrillas.
   - Perfiles de cabeza y torso suavizados con interpolación cúbica $C^1$ (`interpolate_smooth`) y anillos Z uniformes.
3. **Granadero (`Tools/Art/grenadier_sculpt.py`, `Tools/Art/export_grenadier.py`):**
   - Cráneo, pómulos, mandíbula y transición mentón-cuello reconstruidos con interpolación cúbica $C^1$ y 84 anillos uniformes (elimina cráneo plano superior y escalones horizontales de luz bajo URP).
   - Cabello corto peinado hacia atrás integrado en la malla continua de cabeza con degradado militar 360° (elimina artefactos en la frente).
   - Barba corta texturizada castaño oscuro con línea curva natural sobre mejillas y bigote conectado; orejas 3D anatómicas proyectadas fuera del cráneo (`+1.5 cm`); mayor holgura en el doblez de manga para horneado limpio.
4. **Robustez del exportador en Windows (`export_ugeer.py`, `export_grenadier.py`):**
   - Reemplazo atómico `os.replace` para mapas PNG, FBX y `.blend` finales para evitar `WinError 1224` cuando Unity mantiene archivos mapeados en memoria.

## 2. Verificación ejecutada

### A. QA Blender y roundtrip FBX (`qa_check.py --profile game`)
- **Médico / Ugeer (`Ugeer_Medic.fbx`):** `pass: true`, `body_errors: []`, `visor_errors: []`, `Ugeer_Body: 71.352` tris + `Ugeer_Visor: 1.040` tris, `52` huesos (`has_chest_bone: true`), `scale: [1, 1, 1]`, altura `1.760 m`, `unweighted_verts: 0`, `verts_over_4_influences: 0`, 6 mapas PBR `2048 × 2048` Cycles CPU.
- **Granadero (`Grenadier.fbx`):** `pass: true`, `errors: []`, `Grenadier_Body: 69.932` tris, `52` huesos (`has_chest_bone: true`), `scale: [1, 1, 1]`, altura `1.858 m`, `unweighted_verts: 0`, `verts_over_4_influences: 0`, 6 mapas PBR `2048 × 2048` Cycles CPU.

### B. Importación Unity y paridad en `Player.prefab`
- `Ugeer_Medic.fbx`: `Avatar` Humanoid válido (`51` huesos mapeados, `Chest -> Chest`), `Ugeer_Body` (`71.352` tris, `M_Ugeer_Body`) + `Ugeer_Visor` (`1.040` tris, `M_Ugeer_Visor`).
- `Grenadier.fbx`: `Avatar` Humanoid válido (`51` huesos mapeados, `Chest -> Chest`), `Grenadier_Body` (`69.932` tris, `M_Grenadier_Body`).
- `Player.prefab`: `52` huesos sincronizados en ambas variantes (`PREFAB_NULL_BONES = 0`), `MannequinGameplay` asignado, `bindHeadYawCorrection = 0`.

### C. Play Mode real en `Mission01` (sesión Fusion `GameMode.Single`, `0` errores del proyecto en Console)
- **Estabilidad de cabeza en carrera real (`5.40 m/s`, 17 combinaciones de los 4 operadores × armas en [metrics_4ops_v3.json](Evidence/CHAR-POLISH-01/metrics_4ops_v3.json) y [metrics_ugeer_v4.json](Evidence/CHAR-POLISH-01/metrics_ugeer_v4.json)):**
  - `Pistol`, `Bat`, `Machete`, `Axe` (los 4 operadores): `yawSwing` `0.95°–1.00°` (`RMS <= 0.39°`), `rollSwing` `0.23°–0.25°`, `maxNeckYaw <= 3.89°`.
  - `Rifle` (los 4 operadores): `yawSwing` `1.43°–1.44°` (`RMS <= 0.64°`), `rollSwing` `0.44°–0.45°`.
  - `CrouchWalk`: `yawSwing 0.00°`, `rollSwing 0.05°`.
  - `Aim` sostenido (`WeaponFacing = true`): `yaw -0.14°..-0.37°` (sin giro invertido `180°`).
  - `activeVisuals = 1` en todas las pruebas (34 casos en batería completa + 7 casos finales de Ugeer v4).
- **Inspección visual de capturas en iluminación URP de `Mission01`:**
  - Ugeer v4: rostro/cuello, polera gris pizarra, chaleco coyote con cruz roja, melena corta en nuca, sprint con machete, apuntado OTS con rifle, agachado, botiquín y voltereta con bate (`0.34 s` / `0.42 s`).
  - Granadero v3: rostro 3/4 sin escalón horizontal en mejillas, barba curva natural, orejas 3D visibles en 3/4/perfil/nuca, agachado, apuntado, granada (`Q`), botiquín y voltereta con machete.
  - Fusilero y Bombero: secuencia OTS de sprint con rifle y hacha sin vaivén lateral de cabeza, apuntado y voltereta con hacha.

## 3. Estado y pendientes

- **Aprobado para cerrar etapa (2026-11-25):** el autor acepta dejar cerrados los 4 modelos y la estabilización de cabeza para pasar inmediatamente a la mejora visual de escenarios y la creación de Nivel 2 (`CAMPAIGN-ENV-01`). Posibles pulidos estéticos adicionales en personajes quedan aplazados a futuro.
- **Pendiente de red (no modificado en esta tarea):** prueba cooperativa en dos clientes se repetirá al integrar el selector multimisión (`Hito C`).
