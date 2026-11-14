# AUDIO-01C · Timbre y cadencia

2026-11-14, America/La_Paz. Unity 6000.5.6f1. Se sustituyeron clic, seis voces de infectado, seis variantes de disparo y tres impactos con transitorios y texturas de ruido. Regeneración con `python Tools/Audio/synthesize_audio.py --final-mix`. Git confirmó que Menu y Hover son idénticos a la revisión anterior.

La cadencia por distancia podía adelantar sonidos al ciclo visual. En el avatar de Unity se muestrearon 12 poses por ciclo. Walk_Loop dura 1,333 s y Sprint_Loop 0,667 s. En ambos se observó un pie adelantado y bajo cerca de las fases 0 y 0,5. Las pisadas ahora siguen esas fases y se omiten durante las mezclas. En cuclillas se mantiene 0,78 m por paso.

Unity compiló y entró a Mission01 desde MainMenu por Coplay. Se activaron en fuentes de audio Click, EnemyAttack, Rifle3 y Metal desde la API. Console devolvió cero errores. La prueba de movimiento con entrada simulada no obtuvo muestras de pisadas. Queda verificar la sincronía jugada, arranque y frenado, y escuchar voces y disparos con el combate real. Sin build ni prueba cooperativa.
