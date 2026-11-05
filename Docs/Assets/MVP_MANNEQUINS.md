# Maniquíes humanoides grises del MVP (MVP-02C)

Actualización de Codex, 2026-11-05: originales descritos abajo conservados. Unity ahora usa variantes propias facetadas *_LowPoly.blend/FBX, generadas con Tools/Art/export_lowpoly_mannequins.py, manteniendo GUID de los FBX importados. Avatars válidos y retargeting con biblioteca externa CC0; procedencia separada en QUATERNIUS_ANIMATIONS.md. QA/round-trip/vistas en Tests/Evidence/ART-LOWPOLY-01; integración y límites en Tests/MVP-FIX-01. La importación ya no está pendiente; fluidez/poses humanas sí.


Fecha: 2026-11-03. Responsable: Antigravity (Argon). Estado: fuentes Blender, exportaciones FBX y QA geométrico/visual completados; pendiente importación y validación de Avatar Humanoid en Unity por Codex.

## Procedencia y licencia

- Autoría propia del proyecto generada íntegramente en Blender 5.2.3 LTS a partir de una base anatómica paramétrica compartida y adaptada por rol, sin modelos comerciales, packs de terceros ni servicios generativos externos.
- Licencia interna del repositorio; cero dependencias de texturas o librerías externas vinculadas.

## Archivos entregados

| Rol | Fuente editable Blender | Exportación FBX | Material |
| --- | --- | --- | --- |
| Jugador (combatiente ágil/equilibrado) | `ArtSource/Characters/MVP_Player_Mannequin.blend` | `ArtSource/Exports/MVP_Player_Mannequin.fbx` | `M_MVP_Player_Grey` |
| Enemigo (humanoide lento/resistente) | `ArtSource/Characters/MVP_Enemy_Mannequin.blend` | `ArtSource/Exports/MVP_Enemy_Mannequin.fbx` | `M_MVP_Enemy_Grey` |

## Escala, orientación, materiales y diferenciación visual

- Unidades de escena: sistema métrico (`METRIC`), `scale_length = 1.0` (`1 unidad = 1 metro`).
- Orientación en Blender: frente `-Y`, vertical `+Z`, izquierda del personaje `+X`, origen del objeto en `(0, 0, 0)` entre los pies, planta apoyada exactamente en `Z = 0.0000`, rotación `(0, 0, 0)` y escala aplicada `(1, 1, 1)`.
- Conversión de ejes declarada al exportar FBX (`preset="unity_skeletal"` de `blender-export-pipelines`): `apply_scale_options="FBX_SCALE_ALL"`, `bake_space_transform=False`, `axis_forward="-Z"`, `axis_up="Y"`, `add_leaf_bones=False`, `use_armature_deform_only=True`, `use_triangles=True`, `use_tspace=True`, `mesh_smooth_type="FACE"`.
- Base compartida y adaptación por silueta/postura:
  - **Jugador (`SM_MVP_Player_Body`)**: altura `1.8000 m`, envergadura T-pose `1.7700 m`, profundidad `0.3160 m`; `3,770` vértices y `7,536` triángulos (`<= 15,000`). Postura erguida equilibrada, clavícula/deltoides atléticos, cuello cilíndrico centrado, manos con palma, pulgar oponible y bloque de cuatro dedos definido. Material único mate `M_MVP_Player_Grey` (Principled BSDF gris neutro claro, `Metallic = 0.0`, `Roughness = 0.72`).
  - **Enemigo (`SM_MVP_Enemy_Body`)**: altura `1.8400 m`, envergadura T-pose `1.9500 m`, profundidad `0.4081 m`; `3,978` vértices y `7,952` triángulos (`<= 15,000`). Silueta lenta y resistente inmediatamente distinguible en cualquier ángulo mediante caja torácica ancha, masa dorsal/trapecio encorvada (cifosis superior), cuello y cabeza adelantados hacia `-Y` con mandíbula pesada, antebrazos/pantorrillas gruesos y compás de piernas más ancho, sin fijar apariencia final ni origen de infección. Material único mate `M_MVP_Enemy_Grey` (Principled BSDF gris pizarra oscuro, `Metallic = 0.0`, `Roughness = 0.84`).

## Arquitectura de rig y jerarquía de huesos exportada

Cada archivo `.blend` separa explícitamente controles de animación y esqueleto de motor en colecciones dedicadas (`<Role>_ControlRig` excluida de render/exportación y `<Role>_Export`):

- **Control Rig editable en Blender**: `META_MVP_Player` / `META_MVP_Enemy` (metarig Rigify ajustado a pivotes anatómicos con pre-flexión sutil de codo `+Y` y rodilla `-Y` para polos IK) y `RIG_MVP_Player` / `RIG_MVP_Enemy` (rig completo IK/FK de Rigify).
- **Esqueleto limpio exportado a FBX (`SK_MVP_Player` / `SK_MVP_Enemy`)**: `23` huesos totales (`1` hueso `root` no deformante en `(0,0,0)` + `22` huesos deformantes estándar de Unity Mecanim Humanoid), idénticos en nombres y rutas entre jugador y enemigo para facilitar retargeting, sockets de equipamiento y configuración de hitboxes:
  - `root` (`use_deform = False`, origen `(0, 0, 0)`)
  - Columna y cabeza: `root/Hips` -> `Spine` -> `Chest` -> `UpperChest` -> `Neck` -> `Head`
  - Brazo izquierdo: `root/Hips/Spine/Chest/UpperChest/Shoulder.L` -> `UpperArm.L` -> `LowerArm.L` -> `Hand.L`
  - Brazo derecho: `root/Hips/Spine/Chest/UpperChest/Shoulder.R` -> `UpperArm.R` -> `LowerArm.R` -> `Hand.R`
  - Pierna izquierda: `root/Hips/UpperLeg.L` -> `LowerLeg.L` -> `Foot.L` -> `Toe.L`
  - Pierna derecha: `root/Hips/UpperLeg.R` -> `LowerLeg.R` -> `Foot.R` -> `Toe.R`
- En el `.blend`, `SK_MVP_*` sigue a `RIG_MVP_*` mediante restricciones `COPY_TRANSFORMS` alineadas en reposo; el `.fbx` exportado contiene únicamente `SK_MVP_*` + `SM_MVP_*_Body` en T-pose limpia sin restricciones, widgets ni huesos hoja.
- Se omitieron huesos de torsión intermedios fuera del estándar Mecanim para evitar vértices sin animar al usar retargeting Humanoid en Unity; los dedos individuales quedan omitidos en esta base provisional (mano tipo maniquí con pulgar oponible y pala de cuatro dedos pesada a `Hand.L`/`Hand.R`).

## Clips no incluidos (pendientes para tareas posteriores)

Conforme al contrato de `MVP-02C`, ambos FBX se entregan en pose neutra (T-pose) con `0` clips de animación embebidos (`QA_Stress` se usó solo en memoria durante QA y se limpió antes de guardar/exportar). Clips requeridos por GDD 10.2 / contratos del MVP pendientes de producir o retargetear:

- **Jugador**: reposo (`Idle`), caminar/correr direccional (`Walk`, `Run`), agacharse (`Crouch_Idle`, `Crouch_Walk`), salto y aterrizaje (`Jump_Start`, `Jump_Air`, `Jump_Land`), esquiva corta (`Dodge`), apuntado (`Aim_Pistol`, `Aim_Rifle`), disparo (`Fire_Pistol`, `Fire_Rifle`), recarga (`Reload_Pistol`, `Reload_Rifle`), ataque cuerpo a cuerpo con machete normal y agotado (`Melee_Slash`, `Melee_Tired`), interacción (`Interact`), uso de botiquín (`Heal`), recibir daño (`HitReact`), incapacitación y reanimación (`Downed_Idle`, `Revive`).
- **Enemigo inicial (lento/resistente)**: reposo/alerta (`Idle`), patrulla/avance lento (`Walk`, `Chase`), ataque cuerpo a cuerpo con anticipación y recuperación claras (`Attack`), reacción a impacto (`HitReact`) y muerte (`Death`).

## Pendientes de importación y verificación en Unity (para Codex)

No se abrió ni ejecutó Unity en esta tarea. Al importar en `Game/Assets/_Project/Art/Characters/` conservando `.meta`, verificar:

1. **Model Importer (`Model`)**: `Scale Factor = 1`, `Convert Units = On`, `Normals = Import`, `Tangents = Import` (o `Calculate Mikktspace`); activar `Bake Axis Conversion` si el nodo raíz muestra rotación `-90` grados en `X`.
2. **Avatar Humanoid (`Rig`)**: `Animation Type = Humanoid`, `Avatar Definition = Create From This Model`. Confirmar en `Configure Avatar` el mapeo verde de los `15` huesos obligatorios más `Chest`, `UpperChest`, `Neck`, `LeftShoulder`/`RightShoulder` y `LeftToes`/`RightToes`, y ausencia de advertencias de T-pose.
3. **Materiales URP (`Materials`)**: crear o reasignar dos materiales `Universal Render Pipeline/Lit` grises mate propios en Unity (`M_MVP_Player_Grey` y `M_MVP_Enemy_Grey`) dado que Unity no reconstruye nodos PBR completos desde FBX.
4. **Escala en escena y prueba de retargeting**: comparar en `Mission01_Blockout` contra cápsula de `1.8 m` / puertas industriales, verificar contacto de pies con el suelo (`Y = 0` en Unity) y probar un clip Humanoid de locomoción sobre ambos Avatars.
