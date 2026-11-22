# ART-UG-04 · Escultura, rig e integración de Ugeer

Fecha: 2026-11-22, America/La_Paz. Blender 5.2.3 LTS, Cycles CPU, Unity 6000.5.6f1, URP 17.5.0 y Fusion 2.1.3. Revisión de partida: `f0fbdb9`.

## Escultura y PBR

- La fuente femenina de Ugeer conserva las tres láminas. El modelo mide 1,767 m. Se trabajaron cintura, top corto, pliegues, piernas, unión de mandíbula y cuello, y el retrato bajo el visor. El equipo incluye tres portacargadores, dos cruces, tijeras, mochila con rollo, vendas oliva, reloj, funda y bolsa de muslo.
- Las botas tienen caña, lengüeta, ojales, cordones, puntera integrada, puente, tacón y tacos con relieve. Se ajustó su horma al pie de Ugeer y al puño del pantalón.
- La cintura comparte el gradiente `Hips`, `Spine` y `Chest` en piel, top, pantalón, cinturón y equipo. Barbuquejo y mandíbula comparten el tramo superior del gradiente de cuello.
- Cycles CPU horneó Albedo en sRGB y Normal OpenGL, Roughness, AO y Metallic en lineal a 2048 × 2048. El empaquetado Unity usa Metallic en R y `1 − Roughness` en alfa. Unity importó los seis PNG a 2048 × 2048 y conservó los materiales URP/Lit.

[Escultura y poses de Blender](Evidence/ART-UG-04/blender.jpg) · [Rostro](Evidence/ART-UG-04/blender-face.png) · [Botas](Evidence/ART-UG-04/blender-boots.png) · [Atlas PBR](Evidence/ART-UG-04/pbr.jpg)

## QA de Blender

`qa_check.py --objects Ugeer_Body --profile game` pasó con 23.076 vértices y 45.116 triángulos. El visor tiene 368 triángulos. El cuerpo tiene escala unitaria, suelo Z = 0, UV en rango y 0 % de solapamiento en la comprobación. El informe registra cero vértices sin peso, cero con más de cuatro influencias y cero aristas abiertas o non-manifold, normales invertidas, caras degeneradas, z-fighting e islas flotantes. Blender reportó dos advertencias del cuerpo: 16 coincidencias de vértices y 302 pares de caras internas enfrentadas en capas superpuestas.

[QA del cuerpo](Evidence/ART-UG-04/qa.json) · [QA del visor](Evidence/ART-UG-04/qa-visor.json)

## Integración

- Se guardaron `Ugeer_Sculpt.blend`, `Ugeer_Medic.blend` y dos copias idénticas del FBX con el preset `unity_skeletal`. Los dos FBX y las fuentes Blender usan Git LFS. El horneado se puede repetir desde `Ugeer_Sculpt.blend` con `Tools/Art/export_ugeer.py`. Para reconstruir la escultura con `Tools/Art/sculpt_ugeer.py`, pasar con `--source` la versión de `Ugeer_Medic.blend` de `f0fbdb9` materializada por Git LFS.
- Coplay reconstruyó `Visual Ugeer` desempaquetado en `Player.prefab`, reasignó el Animator a `MannequinGameplay` y verificó `PlayerPresentation.medic` y `WeaponGrip`. El prefab usa `AlwaysAnimate` sin root motion.
- El primer Avatar conservaba el esqueleto anterior. Se regeneró a partir del rig importado, se reasignó `Chest → Chest` y se comprobó que el bind del Avatar coincide con los huesos del prefab. El Avatar es válido y humanoide. El rig entra mirando a +Z con `Armature = (270,020°, 0°, 0°)` y `bindHeadYawCorrection = 0`.
- Los accesorios se transfirieron en espacio de palma. Pistola y fusil tienen frente +Z y arriba +X. Bate y machete tienen frente +X y arriba +Z. Los ejes medidos difieren menos de 0,5°. El botiquín se transfirió a la palma izquierda con la misma equivalencia.

## Play Mode

Ruta usada: `MainMenu` → `Clases` → `Médico` → campaña individual → `Mission01`. Las tomas laterales y de detalle usan cámaras de diagnóstico en Play Mode. El apuntado usa la posición y orientación de la cámara sobre el hombro. Para aislar los casos de animación se prepararon equipo y salud en memoria, se pausaron las oleadas en la zona inicial y se pulsaron las entradas habituales mediante Input System.

| Caso | Observación |
| --- | --- |
| Silueta, rostro y botas | Revisados frente, perfil, espalda y primeros planos. El top y el abdomen se leen bajo el chaleco. [Capturas](Evidence/ART-UG-04/unity-silhouette.jpg) |
| Pistola y fusil | Dos muestras consecutivas por arma con `WeaponFacing = true`. La componente frontal de la cabeza fue 0,986 con pistola y 0,971 con fusil en la segunda muestra. Hubo disparo y `Reloading = true` en ambas armas. [Capturas](Evidence/ART-UG-04/unity-firearms.jpg) |
| Carrera y agachado | `Run` observado a 5,40 m/s con las cuatro armas. En las tres vistas de `Crouch` con pistola, el eje del torso midió 13,7°–13,8°. `CrouchWalk` se capturó de frente y ambos perfiles a 1,60 m/s. [Capturas](Evidence/ART-UG-04/unity-crouch.jpg) |
| Bate y machete | Revisados `Idle`, `Run`, `Crouch`, `CrouchWalk` y el fotograma de ataque. Cada golpe incrementó `MeleeSerial`. [Capturas](Evidence/ART-UG-04/unity-melee.jpg) |
| Curación | `Healing = true` con el botiquín en la palma izquierda, observado de frente y perfil. [Capturas](Evidence/ART-UG-04/unity-heal.jpg) |
| Voltereta | Seis muestras por arma a 0,12, 0,26, 0,34, 0,40, 0,48 y 0,58 s. Se repitió la acción para tomar un fotograma por ejecución, a velocidad normal, con un desvío máximo de 0,004 s. A 0,34 y 0,40 s, bate y machete salen por el costado hacia delante. Pistola y fusil permanecen acoplados a la mano derecha. [Pistola](Evidence/ART-UG-04/unity-dodge-pistol.jpg) · [Fusil](Evidence/ART-UG-04/unity-dodge-rifle.jpg) · [Bate](Evidence/ART-UG-04/unity-dodge-bat.jpg) · [Machete](Evidence/ART-UG-04/unity-dodge-machete.jpg) |
| Regresión del elenco | Cada clase activó su propio aspecto. Se revisó el reposo y el apuntado de Granadero, Médico, Fusilero y Bombero. Bombero también se observó con el hacha equipada. [Capturas](Evidence/ART-UG-04/unity-operators.jpg) |

Unity Console registró cero errores. La prueba se realizó en Play Mode sin generar una build.

[Estados, disparos y curación](Evidence/ART-UG-04/medic.txt) · [Volteretas y tiempos](Evidence/ART-UG-04/dodge.txt) · [Locomoción y operadores](Evidence/ART-UG-04/locomotion-operators.txt)

## Prueba jugable del autor

En `MainMenu`, elegir Médico en `Clases` y abrir «Abrir paso». Probar pistola y machete al entrar. Recoger fusil y bate de sus bancos. Comprobar guardias y apuntado sostenido, recargas tras disparar, carrera, agachado con Ctrl y voltereta con Alt. Usar H con un botiquín tras recibir daño. La aceptación artística y jugable queda a cargo del autor.
