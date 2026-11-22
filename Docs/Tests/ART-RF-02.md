# ART-RF-02 · Escultura, PBR 2048 px, rig +Z e integración de Fusilero

Fecha: 2026-11-22, America/La_Paz. Blender 5.2.3 LTS (Cycles CPU en modo headless), Unity 6000.5.6f1, URP 17.5.0 y Photon Fusion 2.1.3. Revisión de partida de Fase 2: `be38c5a` (tras integración de Médico `ART-UG-04`/`ART-UG-05`).

## 1. Escultura, anatomía y PBR (Fase 1)

- Complexión robusta fiel a las tres láminas de referencia (`Rifleman_Turnaround_Ortho.jpg`, `Rifleman_Front3Q_Detail.jpg` y `Rifleman_Back3Q_Gear.jpg`), altura `1,862 m` con suelas apoyadas exactamente en `Z = 0,0000 m`.
- Cabeza calva con mandíbula firme, orejas esculpidas, proyección limpia de retrato con sombra de barba y gafas tácticas negras envolventes ajustadas sobre puente nasal y sienes.
- Uniforme y equipo: camiseta deportiva grafito/negra desgastada con cuello en V sobre camiseta interior blanca, dorsal `12` blanco con borde rojo envejecido en pecho, espalda y hombros, franjas rojas/grises en mangas, tatuajes tribales polinesios de manga completa en ambos brazos, reloj metálico en muñeca izquierda, cinturón táctico oliva con hebilla frontal, 2+2 portacargadores con cargadores 5.56 acanalados, cuchillo en funda a la derecha, cadena metálica en cadera izquierda, pantalón cargo caqui con bolsillos laterales y rodilleras oliva con doble correa trasera, y riñonera lumbar táctica con correas diagonales pegadas a la espalda.
- Botas militares de caña alta esculpidas (`Tools/Art/rifleman_boot.py`): suela gruesa con tacos en relieve, bloque de tacón, arco, puntera reforzada, talonera, lengüeta, 7 pares de ojales y cordones cruzados reales con caída del pantalón sobre la caña.
- Pesos 360 grados continuos en cintura/abdomen/zona lumbar: gradiente compartido de 3 huesos (`Hips -> Spine -> Chest`) aplicado a torso, camiseta, cinturón, portacargadores, funda, cadena, riñonera lumbar y correas diagonales sin cortes abruptos.
- UV prioritario para rostro, dorsal `12`, mangas y tatuajes (`32,1 %` de cobertura, `0,0 %` fuera de rango, `0,0 %` solapamiento) y horneado Cycles CPU a `2048 x 2048`: `T_Rifleman_Albedo.png` (sRGB), `T_Rifleman_Normal.png` (OpenGL lineal), `T_Rifleman_Roughness.png`, `T_Rifleman_AO.png`, `T_Rifleman_Metallic.png` y `T_Rifleman_UnitySmoothness.png` (R=Metallic, A=`1 - Roughness`, rellenando márgenes UV vacíos con valores neutros para evitar sangrado de brillo/sombras en mipmaps).

Evidencia Blender:
- [Frente](Evidence/ART-RF-02/frente.png) · [Perfil](Evidence/ART-RF-02/perfil.png) · [Espalda](Evidence/ART-RF-02/espalda.png)
- [Rostro y gafas](Evidence/ART-RF-02/rostro-gafas.png) · [Nuca y perfil](Evidence/ART-RF-02/nuca-perfil.png) · [Equipo espalda](Evidence/ART-RF-02/equipo-espalda.png)
- [Botas frente](Evidence/ART-RF-02/botas-frente.png) · [Botas perfil y suela](Evidence/ART-RF-02/botas-perfil-suela.png)
- [Brazos abajo](Evidence/ART-RF-02/brazos-abajo.png) · [Agachado frente](Evidence/ART-RF-02/agachado-frente.png) · [Agachado espalda](Evidence/ART-RF-02/agachado-espalda.png) · [Malla](Evidence/ART-RF-02/wireframe.png)

## 2. Puerta QA de Blender y roundtrip FBX

- `qa_check.py --objects Rifleman_Body --profile game` sobre `ArtSource/Characters/Rifleman/Rifleman.blend`: `pass = true`, `0` errores, `25.042` vértices, `49.416` triángulos, `0` vértices sin peso, `0` vértices con `> 4` influencias, `0` aristas non-manifold o abiertas, `0` normales inconsistentes o islas invertidas, `0` z-fighting, `0` islas flotantes, `0` n-gons, `0` caras degeneradas, `scale = [1, 1, 1]`, `ground_z = 0.0`, `uv_maps = 1`, `uv_oob_pct = 0.0`, `uv_overlap_pct = 0.0`. Advertencias aceptadas: `20` vértices coincidentes y `291` pares back-to-back en capas de ropa/correas.
- Exportación `+Z` unificada (`preset = unity_skeletal`) en `ArtSource/Exports/Rifleman.fbx` y `Game/Assets/_Project/Art/Characters/Rifleman/Rifleman.fbx` (`4,21 MB`, `52` huesos, `Chest` presente, `armature_scale = [1, 1, 1]`, `dims = [1.250, 0.442, 1.862]`).
- Fuentes editables y scripts reproducibles: `ArtSource/Characters/Rifleman/Rifleman_Sculpt.blend` (Git LFS), `ArtSource/Characters/Rifleman/Rifleman.blend` (Git LFS), `Tools/Art/rifleman_boot.py`, `Tools/Art/rifleman_sculpt.py` y `Tools/Art/export_rifleman.py`.

[Informe QA](Evidence/ART-RF-02/qa.json) · [Roundtrip FBX](Evidence/ART-RF-02/fbx_roundtrip.json) · [Geometría](Evidence/ART-RF-02/geometria.json) · [Pesos cintura 360](Evidence/ART-RF-02/weights_waist.json)

## 3. Integración en Unity (Fase 2)

- Importación de `Rifleman.fbx`: rig `+Z` (`Armature = (270,02, 0,00, 0,00)`, `Hips = (89,92, 0,00, 0,00)`), material externo remapeado a `M_Rifleman_Body.mat` (`Universal Render Pipeline/Lit`, mapas PBR `2048 x 2048` en `sRGB` / `NormalMap`).
- Regeneración completa de `RiflemanAvatar`: el Avatar anterior conservaba posiciones de falanges de `ART-RF-01` (desvío hasta `1,57 cm`). Se regeneró desde el nuevo FBX con `51` huesos humanos mapeados (incluido `Chest -> Chest`) y `maxPosDiff = 0,000000 m` respecto a los 55 nodos del FBX (`avatarValid = true`, `avatarHuman = true`).
- Reconstrucción desempaquetada de `Visual Rifleman` en `Player.prefab` desde el nuevo `Rifleman.fbx` (`isPI = false`), `Animator` con `RiflemanAvatar`, `MannequinGameplay.controller`, `AlwaysAnimate` y `applyRootMotion = false`.
- `WeaponGrip` verificado con `bindHeadYawCorrection = 0`, `fitRifleToBothHands = true`, `balanceUpperBody = true`, `macheteGuardLift = 45` (eleva la guardia del machete en diagonal ascendente igual que en `Visual Ugeer`, sin tocar ataque ni `Dodge`) y todas las referencias no nulas. `PlayerPresentation.rifleman` verificado con todas sus referencias (`animator`, `pistol`, `rifle`, `machete`, `bat`, `medkit`, `pistolFlash`, `rifleFlash`) activas y válidas.
- `WeaponSocket` y `Botiquín en mano` transferidos en espacio de palma real (`Pistol`/`Rifle`: frente `(1,000, 0,008, -0,001)`, arriba `(-0,008, 0,999, -0,051)` en base de palma; `Bat`/`Machete`: ejes ortogonales de empuñadura). No se modificó `WeaponGrip.cs` ni los otros tres personajes ni ninguna lógica de gameplay.

## 4. Validación visual en Play Mode (`Mission01`, sin build Windows)

Ruta ejecutada: `MainMenu` -> `Clases` -> `Fusilero` -> `CAMPAÑA INDIVIDUAL` -> `Abrir paso` -> `INICIAR MISIÓN` (`Mission01`, `spawnedOp = Technician`). Se verificó el modelo antes y después de la regeneración de `RiflemanAvatar` y la reconstrucción desempaquetada de `Visual Rifleman` en `Player.prefab`.

| Caso | Resultado observado | Evidencia |
| --- | --- | --- |
| Silueta, rostro y botas | Frente, perfil, espalda y primer plano de botas con tacos y cordones apoyados sobre el suelo sin hundirse ni flotar. | [Silueta y botas](Evidence/ART-RF-02/unity-rf-silhouette.png) |
| Agachado (`Crouch`) | Una rodilla táctica con inclinación suave, cabeza alineada al frente (`headFwd.z = 0,996`), cintura y riñonera lumbar 360 grados continuas sin pellizcos ni correas flotando. | [Crouch](Evidence/ART-RF-02/unity-rf-crouch.png) |
| Pistola y fusil | Apuntado sostenido (`WeaponFacing = true`) visto desde `Camera.main` sobre el hombro con nuca al frente hacia la retícula (`dot = 0,986` pistola, `0,971` fusil), carrera a `5,40 m/s` sin tirón lumbar ni cabeza hacia atrás, `CrouchWalk` a `1,60 m/s` y `Reloading = true` con armas rectas. | [Armas de fuego](Evidence/ART-RF-02/unity-rf-firearms.png) |
| Bate y machete | `Idle`, `Run` (`5,40 m/s`), `Crouch`, `CrouchWalk` (`1,60 m/s`) y ataque (`MeleeRecovering = true`, `MeleeSerial` incrementado) sin atravesar cintura, abdomen ni funda. Con `macheteGuardLift = 45`, el machete apunta en diagonal ascendente (`+36,9°` en `Idle`/`Crouch`/`CrouchWalk` y `+31,1°` en `Run`); el bate ya mantenía guardia diagonal ascendente (`+59,3°` en `Idle`, `+42,8°` en `Run`). | [Cuerpo a cuerpo](Evidence/ART-RF-02/unity-rf-melee.png) · [Guardia diagonal machete y bate](Evidence/ART-RF-02/unity-rf-machete-bat-guard.png) |
| Voltereta (`Dodge`) | Seis fotogramas reales por arma (`0,12`, `0,26`, `0,34`, `0,40`, `0,48`, `0,58 s`). Distancia mano-arma constante en todos los tiempos (`Bat = 0,059 m`, `Machete = 0,049 m`, `Rifle = 0,137 m`); a `0,34` y `0,40 s` el arma cuerpo a cuerpo barre limpia al frente por el costado derecho sin flotar ni esposar brazos atrás. | [Dodge Bat](Evidence/ART-RF-02/unity-rf-dodge-bat.png) · [Dodge Machete](Evidence/ART-RF-02/unity-rf-dodge-machete.png) · [Dodge Rifle](Evidence/ART-RF-02/unity-rf-dodge-rifle.png) |
| Curación (`Heal`) | `Healing = true`, `Botiquín en mano` activo y acoplado a la palma izquierda sin deformación de muñeca tras regenerar el Avatar. | [Curación](Evidence/ART-RF-02/unity-rf-heal.png) |
| Verificación post-rebuild | Repetición tras regenerar `RiflemanAvatar` (`51` huesos, `maxPosDiff = 0,000000`) y reconstruir `Visual Rifleman` desempaquetado en `Player.prefab`: `Pistol` OTS (`dot = 0,986`), `Rifle` (`dot = 0,971`), `Crouch`, `Bat`, `Machete`, `Dodge 0,40 s` (`handDist = 0,059 m`) y `Heal`. | [Post-rebuild](Evidence/ART-RF-02/unity-rf-postrebuild.png) |
| Regresión de los 4 operadores | Granadero, Médico (`Ugeer`), Fusilero y Bombero activan exactamente un visual activo (`totalActive = 1`) y mantienen apuntado estable sin regresiones. | [Regresión 4 clases](Evidence/ART-RF-02/unity-rf-regression-4ops.png) |

Unity Console registró `0` errores en todas las ejecuciones. No se generaron builds Windows.

Registros numéricos: [Batch A](Evidence/ART-RF-02/playmode_batchA.txt) · [Batch B](Evidence/ART-RF-02/playmode_batchB.txt) · [Post-rebuild](Evidence/ART-RF-02/playmode_postrebuild.txt) · [Guardia machete/bate](Evidence/ART-RF-02/playmode_machete_guard.txt)

## 5. Prueba jugable pendiente del autor

1. Abrir `MainMenu` en Unity Play Mode, entrar en `Clases`, confirmar `Fusilero` equipado y abrir `CAMPAÑA INDIVIDUAL` -> `Abrir paso` -> `INICIAR MISIÓN`.
2. Inspeccionar silueta, rostro/gafas, dorsal `12`, tatuajes, equipo lumbar y botas en el patio inicial.
3. Probar `Pistol` y `Machete` iniciales, y recoger `Rifle` y `Bat` en los bancos: verificar apuntado sostenido (clic derecho), recarga (`R`), carrera (`Shift`), agachado (`Ctrl`) y voltereta (`Alt`) en movimiento.
4. Recibir daño o probar curación (`H`) con botiquín para comprobar la mano izquierda.
5. Confirmar aceptación artística y jugable de Fusilero.
