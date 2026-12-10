# Validación de pre-entrega

9 de diciembre de 2026. Base `9d8e13a`, Unity 6000.5.6f1.

## Combate y cooperativo

- Host en Play Mode y cliente Windows de diagnóstico. El HUD mostró al compañero caído y su marcador de reanimación. Mantener `E` restauró 35 de salud. Un ataque de 12 durante la gracia dejó 35 y otro después de 1,9 s bajó a 23.
- Un comando de voltereta en suelo plano con resistencia 0 incrementó el contador de fallo y el texto pasó a carmesí. Curar al operador de prueba subió su salud de 38 a 98 y añadió una curación.
- Una pistola con 3 de 12 mostró ámbar. Con cargador y reserva en 0 mostró «SIN MUNICIÓN» en carmesí. El Granadero de Nivel 3 mostró el tiempo de recarga y un pulso blanco al ganar la carga.
- En el Viaducto se prepararon dos defensas breves. El HUD mostró «COMPUERTA ABIERTA · AVANZA» al despejarse la hoja y «PUENTE ABAJO · CRUZA» al quedar transitable el puente. Ambos temporizadores mostraron 3,5 s.
- Un impacto a la cabeza y una baja posterior por daño explosivo contabilizaron un impacto y una baja. `RPC_Retry` puso los contadores y el tiempo a cero. En Mission05 se preparó el éxito para ver el cierre tras la cinemática. Se mostraron las estadísticas, los dos botones centrados y el encabezado de campaña. Se omitió el premio del perfil durante esa prueba.

## Pantallas y navegación

- Disposición de 22 vistas comprobada en Game View a 1920×1080, 960×540, 1024×768 y 2560×1080. Se usaron copias de los Canvas persistentes con cadenas de prueba en las cinco misiones y en menú, clases, sala, opciones y carga. Las 88 combinaciones finales dieron cero recortes de texto o solapes en las regiones comprobadas. Sala y HUD del Viaducto se comprobaron además durante la sesión de dos clientes.
- `Sp_Vest_4` se movió a `(8.00, 0.08, 23.00)`. Las rutas de los grupos de aparición a `PlayerStart` dieron `29/29`, `29/29`, `30/30`, `32/32` y `32/32`.
- La consola conservó cinco entradas previas `NoSubscription` de Unity AI. La comprobación final dio cero errores o advertencias propios.

## Voces

Esta sección registra la prueba anterior. La grabación y configuración vigentes están en [PREENTREGA-ESTILO-01](PREENTREGA-ESTILO-01.md).

Cuatro WAV mono de 32 kHz y GUID conservados. Las duraciones de dolor son 0,359, 0,344 y 0,292 s. La caída dura 0,587 s. Frecuencia fundamental mediana estimada de 213, 208, 188 y 192 Hz respectivamente. Fuente CC0 grabada por Nocturnal_Vanguard (AuraVoice). Queda verificar el timbre y la mezcla al oído durante una partida. [Grabación original](https://opengameart.org/content/female-hurt-grunts-groans).

## Propuestas visuales

Láminas de 1920×1080 generadas por `Tools/Art/generate_ui_proposals.py` con capturas y arte existentes del juego.

| Lámina | Tipografía de títulos | Tipografía de datos y cuerpo |
| --- | --- | --- |
| [A · Bio-Contención Táctica](Evidence/UI_PROPOSALS/UI_Proposal_A.png) | [Barlow Condensed](https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/OFL.txt) | [Barlow](https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/OFL.txt) |
| [B · Protocolo Cuarentena Desgastado](Evidence/UI_PROPOSALS/UI_Proposal_B.png) | [Rajdhani](https://raw.githubusercontent.com/google/fonts/main/ofl/rajdhani/OFL.txt) | [Chivo](https://raw.githubusercontent.com/google/fonts/main/ofl/chivo/OFL.txt) |
| [C · Terminal Clínica de Respuesta](Evidence/UI_PROPOSALS/UI_Proposal_C.png) | [Exo 2](https://raw.githubusercontent.com/google/fonts/main/ofl/exo2/OFL.txt) | [IBM Plex Mono](https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/OFL.txt) |

Las seis familias usan SIL Open Font License 1.1. Se pueden distribuir con el juego acompañadas por sus avisos de copyright y licencia. El autor eligió B con gris acero para los acentos claros. La aplicación y las pruebas posteriores están en [PREENTREGA-ESTILO-01](PREENTREGA-ESTILO-01.md).

## Archivos

- **Escenas.** `MainMenu.unity`, `MissionLoading.unity` y `Mission01.unity` a `Mission05.unity`.
- **Simulación.** `PlayerVitals.cs`, `PlayerMotor.cs`, `GrenadeAbility.cs`, `EnemyAgent.cs`, `MissionDirector.cs`, `MissionCatalog.cs` y `ViaductSequence.cs`.
- **Interfaz.** `SessionPresenter.cs`, `ClassMenu.cs`, `LobbyMenu.cs` y `MissionLaunch.cs`. Nuevo `SquadStatusHud.cs` con su `.meta`.
- **Audio.** Los cuatro WAV femeninos y `Tools/Audio/master_combat_audio.py`.
- **Láminas.** Los tres PNG de la tabla y el nuevo `Tools/Art/generate_ui_proposals.py`.
- **Documentación.** `Docs/STATE.md`, `Docs/ASSETS.md` y este registro.
