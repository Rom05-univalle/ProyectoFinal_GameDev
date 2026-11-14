# AUDIO-01C · Timbre y cadencia

## Ajuste posterior · botones y volumen

El clic anterior solo actualizaba Click. Los botones también activaban Confirm y Back. Se reemplazaron las tres señales por pulsaciones mecánicas sin notas de 65 ms y se reforzaron el ataque, el cuerpo grave y la cola de pistola y fusil. El máster pasó de −12 a −8,48 dB, equivalente a multiplicar la amplitud por 1,5. Regeneración selectiva con `python Tools/Audio/synthesize_audio.py --controls-and-shots`.

Coplay confirmó el valor del máster y la reproducción de los tres clips con los botones de Campaña individual, Volver e Iniciar misión. Mission01 cargó y se observó un disparo controlado, con cero errores en Console. Queda la escucha del autor y revisar picos de mezcla durante la defensa.

2026-11-14, America/La_Paz. Unity 6000.5.6f1. Se sustituyeron clic, seis voces de infectado, seis variantes de disparo y tres impactos con transitorios y texturas de ruido. Regeneración con `python Tools/Audio/synthesize_audio.py --final-mix`. Git confirmó que Menu y Hover son idénticos a la revisión anterior.

La cadencia por distancia podía adelantar sonidos al ciclo visual. En el avatar de Unity se muestrearon 12 poses por ciclo. Walk_Loop dura 1,333 s y Sprint_Loop 0,667 s. En ambos se observó un pie adelantado y bajo cerca de las fases 0 y 0,5. Las pisadas ahora siguen esas fases y se omiten durante las mezclas. En cuclillas se mantiene 0,78 m por paso.

Unity compiló y entró a Mission01 desde MainMenu por Coplay. Se activaron en fuentes de audio Click, EnemyAttack, Rifle3 y Metal desde la API. Console devolvió cero errores. La prueba de movimiento con entrada simulada no obtuvo muestras de pisadas. Queda verificar la sincronía jugada, arranque y frenado, y escuchar voces y disparos con el combate real. Sin build ni prueba cooperativa.
