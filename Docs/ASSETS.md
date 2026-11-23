# Registro de assets

- **ART-UG-06 (Ugeer/Médico remodelado desde cero, 2026-11-23):** escultura femenina atlética integral desde cero (`1,760 m`, `72.336` triángulos cuerpo + `1.040` visor, `52` huesos rig `+Z`, melena larga suelta, cuello estilizado, polera táctica con cuello redondo/mangas cortas y rostro refinado) y botas tácticas coyote con tacos/cordones en `ArtSource/Characters/Ugeer/Ugeer_Sculpt.blend` y `Ugeer_Medic.blend` (Git LFS), scripts autónomos en `Tools/Art/ugeer_sculpt.py`, `ugeer_boot.py` y `export_ugeer.py`, FBX `+Z` en `ArtSource/Exports/Ugeer_Medic.fbx` y `Game/Assets/_Project/Art/Characters/Ugeer/Ugeer_Medic.fbx` (`6.157,6 KB`), y 6 mapas PBR `2048 × 2048` horneados en Cycles CPU (`M_Ugeer_Body.mat`, `M_Ugeer_Visor.mat`). Sustituye las mallas previas de `ART-UG-01`/`ART-UG-04`. Sin generación 3D externa. [ART-UG-06](Tests/ART-UG-06.md) · [ART-UG-05](Tests/ART-UG-05.md).
- **ART-GR-03 (Granadero renovado, 2026-11-22):** escultura militar atlética (`1,862 m`, `64.052` triángulos, `52` huesos) y botas de combate con tacos/cordones en `ArtSource/Characters/Grenadier/Grenadier_Sculpt.blend` y `Grenadier.blend` (Git LFS), scripts reproducibles en `Tools/Art/grenadier_sculpt.py`, `grenadier_boot.py` y `export_grenadier.py`, FBX `+Z` en `ArtSource/Exports/Grenadier.fbx` y `Game/Assets/_Project/Art/Characters/Grenadier/Grenadier.fbx`, y 6 mapas PBR `2048 × 2048` horneados en Cycles CPU (`M_Grenadier_Body.mat`), a partir de las tres láminas en `ArtSource/Characters/Grenadier/References/`. Sustituye a `ART-GR-01`. Sin generación 3D externa. [ART-GR-03](Tests/ART-GR-03.md).
- **ART-RF-02 (Fusilero renovado, 2026-11-22):** escultura robusta (`1,862 m`, `49.416` triángulos, `52` huesos) y botas militares con tacos/cordones en `ArtSource/Characters/Rifleman/Rifleman_Sculpt.blend` y `Rifleman.blend` (Git LFS), scripts reproducibles en `Tools/Art/rifleman_sculpt.py`, `rifleman_boot.py` y `export_rifleman.py`, FBX `+Z` en `ArtSource/Exports/Rifleman.fbx` y `Game/Assets/_Project/Art/Characters/Rifleman/Rifleman.fbx`, y 6 mapas PBR `2048 × 2048` horneados en Cycles CPU (`M_Rifleman_Body.mat`). Sin generación 3D externa. [ART-RF-02](Tests/ART-RF-02.md).
- **ART-UG-04 / ART-UG-05 (Ugeer/Médico histórico, 2026-11-22):** primera actualización con botas y ajuste de pistola/machete en `Visual Ugeer`; malla base sustituida por completo desde cero en `ART-UG-06`, conservando el ajuste fino `0,86` de pistola de `ART-UG-05`. [ART-UG-04](Tests/ART-UG-04.md) · [ART-UG-05](Tests/ART-UG-05.md).
- **ART-FF-03 (Bombero integrado, 2026-11-21):** escultura, botas de trabajo con suela dentada, suavizado 360° de cintura y 6 mapas PBR `2048 × 2048` en `ArtSource/Characters/Firefighter/Firefighter_Sculpt.blend` y `Firefighter.blend` (Git LFS), scripts `Tools/Art/firefighter_sculpt.py`, `work_boot.py` y `export_firefighter.py`, y FBX `+Z` en `ArtSource/Exports/Firefighter.fbx` y `Game/Assets/_Project/Art/Characters/Firefighter/Firefighter.fbx` junto con el hacha de rescate. [ART-FF-03](Tests/ART-FF-03.md) · [ART-FF-02](Tests/ART-FF-02.md).

Granadero, Ugeer, Fusilero y Bombero son los cuatro personajes con arte propio integrados en `main`. Las granadas modeladas del Granadero forman parte de su equipo visual; el equipo táctico de Fusilero es visual y su carga inicial sigue siendo pistola y machete; Bombero integra hacha de rescate equipada al inicio. [Estado del elenco y habilidades](Tasks/CLASS-PROGRESSION-01.md).

Primera integración de Fusilero, sustituida por el modelo de `ART-RF-02`. Las láminas aportadas por el autor y utilizadas en la producción se conservan en `ArtSource/Characters/Rifleman/References/`. [ART-RF-01](Tests/ART-RF-01.md).

Primera integración de Granadero (`ART-GR-01`), sustituida por el modelo renovado de `ART-GR-03`. Las láminas de referencia utilizadas en producción se conservan en `ArtSource/Characters/Grenadier/References/` (`Grenadier_Turnaround_Ortho.jpg`, `Grenadier_Front3Q_Detail.jpg` y `Grenadier_Back3Q_Gear.jpg`). [ART-GR-01](Tests/ART-GR-01.md).

Las revisiones iniciales de Ugeer documentan el origen del modelo y sus acabados previos. La fuente y el FBX vigentes corresponden a `ART-UG-06`. [ART-UG-06](Tests/ART-UG-06.md) · [ART-UG-02](Tests/ART-UG-02.md).

ART-UG-01 añade a Ugeer, Médico de campo, con fuente editable en `ArtSource/Characters/Ugeer/Ugeer_Medic.blend` y exportación Humanoid en `ArtSource/Exports/Ugeer_Medic.fbx`. Codex modeló el personaje en Blender 5.2.3 para el proyecto y su entrega académica a partir de tres hojas aportadas por el autor. Las hojas están empaquetadas en la fuente como referencia de producción. La procedencia externa de las hojas queda por confirmar antes de una redistribución ajena al proyecto. El juego importa el FBX original, dos materiales URP/Lit y texturas propias horneadas en Cycles a 2048 × 2048. El visor tiene malla y material translúcido propios. Los clips Humanoid reutilizan la librería de Quaternius registrada abajo. Sin generación 3D externa. [ART-UG-01](Tests/ART-UG-01.md).

ENV-05 añade la fuente original `ArtSource/Environment/FungalFractures.blend` y su FBX en ServiceKit. Contiene grietas, fragmentos, raíces y repisas fúngicas, más hiedra y helechos. Seis variantes URP/Lit reutilizan texturas propias de Mission01. Las hojas reutilizan los materiales del distrito. [ENV-05](Tests/ENV-05.md).

ENV-04 añade `Overgrowth.blend` y su FBX propio para helechos, hiedra y arbustos agrupados por sector. Reutiliza los materiales del distrito. El fogonazo comparte la textura procedural `MuzzleFlame.png` y un material aditivo URP/Unlit entre las dos armas. [ENV-04](Tests/ENV-04.md).

ENV-03 sustituye los mapas de hormigón, acero, pintura ocre y tejido fúngico de ServiceKit por variaciones procedurales originales de 1024 × 1024 con manchas y grano irregular. Conserva los GUID. Añade esmalte grafito y tres materiales de señalización URP/Lit para los portones de Mission01. [ENV-03](Tests/ENV-03.md).

ENV-02 añade `ArtSource/Environment/ServiceWorks.blend` y `ServiceWorks.fbx` en ServiceKit. Mallas propias de cerramientos, albañilería, equipos, vegetación, contenedores tanque y refrigerado, aparejo y gancho. Se actualiza la fuente propia `LoadingCrane.blend` y su FBX para retirar el gancho anterior. Texturas procedurales originales de 1024 × 1024 para ladrillo, revoco, esmalte y cuatro pinturas de carga. Ocho materiales nuevos usan URP/Lit con normal de ladrillo o árido según la superficie. Codex produjo los recursos para el repositorio y la entrega académica, sin descargas. [ENV-02](Tests/ENV-02.md).

ENV-01 añade `ArtSource/Environment/IndustrialDistrict.blend` y `IndustrialDistrict.fbx` en ServiceKit. Volúmenes, follaje y atlas procedurales propios. Materiales URP/Lit con texturas de cemento y asfalto, normal de árido y material panorámico para el cielo. [ENV-01](Tests/ENV-01.md).

AUDIO-01B revisa los bucles Menu, Mission y Defense, el hover y tres pisadas de infectado. Son piezas originales sintetizadas con `Tools/Audio/synthesize_audio.py --revision`. Ver [AUDIO-01B](Tests/AUDIO-01B.md).

Recursos integrados para «Abrir paso» al 2026-11-13. Maniquíes propios y variantes facetadas en ArtSource/Characters, kit industrial propio en ArtSource/Environment, equipo y cajas de munición propios en ArtSource/Props. Procedencia y pruebas en [NIVEL1-02](Tests/NIVEL1-02.md), [ART-PROPS-01](Tests/ART-PROPS-01.md) y [MVP-GEAR-02](Tests/MVP-GEAR-02.md). Los clips externos CC0 se registran en [QUATERNIUS_ANIMATIONS](Assets/QUATERNIUS_ANIMATIONS.md). Barlow y Barlow Condensed incluyen SIL OFL 1.1 en la carpeta Fonts de Unity. [UI-FLOW-01](Tests/UI-FLOW-01.md).

 El exportador usa Bitstream Vera incluida con ReportLab para incrustar tipografía en el PDF; no se copian archivos de fuente al repositorio. Su aviso de licencia se conserva en `Tools/Licenses/bitstream-vera-license.txt`.

Por cada recurso de juego registrar: ID, nombre, autor/proveedor, URL, licencia, fecha/versión, condiciones de redistribución, modificaciones, ubicación, materiales/pipeline, rig y clips disponibles cuando corresponda. Indicar si usa IA y la procedencia conocida.

Antes de incorporar: comprobar licencia, escala, materiales URP, presupuesto de rendimiento y animaciones. Para assets de pago o con redistribución restringida, decidir si pueden estar en el repositorio privado y cómo instalarlos legalmente en cada equipo. Un repositorio privado no elimina restricciones de licencia.

## AUDIO-01A · Audio original

Codex generó 54 WAV PCM de 16 bits y 32 kHz para el proyecto el 2026-11-13. Se sintetizaron con Python mediante ruido filtrado, resonancias, envolventes y reflexiones cortas. No se usaron grabaciones, muestras, servicios generativos ni descargas externas. Los WAV y el generador forman parte del proyecto para su repositorio y entrega académica.

| Archivos en `Game/Assets/_Project/Audio/Clips` | Cantidad | Contenido |
| --- | ---: | --- |
| `Pistol1–3`, `Rifle1–3`, `PistolMagazineOut/In`, `PistolBolt`, `RifleMagazineOut/In`, `RifleBolt`, `DryFire` | 13 | Disparos, recargas y clic vacío |
| `Machete`, `Bat`, `Flesh`, `Metal`, `Headshot` | 5 | Barridos y contactos |
| `Walk1–2`, `Run1–2`, `Crouch1–2`, `Roll`, `Jump`, `Land`, `Damage`, `Critical`, `Down` | 12 | Movimiento y salud |
| `HealStart`, `HealDone`, `Supply`, `Deploy`, `Pickup`, `Panel` | 6 | Equipo e interacción |
| `EnemyBreath1–2`, `EnemyAlert`, `EnemyAttack`, `EnemyImpact`, `EnemyDown` | 6 | Infectados |
| `Hover`, `Click`, `Confirm`, `Back`, `Error`, `Checkpoint`, `Success`, `Failure` | 8 | Interfaz y misión |
| `Menu`, `Mission`, `Defense`, `Pumps` | 4 | Camas y maquinaria |

El generador reproducible está en `Tools/Audio/synthesize_audio.py`. Ejecutar `py Tools/Audio/synthesize_audio.py` desde la raíz. Los efectos se importan como PCM con carga descomprimida. Las cuatro camas usan streaming Vorbis. `Menu`, `Mission` y `Defense` son estéreo. `Pumps` y los efectos son mono. Importación y mezcla en [AUDIO-01A](Tests/AUDIO-01A.md).

## Assets generados o adaptados con IA 3D

El Infectado Común (ART-01A / AI-01A / ANIM-01A) usa geometría y atlas propios, derivados del maniquí del proyecto. Las variantes Reciente, Esporulado y Operario comparten rig y material URP/Lit. La [fuente editable](../ArtSource/Characters/Infected_Common.blend) incluye adaptaciones de Idle_Loop, Infected_Rush_Loop, Infected_Lunge, Hit_Chest y Death01 de Quaternius, CC0. Unity espeja Melee para el ataque alterno. Las imágenes aportadas guiaron el aspecto y quedan fuera de los assets distribuidos. No se usó un generador 3D externo. [INFECTADO-01](Tests/INFECTADO-01.md).

Revisión ART-01A / H4. A la fuente propia se añadieron relieves y piezas con grosor, UV únicas por variante y un atlas compartido horneado en Cycles. `Game/Assets/_Project/Art/Characters` contiene BaseColor sRGB, normal tangente OpenGL y Surface lineal de 2048 × 2048. Surface empaqueta metalicidad en R, oclusión en G y suavidad en A. La normal de microdetalle de 128 × 128 es procedural y repetible. `InfectedLit.shader` amplía el sombreado URP con normal de detalle y luz rasante ligada a la luz principal. `Infected_Common.mat` se comparte entre las tres variantes. [INFECTADO-02](Tests/INFECTADO-02.md).

SDK técnico adicional (2026-11-02): Photon Fusion 2.1.3 Stable Build 2390, Photon Engine, descarga oficial del autor desde https://doc.photonengine.com/fusion/v2/getting-started/sdk-download . Archivos en Game/Assets/Photon, con avisos/licencias de terceros del proveedor conservados. No son modelos ni animaciones del juego; no se modificó el código del SDK. Se excluyeron instaladores anidados FusionDemos/FusionMenu. App settings locales fuera de Git; configuración y pruebas en PHOTON_SETUP.md y Tests/NET-01A.md. No redistribuir el instalador como recurso independiente ni asumir que el repositorio privado sustituye las condiciones del proveedor.

Los plugins de terceros DOTween 1.3.045 (Demigiant) y NaughtyAttributes 2.1.6 (Denis Rizov), adquiridos gratuitamente en Asset Store el 2026-10-29, se registran con fuentes, licencia, ubicaciones y cambios de importación en UNITY_PLUGINS.md. No son modelos, clips ni arte final del juego. No se editaron sus algoritmos; se aplicó setup de DOTween y se excluyeron muestras/pruebas de NaughtyAttributes.

Tripo, Meshy y Hunyuan3D forman parte del flujo autorizado de producción; ver GENERATIVE_ASSETS.md. Registrar proveedor/modelo/versión, fecha, origen de referencias, licencia/atribución, archivos fuente/exportación y validación Blender/Unity por cada asset. No hay assets de esos proveedores generados o integrados todavía. El uso de Blender requiere siempre sus skills (AGENTS regla 14).

## Portada e iconos de equipo

- `Game/Assets/_Project/UI/Art/OvergrownCity.png` (1672 × 941). Imagen original generada con OpenAI ImageGen el 2026-11-13 para Línea de Ruptura. La descripción pidió ruinas urbanas industriales, vegetación y sombra natural a la izquierda para el menú. Uso en la portada y como fondo de preparación. [Condiciones de OpenAI](https://openai.com/policies/row-terms-of-use/).
- `Game/Assets/_Project/UI/Art/AbrirPaso.png` (2560 × 1440). Captura propia del patio actualizado de Mission01. La ficha usa un recorte vertical proporcional y la carga muestra el encuadre completo. [UI-COVER-01](Tests/UI-COVER-01.md).
- `Game/Assets/_Project/UI/Art/Equipment/{pistol,rifle,machete,bat}.png` (384 × 160 RGBA). Renders ortográficos de las colecciones originales de `ArtSource/Props/FieldEquipment.blend`, con Blender 5.2.3 LTS y Cycles. El encuadre deja márgenes comparables para los dos espacios del HUD. La receta reproducible está en `Tools/Art/render_equipment_icons.py`.
