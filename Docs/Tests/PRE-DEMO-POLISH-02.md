# PRE-DEMO-POLISH-02 — Pulido UI, mapa visual de controles, descripciones en porcentaje, sellado de huecos y verificación de reanimación

**Fecha:** 2026-11-26  
**Escenas tocadas:** `Game/Assets/_Project/Scenes/MainMenu.unity`, `Game/Assets/_Project/Scenes/Mission01.unity`, `Game/Assets/_Project/Scenes/Mission02.unity`  
**Scripts tocados:** `ClassMenu.cs`, `GrenadierLevels.cs`, `SessionPresenter.cs`, `OptionsMenu.cs`, `PlayerPresentation.cs`, `PlayerVitals.cs`  
**Asset UI nuevo:** `Game/Assets/_Project/UI/Art/ControlsKeyboardMap.png` (`1440 × 660`, Sprite 2D)  
**Restricciones respetadas:** sin cambios a modelos jugables, rigs ni `WeaponGrip.cs`; sin generar build Windows.

## Resumen de correcciones y mejoras

1. **Menú principal (`MainMenu.unity`):**
   - Los 5 botones de `Home` (`CAMPAÑA INDIVIDUAL`, `CAMPAÑA COOPERATIVA`, `CLASES Y MEJORAS`, `OPCIONES`, `SALIR`) quedaron unificados con anclas proporcionales idénticas (`X = 0.064..0.332`, altura `0.059`, paso `0.080`), franja carmesí lateral, tipografía `BarlowCondensed-SemiBold` a `34 pt`, color `#F5F5F5FF` y márgenes internos idénticos.
   - Evidencia: [UI_Fix_01_MainMenu.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_01_MainMenu.png).

2. **Menú de pausa y panel `Opciones` (`Mission01.unity`, `Mission02.unity`, `SessionPresenter.cs`, `OptionsMenu.cs`):**
   - El botón `Configurar` de pausa mostraba texto gris apagado (`#BAAEB3FF` / `OPCIONES`) aparentando estar desactivado aunque era clicable. Se normalizó a `"Opciones"` en blanco `#F5F5F5FF` con el mismo `ColorBlock`, tipografía y tamaño (`25 pt`) que `Continuar`, `Controles` y `Abandonar misión`.
   - `SessionPresenter.cs` actualiza dinámicamente el subtítulo de pausa (`Mission context`) según `MissionCatalog`: `ABRIR PASO / SECTOR INDUSTRIAL` en `Mission01` y `AVENIDA CORTADA / DISTRITO URBANO` en `Mission02`.
   - `Opciones` (`Opciones.prefab`, diseñado en `1920 × 1080`) se desbordaba en el Canvas `1280 × 720` de misión cortando `VOLVER`, la mitad derecha de los sliders e `Interfaz`. Se escalaron y reposicionaron sus 6 hijos por `2/3` (`0.66667`) manteniendo el fondo oscuro a pantalla completa (`anchorMin=(0,0)`, `anchorMax=(1,1)`), sin romper `MainMenu.unity` ni `Opciones.prefab`.
   - Se protegió `EventSystem.current?.` en `OptionsMenu.Open()` y `Close()` para evitar excepciones si el foco de ventana se pierde brevemente.
   - Evidencia: [UI_Fix_03_PauseMenu.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_03_PauseMenu.png) · [UI_Fix_05_OptionsFit.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_05_OptionsFit.png) · [UI_Fix_06_Mission02Pause.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_06_Mission02Pause.png).

3. **Mapa visual de controles sobre teclado y ratón (`ControlsKeyboardMap.png`):**
   - Generado diagrama táctico propio (`1440 × 660`) con teclado QWERTY completo codificado por color (teal movimiento `WASD/SHIFT/CTRL/ALT/ESPACIO`, carmesí combate `1/2/E/R`, ámbar táctico `ESC/Q/G/H`), ratón ilustrado (`CLIC IZQ`/`CLIC DER`/`MOVER`) y leyenda en 3 columnas alineada con los bindings reales de `LocalInputReader.cs`.
   - Integrado dentro de `Controls guide` (`KeyboardMapDiagram`) en `Mission01.unity` y `Mission02.unity` sustituyendo las líneas de texto plano.
   - Evidencia: [UI_Fix_04_ControlsKeyboard.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_04_ControlsKeyboard.png).

4. **Descripciones de mejoras claras y en porcentaje (`ClassMenu.cs`, `GrenadierLevels.cs`):**
   - Reescritas las 16 descripciones de especialidad eliminando cifras internas crudas (como `14 puntos en lugar de 18` o `48° a 43°`) por porcentajes y efectos objetivos legibles (ejemplo Bombero N1: `"Los ataques cuerpo a cuerpo consumen un 22 % menos de resistencia."`; Fusilero N2: `"Mejora la precisión y el zoom táctico al apuntar con armas de fuego."`; Médico N2–N4: `25 % más rápido`, `+33 % / +55 % de curación`, `reanimación un 50 % más rápida`).
   - Evidencia: [UI_Fix_02_ClassPerks.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_02_ClassPerks.png) · [UI_Fix_02b_BomberoPerks.png](Evidence/CAMPAIGN-ENV-01/UI_Fix_02b_BomberoPerks.png).

5. **Sellado de huecos de techo y perímetro (`Mission01.unity`, `Mission02.unity`):**
   - `Mission01`: sellada la franja abierta de `1.00 m` entre `Access_Roof` (`Z = 35.0`) y la cubierta de Galería (`Z = 36.0`) —correspondiente a la captura reportada por el autor— y la junta frontal sobre `HangarHeader` (`Z = -8.0..-7.0`) mediante sofito de hormigón (`PittedConcrete`) y viga de acero (`OxidizedSteel`).
   - `Mission01`: cerrados los huecos laterales junto a `HangarPierW/E` (`X = ±9.1..±11.9`) y las esquinas SO/SE del helipuerto (`Z = -21.4..-19.1`) con muros perimetrales industriales de `5.0 m` (`Heli_FlankWall_W/E`, `Heli_PerimWall_W/E/S`), faldón de asfalto y fachadas `City_Facade_Apartment`/`Shopfront` continuas en esquinas del helipuerto, salto Galería–Patio y avenida de evacuación.
   - `Mission02`: tapados los techos abiertos de las 3 alcobas del Pasaje Comercial (`Pass_Roof_SAlc`, `Pass_Roof_NAlc`, `Pass_Roof_EAlc`) para eliminar franjas de cielo dentro del pasaje cubierto; verificado el cierre trasero industrial `DESPACHO INDUSTRIAL · SECTOR 01`.
   - Evidencia: [GapFix_01_Z36.png](Evidence/CAMPAIGN-ENV-01/GapFix_01_Z36.png) · [GapFix_02_HeliLeft.png](Evidence/CAMPAIGN-ENV-01/GapFix_02_HeliLeft.png) · [GapFix_03_HeliRight.png](Evidence/CAMPAIGN-ENV-01/GapFix_03_HeliRight.png) · [GapFix_04_HeliBack.png](Evidence/CAMPAIGN-ENV-01/GapFix_04_HeliBack.png) · [GapFix_05_HeliSouthRoof.png](Evidence/CAMPAIGN-ENV-01/GapFix_05_HeliSouthRoof.png) · [GapFix_06_M02Passage.png](Evidence/CAMPAIGN-ENV-01/GapFix_06_M02Passage.png) · [GapFix_07_M02StartBack.png](Evidence/CAMPAIGN-ENV-01/GapFix_07_M02StartBack.png).

6. **Verificación de compañero caído y reanimación (`PlayerVitals.cs`, `PlayerPresentation.cs`):**
   - Confirmado el flujo completo en red en `PlayerVitals.cs`: detección de aliado caído (`!Alive`) a `<= 2.5 m` con línea de visión limpia, aviso en HUD (`"Mantén E · Reanimar compañero (5 s)"` / `2.5 s` con Médico N4), progreso `"Reanimando · X.X s"` y restauración con `35 HP`. Se añadió chequeo defensivo `mission.Object != null` en `TakeDamage`.
   - Mejora visual en `PlayerPresentation.cs` (sin tocar modelos, rigs ni `WeaponGrip.cs`): mientras `vitals.Assisting` está activo, el operador que reanima pasa a postura arrodillada `"Crouch"`, guarda el arma, muestra el botiquín en mano y reproduce la capa superior `"Heal"` en lugar de quedarse de pie con el arma.
   - Nota honesta sobre la animación: el personaje caído usa la pose de cuerpo completo `"Down"` tendido en el suelo y el rescatador reutiliza `"Crouch"` + `"Heal"` + botiquín; como `"Heal"` dura ~2 s y no hace bucle, durante una reanimación de 5 s mantiene su último frame con el botiquín a un costado. Si se requiere un bucle dedicado de asistencia a dos manos, corresponde a una pasada futura de animación en Blender.
   - Evidencia en Play Mode (`Mission01`): [Revive_01_DownedTeammate.png](Evidence/CAMPAIGN-ENV-01/Revive_01_DownedTeammate.png) · [Revive_01b_DownedCloseUp.png](Evidence/CAMPAIGN-ENV-01/Revive_01b_DownedCloseUp.png) · [Revive_02_RevivingAction.png](Evidence/CAMPAIGN-ENV-01/Revive_02_RevivingAction.png) · [Revive_02b_RevivingCloseUp.png](Evidence/CAMPAIGN-ENV-01/Revive_02b_RevivingCloseUp.png).

## Actualización adicional — Colisiones sólidas en props/NavMesh y spawn en 4 niveles anti-estancamiento

- **Colisión de props para jugador e infectados (`Mission01.unity`, `Mission02.unity`):**
  - Añadidos `BoxCollider` en capa `Default` a los props sin colisionador (`8` `Prop_SafetySign` + `4` `Helipad_Beacon_0..3` en `Mission01`; `Origin_SafetySign` + `Origin_DieselGenerator` en `Mission02`).
  - Añadidos `NavMeshModifierVolume` (`Not Walkable`, sin coste de carving en runtime) sobre obstáculos altos (`>= 1.8 m`: contenedores, furgonetas, autobuses, generadores) y balizas de suelo para eliminar islas interiores de NavMesh, más `NavMeshModifier(ignoreFromBuild = true)` en las `6` persianas móviles (`gate`, `yardGate`, `extractionGate` de ambas misiones, manteniendo `NavMeshObstacle(carving = true)` al estar cerradas).
  - Rehorneado `NavMeshSurface` en ambas escenas: `0` props sólidos transitables en su centro, `29/29` spawns válidos en `Mission01` y `29/29` en `Mission02`, y ruta continua `PathComplete` Inicio -> Salida con compuertas abiertas.
  - Verificado en Play Mode (`Mission01`): `Physics.CapsuleCast` bloqueado y hueco NavMesh tallado en `Access_EntrySign`, `Access_GateSign`, `Gallery_PumpASign` y `Yard_EntrySign` (jugador y enemigos rodean el letrero en lugar de atravesarlo).
- **Spawns de infectados en campos abiertos y cooperativo (`MissionDirector.cs`):**
  - Implementada selección en 4 niveles (`TrySpawnWithFallback`):
    1. Nivel 1: fuera de visión de todos los jugadores vivos a `>= 9 m` (primario y luego secundario).
    2. Nivel 2: flancos fuera de visión a `>= 5.5 m`.
    3. Nivel 3 (campo abierto / varios jugadores cubriendo visión): permite spawn visible a `>= 8 m` (hasta `56 m`), puntuando mayor distancia al jugador más cercano y menor alineación con la mira (prefiere bordes periféricos en vez de aparecer en el centro de pantalla).
    4. Nivel 4 (respaldo final anti-estancamiento): visible a `>= 4.5 m` (hasta `56 m`) para garantizar oleadas continuas incluso con `4` jugadores cubriendo todos los ángulos.
  - Verificado en Play Mode (`Mission01`): `10/10` en Patio abierto mirando al frente (`14.9–52.4 m`), `6/6` en Acceso y verificación directa `Tier3(>=8m) = True` y `Tier4(>=4.5m) = True` eligiendo flancos periféricos (`25.3 m`, `22.6 m`).

## Verificación ejecutada y pendiente del usuario

- **Verificado en Play Mode (Editor):** compilación limpia (`0` errores propios en scripts), `MainMenu` (5 botones alineados + `Clases` con porcentajes), `Mission01` (Pausa, `Controles` visual, `Opciones` completo en pantalla, compañero caído y postura de reanimación), `Mission02` (Pausa con contexto urbano y cierre de alcobas).
- **Pendiente de prueba jugable del autor:** recorrer `Mission01` y `Mission02`, confirmar alineación de `MainMenu`/`Opciones`/`Controles` y probar reanimación con dos clientes antes de solicitar la build Windows.
