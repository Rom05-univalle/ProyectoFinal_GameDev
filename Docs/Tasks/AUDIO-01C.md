# AUDIO-01C · Clics, infectados, disparos y pisadas del jugador

2026-11-14, America/La_Paz. Implementado. Consulta las comprobaciones y pendientes en [AUDIO-01C](../Tests/AUDIO-01C.md). Base jugable `8aa7545`.

## Escucha del autor

- Conservar la música del menú y el hover actual. Los clics aún suenan demasiado sintéticos o retro.
- Revisar las voces de los infectados. El sonido sintetizado de monstruo resulta poco convincente. Revisar también las señales al disparar. En Play Mode, aislar arma, fogonazo sonoro e impacto para identificar qué capa molesta.
- Las pisadas del jugador en cuclillas se perciben sincronizadas. Al caminar se oyen demasiado rápido y al correr también, con menor gravedad. Corregir primero la caminata y conservar la referencia en cuclillas.

## Verificación para continuar

- Empezar por `PlayerAudio.cs`, que emite pisadas según distancia, y contrastar Walk y Run con el contacto real de los pies en el Animator. Medir antes de ajustar. Revisar arranque, frenado y transiciones para evitar pasos extra.
- Revisar `IndustrialSoundBank.asset`, `GameAudio.cs`, `EnemyAudio.cs` y `Tools/Audio/synthesize_audio.py` para ubicar clics, voces y capas de disparo. Comparar los sonidos en la misma escena y a volumen similar.
- Probar desde MainMenu en Play Mode. Comparar hover y clic, caminar, correr y agacharse, escuchar al infectado acercarse y disparar a cuerpo y superficie. Registrar lo comparado y dejar la aceptación sonora al autor.

Los hallazgos iniciales de sincronía y timbre vienen de la prueba del autor.
