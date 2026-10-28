---
name: gamedev-game-feel
description: Ajusta locomoción, cámara sobre el hombro, animación y feedback audiovisual. Usar al implementar o evaluar cómo se siente una acción de gameplay autorizada.
---

Parte de la acción solicitada y del GDD. La referencia de cámara es World War Z: encuadre sobre el hombro y acercamiento al apuntar. Esto no decide enemigos, realismo ni escala de hordas.

## Ajuste perceptible

Reproduce el fallo actual: retraso, corte, deslizamiento, pérdida del objetivo o falta de confirmación. Compara antes/después en la misma situación al ajustar un grupo coherente de parámetros.

En locomoción revisa arranque/frenado, diagonales, giro, aire/suelo y velocidad frente a animación. En apuntado revisa transición de encuadre/FOV, sensibilidad, paredes, cruce entre cámara y cañón y objetivos cercanos. La modalidad de esquiva sigue pendiente de prueba comparativa del autor.

En animación revisa blends, interrupciones y prioridades, pies, capas de torso y poses de armas. Decide root motion o movimiento simulado según autoridad; no uses ambos para desplazar al personaje. Comprueba licencia, rig y avatar de clips humanoides antes de integrarlos.

Combina sonido, animación y señales visuales con funciones claras. Shake, blur y destellos deben poder reducirse cuando se introduzcan; evita efectos por rutina. No pauses simulación global o tiempo de red para un hit stop local.

## Red y aceptación

Separa respuesta visual local de resultado autoritativo; evita duplicar sonido, retroceso o impacto al recibir confirmación. Comprueba dos clientes cuando cambie ese comportamiento. Define una prueba jugable breve y registra solo lo ejecutado. Compilar no demuestra fluidez o comodidad; la revisión del autor queda como prueba humana.
