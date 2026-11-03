# Reporte de QA y evidencia visual - MVP-02C

- **ID**: MVP-02C
- **Fecha**: 2026-11-03
- **Agente**: Antigravity (Argon)
- **Entorno**: Blender 5.2.3 LTS (`run_in_blender.py` headless con Rigify activo; instancia abierta de Blender preservada sin modificar, Unity no utilizado).
- **Skills aplicadas**: `caveman`, `blender-core`, `blender-scene-setup`, `blender-sculpting`, `blender-retopology-uv`, `blender-pbr-materials`, `blender-character-rigging`, `blender-game-optimization`, `blender-export-pipelines`, `blender-asset-qa`.

## Resumen numérico de validación

| Métrica | `MVP_Player_Mannequin` | `MVP_Enemy_Mannequin` |
| --- | --- | --- |
| Objeto malla | `SM_MVP_Player_Body` | `SM_MVP_Enemy_Body` |
| Esqueleto exportado | `SK_MVP_Player` (`23` huesos: `root` + `22` deform) | `SK_MVP_Enemy` (`23` huesos: `root` + `22` deform) |
| Rig de control en `.blend` | `RIG_MVP_Player` + `META_MVP_Player` | `RIG_MVP_Enemy` + `META_MVP_Enemy` |
| Dimensiones (`X, Y, Z` m) | `1.7700 x 0.3160 x 1.8000` | `1.9500 x 0.4081 x 1.8400` |
| Vértices / Caras / Triángulos | `3,770` / `3,780` / `7,536` | `3,978` / `4,020` / `7,952` |
| N-gons / Bordes abiertos / Non-manifold | `0` / `0` / `0` | `0` / `0` / `0` |
| Islas geométricas / Piezas flotantes / Z-fighting | `1` / `0` / `0` | `1` / `0` / `0` |
| Normales invertidas / Inconsistentes | `0` / `0` | `0` / `0` |
| Punto más bajo (`ground_z`) y escala | `0.0000 m`, escala `(1.0, 1.0, 1.0)` | `0.0000 m`, escala `(1.0, 1.0, 1.0)` |
| Materiales | `1` (`M_MVP_Player_Grey`) | `1` (`M_MVP_Enemy_Grey`) |
| Mapas UV / Caras área cero / Solapamiento UV | `1` / `0` / `0.0%` | `1` / `0` / `0.0%` |
| Vértices sin peso / `> 4` influencias / No normalizados | `0` / `0` / `0` | `0` / `0` / `0` |
| Asimetría L/R muestreada (`rig_check`) | `0` | `0` |
| Mapeo Humanoid (`rig_check --profile unity`) | `15/15` obligatorios + `7` opcionales | `15/15` obligatorios + `7` opcionales |
| Reimportación FBX (`import_scene.fbx`) | `pass: true`, `0` errores, `0` advertencias | `pass: true`, `0` errores, `0` advertencias |
| Tamaño `.blend` / `.fbx` | `425.3 KB` / `678.9 KB` | `436.4 KB` / `728.2 KB` |

Nota sobre advertencia esperada en `.blend`: `rig_check` sobre el archivo fuente informa `22 deform bones have constraints - bake animation before export` porque `SK_MVP_*` sigue a `RIG_MVP_*` mediante `COPY_TRANSFORMS` para animar con controles IK/FK en Blender. En los archivos `.fbx` reimportados no existen restricciones (`0` errores y `0` advertencias).

## Errores detectados durante iteración y corregidos antes de entrega

1. **Sustracción interna en `voxel_remesh` sobre conchas solapadas en un único `bmesh`**: la primera iteración unió tubos superpuestos antes de recalcular normales por pieza, causando estrechamiento artificial en cintura, cuello y tobillos. Se corrigió construyendo cada volumen anatómico como malla cerrada independiente con verificación de volumen firmado positivo (`ensure_outward_normals`) y uniéndolos mediante booleana `MANIFOLD` (`UNION`) previa al remallado y retopología `Quadriflow`.
2. **Desplazamiento milimétrico en reposo (`ground_z = -0.0058 m` / `-0.0102 m`) y solapamiento UV (`10.78%`)**: se corrigió construyendo `SK_MVP_*` a partir de las matrices evaluadas en reposo de `RIG_MVP_*` (`ground_z = 0.0000 m` exacto) y aplicando `Smart UV Project` + empaquetado con margen (`0.0%` de solapamiento).
3. **Erosión de falanges distales del jugador y corte de `<= 4` influencias en cuello del enemigo**: se ajustó grosor palmar/voxel del jugador (`1.77 m` de envergadura conservada) y se aplicó máscara elipsoidal craneal 3D con truncado estricto a `4` influencias normalizadas (`over_4 = 0`).

## Evidencia visual generada y revisada

- `comparison_player_vs_enemy.png`: comparativa frente, perfil derecho, espalda y tres cuartos entre `MVP_Player_Mannequin` y `MVP_Enemy_Mannequin` reimportados desde FBX.
- `player_views_material.png` y `player_views_wireframe.png`: vistas frente, lado derecho, espalda y tres cuartos del jugador (sombreado mate y topología quad).
- `enemy_views_material.png` y `enemy_views_wireframe.png`: vistas frente, lado derecho, espalda y tres cuartos del enemigo (sombreado mate y topología quad).
- `player_stress_poses.png` y `enemy_stress_poses.png`: seis poses de deformación (`QA_Stress` fotogramas `1, 10, 20, 30, 40, 50`: reposo, brazos elevados, codos `130` grados, flexión de cadera/rodilla `120` grados, sentadilla profunda y torsión espinal `45` grados + giro cervical `70` grados).

## Limitaciones conocidas y trabajo pendiente

- Manos simplificadas tipo maniquí (palma, pulgar oponible y pala de cuatro dedos unificada pesada a `Hand.L`/`Hand.R`), adecuadas para grayboxing y sockets de armas en MVP, sin falanges articuladas individuales.
- En el enemigo encorvado, giros cervicales extremos (`>= 70` grados sobre eje vertical en fotograma `50` de `QA_Stress`) producen un pliegue menor bajo la barbilla por la proximidad anatómica entre mandíbula adelantada y trapecio superior; dentro de rangos normales de juego (`<= 45` grados) la deformación se mantiene limpia.
- Cero clips de locomoción/combate incluidos en este encargo (listados en `Docs/Assets/MVP_MANNEQUINS.md`).
- Importación en `Game/`, creación/validación del `Avatar` Humanoid en Unity y asignación de materiales URP quedan pendientes para Codex según reparto de `MVP-02C`.
