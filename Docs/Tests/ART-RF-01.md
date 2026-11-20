# ART-RF-01 — Producción, integración y pruebas del personaje jugable «Fusilero» (Rifleman)

Fecha: 2026-11-19
Agente: Antigravity
Revisión base: `cf86992` (`feat(granadero): integrar granadas y progresión por niveles`)
Herramientas verificadas: Blender 5.2.3 LTS (Blender MCP + CLI reproducible) y Unity 6000.5.6f1 con URP 17.5.0 y Photon Fusion 2.1.3 Build 2390 (Coplay `unityMCP` 10.3.0 en `Game@c9a511863acc5f62`)

## 1. Objetivo y decisión de plaza

Se creó e integró el tercer personaje jugable humanoide **«Fusilero»** (`Rifleman` en nombres técnicos de assets) a partir de la referencia aportada por el autor y las tres hojas de referencia en `ArtSource/Characters/Rifleman/References/` (`Rifleman_Turnaround_Ortho.jpg`, `Rifleman_Front3Q_Detail.jpg` y `Rifleman_Back3Q_Gear.jpg`), manteniendo coherencia con **Ugeer** (`ART-UG-01/02/03`) y **Granadero** (`ART-GR-01/02`, incluida la revisión de nuca de `4eeb5d5`).

### Decisión confirmada por el autor (`OperatorClass.Technician = 2`)
- `OperatorClass` conserva exactamente sus cuatro valores persistidos (`Combatant = 0`, `Medic = 1`, `Technician = 2`, `Scout = 3`).
- Se asignó la plaza `OperatorClass.Technician` (`2`) a **«Fusilero»**, actualizando la etiqueta visible de `"Técnica"` a `"Fusilero"` en `ClassProfile.Label`, `LobbyMenu.ClassNames[2]`, `ClassMenu` (`"Perfil de fuego sostenido."`) y los textos estáticos de `MainMenu.unity`.
- Se conservan intactas las claves de `PlayerPrefs`, los saldos individuales, la exclusividad de clase en `LobbyRoom` y el equipamiento inicial aprobado (pistola y machete; el fusil y el bate se recogen en el nivel por el flujo normal; no se implementaron habilidades ni mejoras nuevas de Fusilero en esta tarea).
- En `Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs` se añadió `[SerializeField] private Appearance rifleman;` y se conectó `SelectAppearance()` para activar únicamente `Visual Rifleman` cuando `motor.Operator == OperatorClass.Technician`, dejando `Visual Ugeer` en `Medic`, `Visual Grenadier` en `Combatant` y el maniquí gris `Visual` en `Scout`.

## 2. Producción en Blender 5.2.3 LTS (`Tools/Art/build_rifleman.py`)

El generador reproducible `Tools/Art/build_rifleman.py` construye `ArtSource/Characters/Rifleman/Rifleman.blend` con colecciones organizadas (`01 Referencias`, `02 Cuerpo`, `03 Equipo`, `04 Esqueleto`, `05 Revisión`, `06 Malla de juego`):
- **Anatomía y rostro:** Complexión masculina ancha y musculosa, cabeza rapada con nuca anatómica continua (sin artefactos ni collares postizos), mandíbula sólida y gafas tácticas negras envolventes ajustadas a `z = 1.744 m`.
- **Indumentaria y equipo visual:**
  - Camiseta deportiva carbón oscura con número `#12` en pecho y espalda, cuello en V nítido sobre camiseta interior blanca y mangas cortas con franjas rojo-blanco-rojo.
  - Tatuajes tribales polinesios en ambos antebrazos y reloj metálico en muñeca derecha.
  - Cinturón táctico con hebilla frontal, cuatro portacargadores frontales 5.56 mm, cuchillo de combate enfundado en cadera derecha, cadena metálica de cartera en cadera izquierda y mochila lumbar compacta en espalda baja.
  - Pantalón cargo caqui con bolsillos laterales conformados, refuerzos de rodilla y cinchas traseras integrados en sombreado/atlas (sin cajas rígidas con clipping en flexión extrema) y botas tácticas oscuras asentadas en `Z = 0.0000 m`.
- **Revisión previa al horneado (`--silhouette-only`):** Se ejecutaron tres iteraciones de revisión visual (frente, perfil, espalda, rostro, nuca y poses extremas de brazos abajo y flexión) corrigiendo mangas en hombros, altura de gafas, cuello en V, cadena lateral, rodilleras y pesos del faldón inferior antes del horneado PBR.

## 3. Comparación de altura y proporciones frente a Ugeer y Granadero

| Métrica | Ugeer (`Medic`) | Granadero (`Combatant`) | Fusilero (`Technician`) |
| --- | ---: | ---: | ---: |
| Estatura en reposo (Blender, malla exportada `Z`) | `1.7895 m` (con casco) | `1.8609 m` | `1.8568 m` |
| Dimensiones de malla exportada (`X × Y × Z`, Blender) | `1.1080 × 0.4837 × 1.7895 m` | `1.2148 × 0.4750 × 1.8609 m` | `1.2296 × 0.3811 × 1.8568 m` |
| Altura horneada en Unity Play Mode (`Idle + PistolHold`) | `1.7367 m` | `1.8017 m` | `1.8025 m` |
| Triángulos de malla de juego | — | `65728` | `39858` |

## 4. Resultados de QA en Blender y reimportación FBX

Salida real de `.agents/skills/blender-asset-qa/scripts/qa_check.py --objects Rifleman_Body --profile game`:
- `pass`: `true`, `errors`: `[]`
- `verts`: `20163`, `tris`: `39858`, `ngons`: `0`
- `boundary_edges`: `0`, `nonmanifold_edges`: `0`, `wire_edges`: `0`, `loose_verts`: `0`, `degenerate_faces`: `0`, `inconsistent_normals_edges`: `0`, `inside_out_islands`: `0`
- `zfighting`: `[]`, `floating`: `[]`, `ground_z`: `0.0`, `scale`: `[1.0, 1.0, 1.0]`, `materials`: `1` (`M_Rifleman_Body`)
- `unweighted_verts`: `0`, `verts_over_4_influences`: `0`
- `uv_maps`: `1`, `uv_oob_pct`: `0.0`, `uv_overlap_pct`: `0.0`, `uv_coverage_pct`: `36.3`
- Advertencias revisadas y aceptadas: `duplicate verts = 13` (costuras cerradas de piezas), `back_to_back = 332` pares (doble cara de mangas y solapas de bolsillo).
- Comprobación round-trip de `ArtSource/Exports/Rifleman.fbx` en Blender (`rig_check.py` presentó un fallo del script de Blender 5.2 en `bpy_prop_collection[slice]` con step, por lo que se inspeccionó el FBX importado directamente en Blender): `armature = Rifleman_Rig`, `arm_scale = [1, 1, 1]`, `bones = 52`, `has_chest = true`, `mesh = Rifleman_Body`, `tris = 39858`, `mats = ["M_Rifleman_Body"]`.
- Patrones Git LFS añadidos a `.gitattributes` para `Rifleman.blend` y ambos `Rifleman.fbx`.

## 5. Mapas PBR 2048 × 2048, material URP y Avatar Humanoid

Horneados en Cycles a `2048 × 2048` en `Game/Assets/_Project/Art/Characters/Rifleman/`:
- `T_Rifleman_Albedo.png` (`sRGB = true`), `T_Rifleman_Normal.png` (`NormalMap`), `T_Rifleman_Roughness.png`, `T_Rifleman_AO.png`, `T_Rifleman_Metallic.png`, `T_Rifleman_UnitySmoothness.png` (`R = Metallic`, `A = 1 - Roughness`, lineales).
- `M_Rifleman_Body.mat` (`Universal Render Pipeline/Lit`, `_BumpScale = 0.85`, `_Smoothness = 1.0`, `_OcclusionStrength = 0.75`).
- `Rifleman.fbx` importado como Humanoid con `avatarValid = true`, `avatarHuman = true`, `47` huesos mapeados y `Chest -> Chest` confirmado explícitamente.
- `Player.prefab` actualizado de forma persistente con `Visual Rifleman` (inactivo por defecto), `Animator` (`MannequinGameplay.controller` + `RiflemanAvatar`), `WeaponGrip` (`fitRifleToBothHands = true`, `balanceUpperBody = true`, `bindHeadYawCorrection = 0` acorde al rig en bind pose mirando a `+Z`), `WeaponSocket` (`Pistol`, `Rifle`, `Machete`, `Bat`, bocas/fogonazos) bajo `RightHand` y `Botiquín en mano` bajo `LeftHand`.

### Corrección de orientación de cabeza al apuntar (2026-11-19)
- **Defecto detectado por el autor:** Al apuntar con Fusilero, la cabeza giraba 180 grados mirando hacia la cámara.
- **Causa raíz:** `Visual Rifleman` había heredado `bindHeadYawCorrection = 180` de `Visual Grenadier`, pero `Rifleman_Rig` entra en bind pose mirando a `+Z` (`localEulerAngles = (270, 0, 0)`, `Hips = (89.9, 0, 0)`), igual que el maniquí `Visual` (`0`), a diferencia de `Ugeer_Rig` y `Grenadier_Rig` (`(90, 0, 0)`, `Hips = (270, 180, 180)`, que requieren `180`).
- **Corrección y verificación:** Se cambió `bindHeadYawCorrection` de `180` a `0` en `Visual Rifleman` dentro de `Player.prefab`. Se validó en Play Mode con `WeaponFacing = true` sostenido (pistola y fusil) y `Crouching = true`, comprobando `headFwdInMotor = (+0.167, -0.006, +0.986)` para Fusilero (mismo signo `+Z` que `Visual`: `(+0.162, -0.086, +0.983)`), regresión intacta en Ugeer y Granadero, y captura visual actualizada de cámara al hombro (`unity-camara-aim.png`) con nuca y cabeza alineadas hacia la retícula. Regla permanente añadida en `AGENTS.md` (regla 17) y `Docs/PRODUCTION_REVIEW.md`.

## 6. Comprobaciones ejecutadas en Unity (Play Mode y dos procesos)

Console en Unity cerró con `0` errores de compilación y `0` errores propios en tiempo de ejecución.

| Caso | Observado |
| --- | --- |
| UI `MainMenu`, `Clases` y `Preparación` | En Play Mode, `Clases` muestra `Fusilero · EQUIPADA` y `"Perfil de fuego sostenido."` (`ui-clases.png`); `Preparación` muestra `"Clase equipada / Fusilero"` y `"Equipo inicial · Pistola y machete"` (`ui-preparacion.png`). |
| Aparición e inventario inicial (`Mission01`) | Al entrar desde `MainMenu`, `op = Technician`, únicamente `Visual Rifleman` activo (`[Visual:False, Visual Ugeer:False, Visual Grenadier:False, Visual Rifleman:True]`), equipo inicial `Pistol (12/48)` y `Machete`, `hp = 100`, `kits = 0/1`. |
| Agarre, poses, pies y cámara | `Idle + PistolHold`: `bakedHeight = 1.8025 m`, `minY = -0.0004 m`, `rGrip = 0.1021 m`, `muzzleFwd = 0.945`. `Rifle Aim`: `rGrip = 0.1369 m`, `lSupp = 0.0494 m`, `stockDist = 0.1584 m`, `muzFwd = 1.000`. `CrouchCentered`: `minY = -0.0250 m`, `maxY = 1.3134 m` (botas sobre suelo). `Machete`: `rGrip = 0.0490 m`. `Bat`: `rGrip = 0.0589 m`. `Heal`: `hp 60 -> 100 (+45)`, `lMedkit = 0.0320 m`. `Dodge` y `Down` sin desprendimientos. Cámara normal y al apuntar dejan la retícula despejada. |
| Recogida, recarga y combate vivo | Recogida por `TryInteract` verificada para `Rifle (30/120)`, `Bat` y `Medkit (1/1)`. Recarga de fusil `30/90 -> 29/90 -> 30/89`. Contra infectados vivos en `Hold` (`enemies = 9`): disparo de pistola `ShotImpact = Body`, salud del infectado `90 -> 62` y cargador `12 -> 11`; golpe de machete `MeleeImpact = Body`, salud `62 -> 30`. |
| Regresión de clases | `Medic` activó solo `Visual Ugeer` (`unity-regresion-ugeer.png`), `Combatant` solo `Visual Grenadier` (`unity-regresion-granadero.png`) y `Scout` solo el maniquí `Visual`. |
| Cooperativo en dos procesos (`RFCOOP01`) | Build Windows `Game/Builds/RiflemanQA/Game.exe` (misma revisión, `0` errores) como cliente y Unity Editor Play Mode como anfitrión. En `Sala / RFCOOP01` (`unity-sala-coop.png`) se verificaron las dos plazas (`Tú · Fusilero`, `Jugador 2 · Granadero`) y la exclusividad (`Granadero · Ocupada`, `Fusilero · Tu clase`). Ambos entraron a `Mission01` (`ActivePlayers = 2`, `Motors = 2`): `Player:1` conservó únicamente `Visual Rifleman` y `Player:2` únicamente `Visual Grenadier` (`unity-coop-host.png`) durante combate y derrota, sin excepciones en `Player.log` del cliente. |

### Limitación registrada en cooperativo
- Debido a UIPI de Windows sobre el shell en segundo plano, no fue posible automatizar clics ni capturar la ventana gráfica del cliente independiente `Game.exe`; se verificaron la conexión real, el tráfico de red, el estado sincronizado en ambos jugadores, la ausencia de excepciones en `Player.log` y la vista en vivo del anfitrión con ambos operadores (`unity-coop-host.png`). Queda pendiente que el autor observe brevemente la ventana del cliente remoto mirando a Fusilero en movimiento y acción.

## 7. Evidencia visual (`Docs/Tests/Evidence/ART-RF-01/`)

- Blender: `blender-frente.png`, `blender-perfil.png`, `blender-espalda.png`, `blender-rostro.png`, `blender-nuca.png`, `blender-detalle.png`, `blender-brazos-abajo.png`, `blender-flexion.png`.
- Unity UI y sala: `ui-clases.png`, `ui-preparacion.png`, `unity-sala-coop.png`.
- Unity personaje, armas, estados, cámaras, regresión y cooperativo: `unity-frente.png`, `unity-perfil.png`, `unity-espalda.png`, `unity-camara-normal.png`, `unity-camara-aim.png`, `unity-pistola-aim.png`, `unity-rifle-aim.png`, `unity-machete-attack.png`, `unity-bate-swing.png`, `unity-botiquin-heal.png`, `unity-crouch.png`, `unity-dodge.png`, `unity-down.png`, `unity-regresion-ugeer.png`, `unity-regresion-granadero.png`, `unity-coop-host.png`.

## 8. Pendiente de aceptación humana y pasos para probar

1. Abre `MainMenu` en Play Mode, entra en **Clases**, selecciona **Fusilero** y comprueba nombre, descripción y etiqueta en **Preparación**.
2. Inicia **«Abrir paso»** con Fusilero y comprueba en juego real locomoción, agachado en marcha, esquiva, pistola, machete, recogida de fusil y bate, apuntado, recarga, botiquín y visibilidad de la retícula.
3. Confirma en una pasada breve que **Ugeer (Médico)** y **Granadero** mantienen sus modelos y equipo.
4. Para cerrar la observación visual desde ambos extremos en cooperativo, crea una sala en Unity Editor (o `Game.exe`), únete desde la otra instancia eligiendo Fusilero y otro operador, y observa desde la ventana del cliente remoto que Fusilero conserva apariencia y arma al moverse y disparar.
