# GAME-FEEL-01 · Disparos, daño y explosiones

## Comportamiento integrado

El lector envía un número de pulsación y el estado físico mantenido. La autoridad consume una pulsación pendiente al gastar un cartucho. Mantener fuego usa los intervalos de la pistola (0,32 s) o el fusil (0,14 s), cuantizados a ticks de Fusion. El giro comprueba el ángulo después de rotar en el tick. La tolerancia de 4° permite seguir blancos móviles. La mira y el raycast siguen indicando la dirección de tiro.

El fogonazo forma un chorro de seis partículas orientadas desde la boca del arma. La trazadora recorre el segmento de tiro. Luz, humo y casquillo acompañan la salida. Los impactos producen dos chorros de icor, esporas y una marca temporal sobre superficies alcanzables. La animación suma una reacción direccional en columna, pecho y cabeza con recuperación de 0,22 s. Los infectados conservan su locomoción. Al morir, once cuerpos y diez articulaciones simulan localmente la caída. La autoridad replica la muerte y la dirección del golpe.

La granada combina destello, bola de fuego, frente circular de polvo, humo ascendente, brasas con colisión, marca de suelo y pulso de cámara por distancia. F8 reduce los efectos de cámara y el destello. Los marcadores diferencian cuerpo, cabeza y baja por color, escala y duración. Un indicador señala el origen del daño. La textura de sangre del HUD aparece por debajo de 85 de salud, se intensifica hasta 5 y retrocede al sanar. Por debajo o igual a 25 se activa el latido.

El banco incorpora cinco muestras por arma de fuego, cuatro pisadas por grupo de marcha, carrera y enemigo, sonido propio del hacha y confirmación local de impacto. Música y SFX son originales. La música de misión cubre los cuatro capítulos, la primera defensa activa su capa y la mezcla reduce temporalmente la música durante disparos y explosiones.

## Pruebas

- Mission04 en Play Mode. La prueba del primer pase recorrió 514 frames en 3,0 s con 16 infectados al final de la muestra. Medición breve en este equipo.
- Anfitrión del editor y cliente Windows en Photon Cloud. Ambos entraron en Mission04. La prueba automatizó el estado listo de ambos participantes. Confirmados dos jugadores en la simulación.
- Entrada controlada en Fusion con dos procesos. Una pulsación de un tick produjo un disparo de pistola. Mantener el fusil durante el barrido de mira produjo fuego sucesivo y descontó nueve cartuchos. Los últimos disparos observados quedaron separados por nueve ticks a 64 Hz. Se probaron entradas de simulación, no un modelo físico de ratón.
- Impacto de pistola en cuerpo en Play Mode. Un infectado pasó de 90 a 62 de salud y devolvió Body. Una segunda prueba dejó 47. En la prueba previa de muerte por explosión el ragdoll recibió impulso y se desplazó. Se observaron 24 partículas de fuego y 64 en el frente expansivo de una detonación.
- Captura revisada del HUD con 21 de salud, centro despejado y texto de misión legible. [Captura](Evidence/GAME-FEEL-01/Salud21.png).
- Para aceptación humana, probar clic individual y ráfaga mientras se sigue un infectado, acertar en cuerpo y cabeza, lanzar una granada cerca de una pared, recibir daño y curarse. Comparar la respuesta visual con F8 en ambas posiciones. Queda pendiente una campaña completa con jugadores en equipos distintos.

La build final Windows x64 terminó con 0 errores y 485 advertencias de shaders. BuildReport atribuye 460 a ConvGeneric y las 25 restantes a shaders Hidden/Sentis.

Entrega `LineaDeRuptura-20261203.zip`, 255.173.233 bytes, 215 entradas verificadas por CRC. SHA-256 `af859dcc5fc1bae733cd9275c87ddc563690985c273abe7d272475e332ffe1cb`. Se extrajo a una carpeta separada y se arrancó el ejecutable con Mission04 en solitario. Fusion registró al jugador local. La integración de combate corresponde a `24e195f`. La build incluye el estado local de campaña y sala presente al exportar.

---

## GAME-FEEL-02 · Explosión tipo bombona, fogonazo 3D, arco direccional, ping táctico, números de daño y voces humanas (2026-12-03)

### Alcance integrado sobre `main` (respaldo previo `5a4f9b6`)

- **Explosión masiva tipo bombona (`MegaExplosionFx.cs`, `GrenadeMegaBurst.prefab`, `GrenadeProjectile.cs`, `EnemyAgent.cs`, `EnemyPresentation.cs`):** radio de onda elevado a `4.6 m`, sistema separado del proyectil (`6.5 s` de vida) para evitar cortes prematuros, núcleo de ignición rápido (`0.095 s`), bola de fuego turbulenta multicapa (`FireballMain` + `FireballPlume` vertical de combustible en tono oro-naranja fundido sin tinte rosado), anillo supersónico 3D de onda expansiva (`VFX_ShockwaveRing.fbx`), columna masiva de humo carbón (`MushroomSmoke`), `64` chispas rebotantes (`ShrapnelSparks`), luz dinámica `56` / `26 m`, cráter de chamuscado persistente (`5.4 m`, `18 s`), impulso ragdoll amplificado (`8.5–16.5 m/s` con elevación y giro) manteniendo los 11 cuerpos locales y audio `GrenadeBurst.wav` remezclado de `2.85 s`.
- **Fogonazo 3D volumétrico y balística (`MuzzleFlashRig.cs`, `MuzzleFlashRig.prefab`, `PlayerPresentation.cs`):** mallas 3D creadas en Blender 5.2.3 LTS (`VFX_MuzzleFlash_Rifle.fbx` con lanza frontal + gases laterales de freno de boca + corona; `VFX_MuzzleFlash_Pistol.fbx`), texturas HDR nítidas (`T_MuzzleSpear_HDR.png`, `T_MuzzleCrown_HDR.png`), retirada del fogonazo plano difuso legado, luz dinámica de boca, chispas estiradas (`T_SparkStreak.png`), humo de pólvora, casquillos 3D giratorios (`VFX_ShellCasing.fbx`) y trazadora HDR.
- **Cuerpo a cuerpo visceral y headshots melee (`PlayerCombat.cs`, `SlashArcFx.cs`, `SlashArcFx.prefab`, `CombatImpactFx.cs`, `CombatParticles.prefab`, `ImpactMarks.cs`):** detección de golpe a cabeza cuerpo a cuerpo (`1.65×` de daño, `CombatImpact.Head`), estela curva 3D (`VFX_SlashArc.fbx` / `T_SlashArc.png`) que vira a carmesí intenso al cortar carne, chorro arterial amplificado en cabeza/baja, piscina doble de marcas de impacto (`scorchPool` + `bloodPool` con `T_BloodDecal.png`) y `MeleeSlashHit.wav` + `Headshot.wav`.
- **Borde de heridas refinado + arcos direccionales curvos + números de daño y micro-barras (`DamageFeedbackHud.cs`, `DamageFeedback.prefab`, `InjuryBorder.png`, `T_DamageArc.png`):** `InjuryBorder.png` (`1920 × 1080`) redibujado con superelipse suave al `8–11 %` exterior del borde y gamma arterial oscura (sin pliegues de esquina, centro y HUD despejados). Eliminado el rectángulo plano de `24 × 4 px`; sustituido por `3` arcos curvos carmesí (`T_DamageArc.png`, Sprite `512 × 256`) que rotan respecto a la cámara en vivo hacia cada atacante más destellos periféricos sutiles por flanco. Añadidos números flotantes agrupados (blanco normal, carmesí negrita en críticos/cabeza, naranja ardiente en explosiones) y micro-barras temporales sobre infectados dañados recientemente.
- **Marcador táctico en red (`PlayerCombat.cs`, `PlayerCommand.cs`, `LocalInputReader.cs`, `TacticalPingHud.cs`, `TacticalPingOverlay.prefab`, `SessionPresenter.cs`):** marcado con `V` o clic medio (`MMB`) sincronizado vía Fusion (`PingSerial`, `PingKind`, `PingPosition`, `PingTargetId`, `PingLabel`, `PingTimer`). Sigue en vivo a infectados (`INFECTADO · XX m`) y se oculta automáticamente al morir el objetivo; marca suministros y ubicaciones (`AQUÍ · XX m`). Acortada la pista inferior del HUD a `1/2 arma · R recargar · V marcar · Esc menú` sin solapar `H BOTIQUINES`.
- **Cámara visceral respetando Opción A y `F8` (`ShoulderCamera.cs`):** sacudida rotacional con trauma Perlin, retroceso de cabeceo/guiñada por arma, pulso de impacto melee, onda expansiva por distancia (`<= 24 m`) y sacudida al recibir golpe, atenuados con `F8` (`ReducedEffects`) y sin modificar la guardia anti-pared.
- **Voces humanas de operadores y mezcla (`SoundBank.cs`, `IndustrialSoundBank.asset`, `PlayerAudio.cs`, `GameAudio.cs`, `GameAudio.prefab`, `IndustrialMix.mixer`):** `42` clips de voz humana diferenciados entre operadores masculinos (Granadero, Fusilero, Bombero) y femenino (Médico/Ugeer) para dolor, caída, avance/oleada, recarga, granada, baja, marcado y curación, más `6` SFX renovados (`67/67` `AudioCue` verificados en `SoundBank.TrySample`). Pool ampliado en `GameAudio.prefab` (`22` voces 3D / `6` UI) y margen de mezcla ajustado en `IndustrialMix.mixer` (`Master -2 dB`, `SFX -2.5 dB`, `UI -4.5 dB`, `MusicAmbience -7 dB`) conservando los `4` parámetros expuestos de `OptionsMenu.cs`.

### Evidencia técnica verificada en Play Mode (`Mission04`, 2026-12-03)

- **Blender QA (`qa_check.py --profile game`):** `5/5` mallas VFX (`VFX_MuzzleFlash_Rifle`, `VFX_MuzzleFlash_Pistol`, `VFX_ShellCasing`, `VFX_SlashArc`, `VFX_ShockwaveRing`) aprobadas con `0` errores.
- **Unity Console y compilación:** `0` errores propios y `0` advertencias propias en compilación y ejecución completa de `Mission04` (solo `5` avisos previos `NoSubscription` del servicio externo `generators.ai.unity.com`).
- **Audio:** `48/48` WAV nuevos/actualizados en PCM mono `DecompressOnLoad`; `67/67` entradas válidas en `IndustrialSoundBank.asset`; `10` señales de voz/SFX reproducidas en Play Mode sin referencias nulas.
- **Capturas verificadas visualmente en Play Mode (`Mission04`, `148–171 FPS` durante detonación + ragdolls):**
  - Fogonazo 3D fusil + luz dinámica + pista inferior sin solape: [MuzzleFlash_Rifle.png](Evidence/GAME-FEEL-02/MuzzleFlash_Rifle.png) · [MuzzleFlash_Pistol.png](Evidence/GAME-FEEL-02/MuzzleFlash_Pistol.png)
  - Borde de heridas refinado con `21` de salud: [InjuryBorder_21HP.png](Evidence/GAME-FEEL-02/InjuryBorder_21HP.png)
  - Arcos direccionales curvos carmesí (`T_DamageArc`) + destello lateral: [DamageArc_Directional.png](Evidence/GAME-FEEL-02/DamageArc_Directional.png)
  - Ping táctico `INFECTADO · 5 m` + números de daño + micro-barra (confirmado `activePingSlots = 0` tras abatir al objetivo): [TacticalPing_And_DamageNumbers.png](Evidence/GAME-FEEL-02/TacticalPing_And_DamageNumbers.png)
  - Golpe cuerpo a cuerpo a cabeza (`75.9` daño), estela 3D carmesí `SlashArcFx`, charco de sangre y marcador X de cabeza: [MeleeHeadshot_BloodSlash.png](Evidence/GAME-FEEL-02/MeleeHeadshot_BloodSlash.png)
  - Explosión bombona (bola de fuego + chispas + ragdolls en vuelo `97!/105!/98!`, y columna de humo carbón a `148–171 FPS`): [GrenadeMegaBurst_Fireball.png](Evidence/GAME-FEEL-02/GrenadeMegaBurst_Fireball.png) · [GrenadeMegaBurst_SmokeRagdoll.png](Evidence/GAME-FEEL-02/GrenadeMegaBurst_SmokeRagdoll.png)

### Pendiente para prueba humana

1. Probar en `Mission04` (y una misión previa) el tacto de disparo de pistola y fusil, ráfaga, retroceso y fogonazo 3D.
2. Lanzar granadas con Granadero (`Q`) cerca de grupos de infectados y validar tamaño visual, audio y vuelo de ragdolls.
3. Probar golpes cuerpo a cuerpo a la cabeza (machete/bate/hacha), estela 3D y números de daño/micro-barras.
4. Probar marcado táctico con `V` y clic medio sobre infectados, suministros y suelo (y comprobar visibilidad en cooperativo entre 2 clientes Photon).
5. Dejarse golpear desde distintos ángulos y bajar salud `< 25` para evaluar arcos direccionales, borde de sangre y voces humanas (probando un operador masculino y Médico/Ugeer femenino), además de `F8` (efectos reducidos).
