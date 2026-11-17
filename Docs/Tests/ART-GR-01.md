# ART-GR-01 — Producción, integración y pruebas del personaje jugable «Granadero»

Fecha: 2026-11-17
Agente: Antigravity
Herramientas verificadas: Blender 5.2.3 LTS (Blender MCP + CLI reproducible) y Unity 6000.5.6f1 (Coplay MCP `http://127.0.0.1:8080/mcp`)

## 1. Objetivo y decisión de clase

Se creó e integró el segundo personaje jugable humanoide **«Granadero»** a partir de las tres hojas de referencia en `ArtSource/Characters/Grenadier/References/` (`Grenadier_Turnaround_Ortho.jpg`, `Grenadier_Front3Q_Detail.jpg` y `Grenadier_Back3Q_Gear.jpg`), manteniendo coherencia estilística con **Ugeer** (`ART-UG-01`, `ART-UG-02`, `ART-UG-03`).

### Decisión de clase (`OperatorClass.Combatant`)
- En `Game/Assets/_Project/Progression/Scripts/ClassProfile.cs`, `OperatorClass` define cuatro valores (`Combatant = 0`, `Medic = 1`, `Technician = 2`, `Scout = 3`).
- Siguiendo las reglas del encargo, **no se añadió una quinta clase ni se renumeró `OperatorClass`**: se actualizó la etiqueta visible de `OperatorClass.Combatant` (`0`) de `"Combatiente"` a `"Granadero"` en `ClassProfile.Label`, `LobbyMenu.ClassNames[0]` y los textos estáticos de `MainMenu.unity`, conservando intactas las claves de `PlayerPrefs` (`"Combatant"`), los créditos y la red de `LobbyRoom`.
- En `Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs`, se añadió el bloque serializado `[SerializeField] private Appearance grenadier;` y se conectó `SelectAppearance()` para activar `Visual Grenadier` cuando `motor.Operator == OperatorClass.Combatant`, preservando a `Ugeer` en `OperatorClass.Medic` y al maniquí gris (`Visual`) en `Technician` y `Scout`. Ambos personajes (`medic` y `grenadier`) comparten `customPose = true` (`CrouchCentered`, `MeleeUpper` y `BatSwingUpper`).

## 2. Producción en Blender 5.2.3 LTS (`Tools/Art/build_grenadier.py`)

El generador mantenido `Tools/Art/build_grenadier.py` construye `ArtSource/Characters/Grenadier/Grenadier.blend` con colecciones organizadas (`01 Referencias`, `02 Cuerpo`, `03 Equipo`, `04 Esqueleto`, `05 Revisión`, `06 Malla de juego`):
- **Anatomía y rostro masculino:** Mandíbula más ancha, cejas pobladas (`Ceja L/R` con grosor 3D), corte de pelo militar corto con volumen superior y barba corta cerrada con bigote y patillas extraídos como cáscaras sólidas conformadas directamente sobre la topología craneal/facial (`Pelo | corte militar`, `Barba | mandíbula, bigote y patillas`).
- **Indumentaria y equipo táctico 3D:**
  - Camisa militar verde oliva de manga arremangada a la altura del codo (`Camisa | torso y faldón oliva`, `Camisa | manga superior.L/R`, `Camisa | doblez manga.L/R`, cuello con solapas y bolsillos pectorales) sobre camiseta interior blanca de cuello redondo visible en la abertura en V.
  - Laringófono táctico en el cuello (`Comunicador | collar`, `transductor.L/R`) con cable hacia el PTT pectoral izquierdo.
  - Arnés táctico en H color coyote (`Arnés | tirante hombro.L/R`, `faja pectoral coyote`, hebillas) con cuchillo táctico y funda en el pecho izquierdo (`Cuchillo | funda`, `mango`, `guarda`).
  - Bandolera diagonal cruzada con **6 granadas de 40 mm** de ojiva dorada/latón y cuerpo verde oliva (`Bandolera 40mm`, `Granada 40mm 01..06`).
  - Cinturón táctico con **3 granadas de fragmentación** frontales con cuerpo, espoleta, palanca y anilla (`Granada frontal 01..03`), pistolera rígida en muslo derecho (`Funda`) y bolsas de carga laterales en ambos muslos (`Cartuchera`).
  - Pantalón cargo verde oliva, rodilleras tácticas verde oliva (`Rodillera | cazoleta`, `respaldo`, `elástico`, `remache`), guantes tácticos negros sin dedos con falanges descubiertas y botas tácticas oscuras asentadas en `Z = 0.0000 m`.
  - Mochila de asalto rectangular verde oliva en la espalda (`Mochila`) con **2 granadas M67** aseguradas con cinchas (`Granada mochila.L/R`).

## 3. Comparación de altura y proporciones frente a Ugeer

| Métrica | Ugeer (`Ugeer_Medic`) | Granadero (`Grenadier`) | Diferencia |
| --- | ---: | ---: | ---: |
| Altura de esqueleto (`Root.head` a `Head.tail`) | `1.7300 m` | `1.8442 m` | `+0.1142 m` (`+6.60 %`) |
| Estatura en reposo hasta tope de cabello (Blender) | `1.7550 m` | `1.8609 m` | `+0.1059 m` (`+6.03 %`) |
| Estatura total en reposo (Ugeer con casco vs Granadero sin casco) | `1.7895 m` | `1.8609 m` | `+0.0714 m` (`+3.99 %`) |
| Altura horneada en Unity Play Mode (`Idle + PistolHold`) | `1.7439 m` | `1.8048 m` | `+0.0609 m` (`+3.49 %`) |
| Anchura entre articulaciones de hombro (`LeftUpperArm` a `RightUpperArm`) | `0.3380 m` | `0.3971 m` | `+0.0591 m` (`+17.49 %`) |
| Dimensiones de malla exportada (`X, Y, Z` en Blender) | `1.1080 × 0.4837 × 1.7895 m` | `1.2148 × 0.4770 × 1.8609 m` | Mayor envergadura y estatura |

## 4. Resultados de QA en Blender (`qa_check.py` y validación de rig/pesos)

Salida real de `.agents/skills/blender-asset-qa/scripts/qa_check.py --objects Grenadier_Body --profile game`:
- `pass`: `true`, `errors`: `[]`
- `verts`: `33230`, `faces`: `65764`, `tris`: `65764`, `ngons`: `0`
- `boundary_edges`: `0`, `nonmanifold_edges`: `0`, `wire_edges`: `0`, `loose_verts`: `0`, `degenerate_faces`: `0`, `inconsistent_normals_edges`: `0`, `inside_out_islands`: `0`
- `zfighting`: `[]` (`0` pares coplanares), `floating`: `[]` (`0` islas flotantes), `ground_z`: `0.0`
- `scale`: `[1.0, 1.0, 1.0]`, `materials`: `1` (`M_Grenadier_Body`)
- `unweighted_verts`: `0`, `verts_over_4_influences`: `0` (máximo 3 influencias normalizadas por vértice, `unnormalized`: `0`)
- `uv_maps`: `1`, `uv_oob_pct`: `0.0`, `uv_overlap_pct`: `0.0`, `uv_coverage_pct`: `12.9`
- Huesos en `Grenadier_Rig`: `52` huesos (`51` deformantes + `Root`), con `Chest -> Chest` explícitamente mapeado en el `HumanDescription` de Unity (`47` huesos Humanoid mapeados, `isValid = true`, `isHuman = true`).

## 5. Mapas PBR 2048 × 2048 y material URP

Horneados en Cycles a `2048 × 2048` y exportados a `Game/Assets/_Project/Art/Characters/Grenadier/`:
- `T_Grenadier_Albedo.png` (`sRGB = true`)
- `T_Grenadier_Normal.png` (`NormalMap`, `sRGB = false`)
- `T_Grenadier_Roughness.png` (`sRGB = false`)
- `T_Grenadier_AO.png` (`sRGB = false`)
- `T_Grenadier_Metallic.png` (`sRGB = false`)
- `T_Grenadier_UnitySmoothness.png` (`sRGB = false`, `R = Metallic`, `A = 1 - Roughness`)
- `M_Grenadier_Body.mat` (`Universal Render Pipeline/Lit`, `_BumpScale = 0.85`, `_Smoothness = 1.0`, `_OcclusionStrength = 0.75`).

## 6. Pruebas en Unity Play Mode (`MainMenu` -> `Mission01`)

Se verificó en Play Mode:
1. **Flujo de interfaz (`MainMenu`):**
   - Pantalla `Clases` muestra `Granadero · EQUIPADA`, título `Granadero` y descripción `Perfil de primera línea.` (`Docs/Tests/Evidence/ART-GR-01/ui-clases.png`).
   - Pantalla `Preparación` (`Abrir paso`) muestra `Clase equipada / Granadero` y lanza `Mission01` (`Docs/Tests/Evidence/ART-GR-01/ui-preparacion.png`).
2. **Integración en `Player.prefab` y `Mission01`:**
   - Al iniciar `Mission01` con `Granadero`, `PlayerPresentation` activa `Visual Grenadier` (`activeSelf = true`) y mantiene `Visual Ugeer` y `Visual` desactivados.
   - Se verificaron los 5 objetos de equipamiento (`Pistol`, `Rifle`, `Machete`, `Bat`, `Botiquín en mano`) y todos los estados de `MannequinGameplay.controller` (`Idle`, `Walk`, `Run`, `Crouch`, `CrouchCentered`, `CrouchWalk`, `JumpStart`, `Jump`, `Land`, `Dodge`, `Melee`, `BatSwing`, `Down`, `PistolHold`, `Aim`, `Fire`, `Reload`, `SwordHold`, `MeleeUpper`, `BatSwingUpper`, `Heal`, `HitReaction`).
   - Métricas de agarre medidas en Play Mode:
     - `Pistol` (`Idle`/`Aim`/`Walk`): `rGrip = 0.1021 m`, `lSupp = 0.0491 m` (contacto palmar exacto con `leftPalmContact`), `muzDot = 0.955`, `minY = -0.0007 m`.
     - `Rifle` (`Aim`/`Fire`/`CrouchCentered`): `rGrip = 0.1369 m`, `lSupp = 0.0491 m` (contacto palmar exacto en guardamanos), `stockDist = 0.1826–0.1933 m`, `muzDot = 0.958`.
     - `Machete` (`SwordHold`/`MeleeUpper`): `rGrip = 0.0490 m`.
     - `Bat` (`SwordHold`/`BatSwingUpper`): `rGrip = 0.0589 m`.
     - `Botiquín en mano` (`Heal`): `lGrip = 0.0320 m`.

## 7. Evidencia visual generada (`Docs/Tests/Evidence/ART-GR-01/`)

- Blender: `blender-frente.png`, `blender-perfil.png`, `blender-espalda.png`, `blender-detalle.png`, `blender-rostro.png`, `blender-mandibula.png`, `blender-nuca.png`, `blender-piernas.png`, `blender-hombros.png`, `blender-flexion.png`.
- Unity UI y comparativa: `ui-clases.png`, `ui-preparacion.png`, `unity-frente.png`, `unity-perfil.png`, `unity-espalda.png`, `unity-comparacion-ugeer.png`, `unity-camara-normal.png`, `unity-camara-aim.png`.
- Unity armas y estados: `unity-pistola-idle.png`, `unity-pistola-aim.png`, `unity-pistola-fire.png`, `unity-pistola-reload.png`, `unity-rifle-idle.png`, `unity-rifle-aim.png`, `unity-rifle-fire.png`, `unity-rifle-reload.png`, `unity-machete-idle.png`, `unity-machete-attack.png`, `unity-bate-idle.png`, `unity-bate-swing.png`, `unity-botiquin-heal.png`, `unity-crouch.png`, `unity-dodge.png`, `unity-down.png`.

## 8. Qué queda pendiente para la siguiente sesión

1. **Verificación visual tras el reempaquetado final de `Player.prefab`:** Tras corregir las rotaciones de huesos conectados en `Grenadier.fbx`, se volvió a ejecutar `integrate_grenadier_prefab.cs` para reconstruir `Visual Grenadier` limpio desde el FBX actualizado (en la captura intermedia previa al reempaquetado de `Player.prefab`, el `SkinnedMeshRenderer` desempaquetado antiguo había quedado desincronizado en las tomas de `machete-attack`/`crouch`/`down`). Queda re-capturar esas tomas puntuales en Play Mode con el `Player.prefab` ya re-sincronizado y unificar la función espacial de pesos entre `Camisa | torso` y `Camisa | manga superior` para eliminar cualquier holgura en el deltoides al bajar el brazo.
2. **Prueba jugable humana del autor:** Recorrido jugable completo en `Mission01` con `Granadero` y prueba cooperativa con dos clientes (`Granadero` + `Médico`).
