# V14-FINAL-QA — Validación independiente integral (P1–P4, Pantalla, Nivel 1 base, Espectadores y Auditoría 5 niveles)

Fecha: 2026-12-09
Rama / base: `main` sobre `f456e13`.
Entorno: Unity `6000.5.6f1` (URP `17.5.0`, Photon Fusion `2.1.3`, Coplay MCP `10.3.0`).

## Alcance validado de forma independiente

1. **P1 — Voltereta / Dodge (`PlayerMotor.cs`, `PlayerVitals.cs`, `PlayerPresentation.cs`, `WeaponGrip.cs`, `Player.prefab`, `MannequinGameplay.controller`):**
   - Parámetros verificados en `Player.prefab`: `walkSpeed = 3.2`, `runSpeed = 5.4`, `dodgeSpeed = 8.6`, `dodgeDuration = 0.58`, `dodgeIFrameDuration = 0.26`.
   - Prueba auténtica en Play Mode (`Mission05`) inyectando `PlayerCommand` real vía `LocalInputReader`:
     - `Sprint (0.58 s)`: `2.35 m` desde parado (velocidad crucero `5.40 m/s`, `3.13 m` lanzado).
     - `Dodge (0.58 s)`: `4.65 m`, pico `8.60 m/s`, cola de incorporación `4.77 m/s`.
     - `i-frames` en `t = 0.11 s`: `DodgeInvulnerable = True`, daño recibido tras impacto de `12`: `0.0` (`HP = 100.0`).
     - Cola de rodada en `t = 0.39 s`: `DodgeInvulnerable = False`, daño mitigado `0.6×`: `7.2` (`HP = 92.8`).
   - Revisión visual con skinning real (`0.35 s` y `0.48 s`) en `Rifle`, `Pistol`, `Machete` y `Axe`: todas las armas permanecen acopladas durante el giro y barren limpias al frente por el costado derecho al incorporarse (cero flotación, cero recorte corporal, cero brazos trabados atrás; Regla 17e).

2. **P2 — Velocidad de infectados (`SlowInfected.prefab`, `EnemyAgent.cs`):**
   - `NavMeshAgent.speed` verificado en `3.95 m/s` y `Head hitbox.radius = 0.145 m`.
   - En Play Mode (`Mission05`, `9` infectados activos alertados): velocidades reales medidas `3.83, 3.89, 3.95, 4.01, 4.07 m/s` (siempre `<= 4.07 m/s`, por debajo de los `4.10 m/s` previos).

3. **P3 — Caminata normal `Walk_Loop` + anti-moonwalk (`PlayerPresentation.cs`, `WeaponGrip.cs`):**
   - Caminata normal adelante sin sprint: `state = Walk`, `MoveRate = +1.31`, `vel = 3.20 m/s` (sin desvío a `Jog`).
   - Retroceso apuntando: `state = Walk`, `MoveRate = -1.31`, `vel = 3.20 m/s` (anti-moonwalk intacto).

4. **P4 — Infectados rectos y 5 variantes fúngicas con mayor volumen y contraste (`AnimationLibrary_Standard.fbx.meta`, `EnemyPresentation.cs`, `Tools/Art/build_infected_variants.py`, `Infected_Common.fbx`, `M_Infected_*`, `T_Infected_*`):**
   - En Play Mode (`9` infectados activos repartidos en `Walk`, `RunRush`, `RunRushMirror` y `RunSprint`): desviación `rootVsVelYaw = 0.0°` (máx `-0.2°`), sin carreras en diagonal.
   - Revisión visual en Blender (`Infected_5Variants_BlenderReview.png`) y en iluminación tenue de `Mission05` (`V14_Infected_M05_InGame.png`): complexión humana más robusta, piel/heridas/placas fúngicas legibles y rugosidad por píxel empaquetada en `BaseColor.alpha` (`_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A`) sin brillo artificial en sombra.

5. **Administración de pantalla y ventana redimensionable (`ProjectSettings.asset`, `DisplaySettings.cs`, `OptionsMenu.cs`, `Opciones.prefab`):**
   - `PlayerSettings.resizableWindow = True`, `fullScreenMode = FullScreenWindow`, `defaultScreenWidth/Height = 1280 × 720`, `7/7` escenas activas en `EditorBuildSettings`.
   - En `Opciones.prefab`: `3` pestañas alineadas sin solape (`AUDIO`, `CÁMARA`, `PANTALLA`, `370 × 75` con separación exacta `15 px`), `3` botones de modo (`PANTALLA COMPLETA`, `PANTALLA COMPLETA EN VENTANA`, `VENTANA`), resolución en vivo y `CanvasScaler` en modo `Expand` verificado en las `5` misiones, `MainMenu` y `MissionLoading`.

6. **Nivel 1 incluido por defecto en las 4 clases (`ClassProfile.cs`, `ClassMenu.cs`, `GameSession.cs`, `LobbyRoom.cs`, `LobbyMenu.cs`):**
   - Verificado con `PlayerPrefs` vacío simulado (preservando estado del usuario): `freshLvl = 1`, `TryBuy(op, 1) = False`, `HasMedicalKit = True`, `GrenadierLevels.InitialCharges(0) = 0` (clases no-Granadero siguen sin granadas), `InitialCharges(1) = 1`, `TryPurchase(1, 249) = False`, `TryPurchase(1, 250) = True (2, 0)`.
   - Revisión visual en `ClassMenu` (`V14_ClassMenu_N1.png`): `N1 / ACTIVO`, botón deshabilitado `INCLUIDO`, y compras habilitadas únicamente para `N2/N3/N4`.

7. **Auditoría independiente de los 5 niveles (`Mission01`–`Mission05`) y limpieza de materiales:**
   - Barrido independiente de `CapsuleCast` en `8` direcciones a altura de salto (`+1.12 m`) sobre `934` vértices `NavMesh` alcanzables desde `PlayerStart`: **`0` riesgos reales de caída al vacío** en las `5` misiones y **`0` recogibles bloqueados** por Layer 2.
   - Nota mantenida: `Sp_Vest_4` en `Mission03.unity` sigue en isla `PathPartial` (respaldado por filtro de ruta del `MissionDirector`); candidato trivial para ajuste fino en el pase final.
   - **Defecto detectado y corregido durante auditoría:** revertidos `4` materiales ensuciados por Play Mode (`M_BridgeStatus_Locked.mat` y `M_BridgeStatus_Open.mat`, que habían perdido `_EMISSION`, más `M_VFX_MuzzleCrown.mat` y `M_VFX_MuzzleSpear.mat` por deriva flotante) y retirado `Game/Assets/_Recovery/` autogenerado por el editor.
   - **Console Unity:** `0` errores y `0` advertencias propias (solo los `5` avisos previos `NoSubscription` de `generators.ai.unity.com`).

## Evidencia visual revisada (`Docs/Tests/Evidence/V14_VALIDATION/`)

- [V14_Opciones_Pantalla.png](Evidence/V14_VALIDATION/V14_Opciones_Pantalla.png)
- [V14_ClassMenu_N1.png](Evidence/V14_VALIDATION/V14_ClassMenu_N1.png)
- [V14_Dodge_Rifle_035s.png](Evidence/V14_VALIDATION/V14_Dodge_Rifle_035s.png)
- [V14_Dodge_Rifle_048s.png](Evidence/V14_VALIDATION/V14_Dodge_Rifle_048s.png)
- [V14_Dodge_Pistol_048s.png](Evidence/V14_VALIDATION/V14_Dodge_Pistol_048s.png)
- [V14_Dodge_Machete_048s.png](Evidence/V14_VALIDATION/V14_Dodge_Machete_048s.png)
- [V14_Dodge_Axe_048s.png](Evidence/V14_VALIDATION/V14_Dodge_Axe_048s.png)
- [V14_Infected_M05_InGame.png](Evidence/V14_VALIDATION/V14_Infected_M05_InGame.png)
