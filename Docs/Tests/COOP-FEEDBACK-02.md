# COOP-FEEDBACK-02 — Revisión visual, desangrado 60 s + espectador, balance de botiquín y paleta táctica de controles

- **Fecha:** 28 de noviembre de 2026
- **Entorno:** Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`)
- **Build Windows:** No generada (pendiente aprobación visual del autor).
- **Límites respetados:** Sin tocar mallas/rigs de personajes jugables ni `WeaponGrip.cs`.

## Cambios aplicados

1. **Retorno a postura tendida anterior (`Death01`) e inmovilidad al caer:**
   - Revertido `Game/Assets/_Project/Animations/MannequinGameplay.controller` al estado `Down -> Death01` (retirado `DownCrawl` y eliminado el FBX sin uso `Game/Assets/_Project/Animations/DownedCrawl.fbx`).
   - En `PlayerMotor.cs` y `PlayerPresentation.cs`: eliminado el arrastre al caer (`motor.Move(Vector3.zero)` y cápsula estándar), manteniendo las armas ocultas mientras `!vitals.Alive`.

2. **Placa flotante de nombre compacta, translúcida y sin barra roja:**
   - En `PlayerNameplate.cs` y `Player.prefab` (`OverheadNameplate`): retirada la barra lateral roja (`AccentBar`) y la barra de salud; fondo suave translúcido (`rgba(46, 54, 66, 0.34)`), tamaño reducido (`152 × 26` vivo / `152 × 44` caído), escala mundial compacta (`0.0030..0.0074`) y sombra sutil en tipografía para legibilidad sin obstruir el gameplay.
   - Vivo: muestra únicamente el nombre del compañero.
   - Caído: nombre + etiqueta compacta `CAÍDO · XX s` (sin `"NECESITA REANIMACIÓN"`).
   - Eliminado (tras 60 s): placa oculta al no ser reanimable.

3. **Desangrado de 60 s -> muerte definitiva + modo espectador (caído y eliminado):**
   - En `PlayerVitals.cs`: `[Networked] float BleedoutRemaining` (`bleedoutDuration = 60 s`) y `[Networked] NetworkBool Eliminated` (`Downed` / `Dead`).
   - El temporizador corre en `HasStateAuthority` mientras `!Alive && !Eliminated` y se **pausa automáticamente** mientras un compañero está reanimando (`BeingAssisted`). Al llegar a `0 s`, marca `Eliminated = true` y `NearbyCasualty()` deja de permitir reanimación. `Restore()` reinicia ambos estados en reintento/checkpoint.
   - En `ShoulderCamera.cs` y `SessionPresenter.cs`:
     - Estando **caído**, `Clic Izq / Der` permite observar a compañeros vivos (`CAÍDO (XX s) · <Nombre> · Espacio: volver`), `Espacio` devuelve a tu cuerpo y al empezar a ser reanimado la cámara vuelve automáticamente a tu cuerpo.
     - Al **morir tras 60 s (`Eliminated`)**, cambia automáticamente a modo espectador sobre un compañero vivo (`ESPECTADOR · <Nombre> · Clic: cambiar`) con rotación libre del ratón.

4. **Balance de botiquín y curación de Médico:**
   - En `PlayerVitals.cs` y `Player.prefab`: curación base subida de `45` a **`60` HP** (`healAmount = 60`).
   - Bonificación de Médico al curar compañeros (`+15 HP`, `+25 %` sobre base):
     - No Médico (propio o aliado): **`60` HP**.
     - Médico `N0–N2`: **`60` HP** propio / **`75` HP** a un compañero.
     - Médico `N3` (*Cura reforzada*): **`75` HP** propio / **`90` HP** a un compañero.
     - Médico `N4` (*Triaje de campo*): **`90` HP** propio / **`100` HP** a un compañero (y reanimación `50 %` más rápida).
   - Actualizadas las descripciones de Médico `N1–N4` en `ClassMenu.cs`.

5. **Nueva paleta táctica en el mapa visual de controles (`ControlsKeyboardMap.png`):**
   - Retirados el celeste/azul y el naranja amarillento genéricos.
   - Paleta unificada con la dirección visual de Línea de Ruptura: carbón mate (teclas inactivas), **gris acero** (movimiento), **carmesí del juego** (combate e interacción) y **blanco hueso mate** con tinta oscura (equipo táctico y apoyo), manteniendo la rejilla `15.0U` alineada y actualizando leyendas para recarga automática en `R` y cámara espectador.

## Validación ejecutada (Editor único, Play Mode real)

- Compilación C#: `0` errores, `0` advertencias.
- Console en Play Mode: `0` errores propios, `0` advertencias propias.
- Comprobado en vivo en `Mission01`:
  - `PlayerVitals.healAmount = 60`, `bleedoutDuration = 60`.
  - Curación base en vivo: `20 -> 80 HP` (`+60 HP`).
  - Placas compactas sobre compañero vivo (`Carlos`) y compañera caída tendida en `Death01` (`Sofía` / `CAÍDO · 31 s`): [Coop3_01_AliveAndDownedNameplates.png](Evidence/CAMPAIGN-ENV-01/Coop3_01_AliveAndDownedNameplates.png).
  - Modo espectador estando caído (`CAÍDO (26 s) · Carlos · Espacio: volver`): [Coop3_02_SpectatorDowned.png](Evidence/CAMPAIGN-ENV-01/Coop3_02_SpectatorDowned.png).
  - Expiración del desangrado de `60 s` en `Sofía` (`dead = True`, placa oculta) y en jugador local (`0.2 s -> 0.0 s`, `dead = True`, salto automático a `ESPECTADOR · Carlos · Clic: cambiar`): [Coop3_03_SpectatorEliminated.png](Evidence/CAMPAIGN-ENV-01/Coop3_03_SpectatorEliminated.png).
  - Panel `Controles` en Pausa con nueva paleta táctica: [Coop3_04_ControlsTactical.png](Evidence/CAMPAIGN-ENV-01/Coop3_04_ControlsTactical.png).
  - Descripciones de Médico en `MainMenu -> Clases`: [Coop3_05_MedicPerks.png](Evidence/CAMPAIGN-ENV-01/Coop3_05_MedicPerks.png).

## Pendiente para prueba real en multijugador (2+ clientes)

1. Confirmar en 2+ equipos reales el ciclado de cámara espectador entre varios compañeros vivos con `Clic Izq / Der` y retorno con `Espacio` (caído) y automático al iniciar reanimación.
2. Confirmar que tras agotarse los `60 s` de desangrado un cliente queda `Eliminated` (no reanimable por aliados con `E`) y permanece como espectador hasta victoria, derrota o reintento.
3. Confirmar en red la curación de Médico a compañero con `F` (`+75` en `N0–N2`, `+90` en `N3`, `+100` en `N4`) y el bloqueo de pausa del temporizador de desangrado mientras te reaniman.
4. Aprobación visual del autor sobre el tamaño/transparencia final de las placas y la nueva paleta táctica de `Controles`.
