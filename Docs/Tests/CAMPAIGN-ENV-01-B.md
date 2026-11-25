# Registro de prueba · CAMPAIGN-ENV-01 (Hito B — Upgrade visual, lluvia e Intro de Mission01)

- **ID:** CAMPAIGN-ENV-01-B
- **Fecha:** 2026-11-25
- **Agente:** Antigravity (Gemini 4 Neon)
- **Editor:** Unity 6000.5.6f1 (URP 17.5.0, Photon Fusion 2.1.3)
- **Escena y assets:** `Game/Assets/_Project/Scenes/Mission01.unity`, `Game/Assets/_Project/Timeline/Intro.playable`, `IntroCamera.anim`, `IntroCamera_Access.anim`, `IntroHeli.anim`, `Game/Assets/_Project/Art/Environment/PF_StormRain.prefab`, `Game/Assets/_Project/Missions/Scripts/StormRainRig.cs`, `Game/Assets/_Project/UI/Scripts/CinematicPresenter.cs`, `Game/Assets/Settings/VP_Industrial.asset`, materiales PBR en `Game/Assets/_Project/Art/Environment/Industrial/Materials/` y `ServiceKit/`.

## Cambios verificados

1. **Retiro del arco verde al final de `Mission01`:** eliminados `04_Evacuation/IndustrialPortal`, la luz puntual verde `Evacuation beacon` y `Evacuation Sign` flotante (`Z = 167`). La salida se lee ahora por la persiana real del muro (`Z = 171.3`) enmarcada con generador diésel, balizas ámbar asentadas, caja eléctrica con cables, señales de seguridad, barreras Jersey y dos reflectores sodio-ámbar que se reflejan en el asfalto mojado.
2. **Shader `LineaDeRuptura/EnvironmentWearLit` e instancing:** aplicado a `24` materiales de `Mission01` (`ServiceAsphalt`, `PittedConcrete`, `DistrictConcrete`, `KilnBrick`, `Cargo*`, `OxidizedSteel`, `Fracture*`, etc.) y a `M_IndustrialProps_Atlas.mat` (`_VertexColorStrength = 0.65`) con GPU Instancing activado y textura `Normal`/`AO`/`MetallicSmoothness` reimportadas en su espacio correcto.
3. **Post-procesado URP, SSAO y lluvia optimizada:** activado `UniversalAdditionalCameraData` (`renderPostProcessing = true`, FXAA) en `Main Camera`, enlazado `Global Volume -> VP_Industrial.asset` (ACES, Bloom contenido, ColorAdjustments `postExposure = 0.55`, `contrast = 8`, SplitToning, Vignette `0.18`), calibrada niebla/luz de tormenta e integrado `PF_StormRain.prefab` (`StormRainRig.cs`, <= `400` partículas) con oclusión automática bajo los techos de `Access` y `Gallery` (`RoofCheck: Access=True, Gallery=True, Yard=False, Evac=False`).
4. **Props héroe e Intro con helicóptero:** integrados los `9` props de `IndustrialProps_Kit` (incluyendo sustitución de `4` contenedores focales en el patio por `Prop_ShippingContainer_Hero` y faldones `Prop_FungalFractureSkirt` en entradas fúngicas) con `NavMeshSurface` regenerado (`29/29` spawns válidos). `Intro.playable` actualizado a `8.6 s` en 2 planos (`0..4.6 s` helicóptero `Hero_InsertionHeli` abortando por tormenta bajo lluvia + `4.6..8.6 s` corte limpio al acceso industrial, desactivando el helicóptero por `ActivationTrack`). `CinematicPresenter` actualizado con subtítulos parametrizables y salto manteniendo Espacio/Enter (`0.5 s`).

## Evidencia antes / después y Play Mode

- **Antes:** `Evidence/CAMPAIGN-ENV-01/M01_Before_01_Access.png`, `M01_Before_03_Gallery.png`, `M01_Before_04_Yard.png`, `M01_Before_05_Exit.png`.
- **Después (escena):** `Evidence/CAMPAIGN-ENV-01/M01_After_00_IntroHeli.png`, `M01_After_01_Access.png`, `M01_After_03_Gallery.png`, `M01_After_04_Yard.png`, `M01_After_05_Exit.png`.
- **Play Mode real:** `Evidence/CAMPAIGN-ENV-01/M01_Play_01_IntroHeli.png` (`t=1.6 s`, lluvia activa `272` partículas, `roof=False`), `M01_Play_01b_IntroAccess.png` (`t=6.2 s`, interior seco `roof=True`, `heliActive=False`), `M01_Play_02_YardRain.png` (patio con lluvia y contenedor héroe), `M01_Play_03_ExitNoArch.png` (salida limpia sin arco verde).

## Resultado técnico

- **Console:** `0` errores propios del proyecto.
- **FPS en Play Mode (1280×720 editor):** `166.1–167.2 FPS`.
- **Retorno de control:** `CinematicPresenter.Playing = False`, `CinemachineBrain.enabled = True`, `Hero_InsertionHeli = inactive` al terminar la Intro.
- **NavMesh:** `29/29` puntos de entrada válidos tras reconstrucción.

## Cómo probar (usuario) y pendientes

1. Abrir `MainMenu.unity`, entrar en Play Mode y lanzar Individual -> Nivel 1 («Abrir paso»).
2. Confirmar la Intro de 2 planos (helicóptero en tormenta + corte al acceso) y probar salto manteniendo `Espacio`/`Enter`.
3. Recorrer Acceso (seco bajo techo), Galería (seco bajo techo), Patio (lluvia activa, charcos, contenedores héroe) y Salida (sin arco verde, persiana iluminada en ámbar).
4. Pendiente del usuario: valoración artística del contraste/exposición, sensación de lluvia y aceptación jugada de recorrido completo.
