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
| Altura horneada en Unity Play Mode (`Idle + PistolHold`) | `1.7367 m` | `1.8017 m` | `+0.0650 m` (`+3.74 %`) |
| Anchura entre articulaciones de hombro (`LeftUpperArm` a `RightUpperArm`) | `0.3380 m` | `0.3971 m` | `+0.0591 m` (`+17.49 %`) |
| Dimensiones de malla exportada (`X, Y, Z` en Blender) | `1.1080 × 0.4837 × 1.7895 m` | `1.2148 × 0.4750 × 1.8609 m` | Mayor envergadura y estatura |

## 4. Resultados de QA en Blender (`qa_check.py` y validación de rig/pesos)

Salida real de `.agents/skills/blender-asset-qa/scripts/qa_check.py --objects Grenadier_Body --profile game`:
- `pass`: `true`, `errors`: `[]`
- `verts`: `33504`, `faces`: `66308`, `tris`: `66308`, `ngons`: `0`
- `boundary_edges`: `0`, `nonmanifold_edges`: `0`, `wire_edges`: `0`, `loose_verts`: `0`, `degenerate_faces`: `0`, `inconsistent_normals_edges`: `0`, `inside_out_islands`: `0`
- `zfighting`: `[]` (`0` pares coplanares), `floating`: `[]` (`0` islas flotantes), `ground_z`: `0.0`
- `scale`: `[1.0, 1.0, 1.0]`, `materials`: `1` (`M_Grenadier_Body`)
- `unweighted_verts`: `0`, `verts_over_4_influences`: `0` (máximo 3 influencias normalizadas por vértice, `unnormalized`: `0`)
- `uv_maps`: `1`, `uv_oob_pct`: `0.0`, `uv_overlap_pct`: `0.0`, `uv_coverage_pct`: `12.0`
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

Se verificó en Play Mode multiframe real (`EditorApplication.update`, 3 ticks renderizados por postura):
1. **Flujo de interfaz (`MainMenu`):**
   - Pantalla `Clases` muestra `Granadero · EQUIPADA`, título `Granadero` y descripción `Perfil de primera línea.` (`Docs/Tests/Evidence/ART-GR-01/ui-clases.png`).
   - Pantalla `Preparación` (`Abrir paso`) muestra `Clase equipada / Granadero` y lanza `Mission01` (`Docs/Tests/Evidence/ART-GR-01/ui-preparacion.png`).
2. **Integración en `Player.prefab` y regresión (`Mission01`):**
   - `OperatorClass` conserva exactamente 4 valores (`Combatant=0, Medic=1, Technician=2, Scout=3`).
   - En `Combatant=0`, `PlayerPresentation` activa únicamente `Visual Grenadier`. En `Medic=1`, activa únicamente `Visual Ugeer` (regresión verificada). En `Technician=2`, activa únicamente el maniquí gris `Visual`.
   - Verificados los 5 objetos de equipamiento (`Pistol`, `Rifle`, `Machete`, `Bat`, `Botiquín en mano`) y la existencia y ejecución de todos los estados de `MannequinGameplay.controller` (13 estados de capa base y 9 estados de capa superior).
   - Métricas de agarre, puntería y contacto con suelo medidas en Play Mode tras estabilizar el frame:
     - `Pistol` (`Idle`/`Aim`/`Fire`/`Reload`): `rGrip = 0.1021 m`, `lSupp = 0.0491 m` (contacto palmar exacto), `muzDot = 0.955` (`1.000` al apuntar y disparar), `minY = -0.0006 m`.
     - `Rifle` (`Aim`/`Fire`/`Reload`/`CrouchCentered`): `rGrip = 0.1369 m`, `lSupp = 0.0491 m` (contacto palmar exacto en guardamanos), `stockDist = 0.1269–0.1913 m`, `muzDot = 1.000` al apuntar/disparar/agachado; en `CrouchCentered`, ambas botas apoyadas en suelo (`minY = -0.0085 m`, `maxY = 1.3347 m`).
     - `Machete` (`SwordHold`/`MeleeUpper`): `rGrip = 0.0490 m`, muñeca y antebrazo acompañan el barrido sin flotar.
     - `Bat` (`SwordHold`/`BatSwingUpper`): `rGrip = 0.0589–0.0590 m`, agarre y barrido alineados.
     - `Botiquín en mano` (`Heal`): `lGrip = 0.0320 m`, mano izquierda sostiene la caja al inclinarse.
     - `Dodge` (`maxY = 1.0695 m`) y `Down` (`maxY = 0.3458 m`): deformación completa de cuerpo entero sin desprendimientos.
     - Cámara al hombro (`unity-camara-normal.png`, `unity-camara-aim.png`): la mochila y hombros no obstruyen la retícula ni el campo de visión.

## 7. Evidencia visual generada (`Docs/Tests/Evidence/ART-GR-01/`)

- Blender: `blender-frente.png`, `blender-perfil.png`, `blender-espalda.png`, `blender-detalle.png`, `blender-rostro.png`, `blender-mandibula.png`, `blender-nuca.png`, `blender-piernas.png`, `blender-hombros.png`, `blender-flexion.png`, `blender-brazos-abajo.png`.
- Unity UI y comparativa: `ui-clases.png`, `ui-preparacion.png`, `unity-frente.png`, `unity-perfil.png`, `unity-espalda.png`, `unity-comparacion-ugeer.png`, `unity-camara-normal.png`, `unity-camara-aim.png`.
- Unity armas y estados: `unity-pistola-idle.png`, `unity-pistola-aim.png`, `unity-pistola-fire.png`, `unity-pistola-reload.png`, `unity-rifle-idle.png`, `unity-rifle-aim.png`, `unity-rifle-fire.png`, `unity-rifle-reload.png`, `unity-machete-idle.png`, `unity-machete-attack.png`, `unity-bate-idle.png`, `unity-bate-swing.png`, `unity-botiquin-heal.png`, `unity-crouch.png`, `unity-dodge.png`, `unity-down.png`.

## 8. Qué queda pendiente

1. **Prueba jugable humana del autor:** Revisión visual en juego real y recorrido completo de `Mission01` con `Granadero`.
2. **Prueba cooperativa en dos clientes:** Verificar sincronización de apariencias y combate simultáneo (`Granadero` + `Médico`) entre host y cliente.
