# ART-UG-05 · Guardia de machete y encaje de pistola de Ugeer

Fecha 2026-11-22, America/La_Paz. Revisión de partida `5434c71`. Ajuste de presentación de Médico en Unity 6000.5.6f1.

## Ajustes de agarre

- El machete anterior apuntaba a −8,1° en reposo. `Visual Ugeer` eleva la guardia 45° en `WeaponGrip`. El ajuste deja el ataque y el barrido de `Dodge` a cargo de sus poses existentes.
- La pistola equipada de Ugeer se redujo a 0,86 de su escala y se bajó 29 mm con 9 mm de desplazamiento lateral en los ejes del arma. El guante se ve más alto en la empuñadura. La malla, la boca, el fogonazo y el apoyo izquierdo acompañan el ajuste bajo el mismo nodo.
- El bate mantuvo su guardia. Ya apuntaba arriba a 59,3° en reposo y 42,8° en carrera.

## Play Mode

Se entró desde `MainMenu` como Médico a `Mission01` en individual. Se prepararon armas y se pausaron las oleadas en memoria. Los comandos de diagnóstico entraron por el evento de input de Fusion durante la prueba. Las cámaras temporales tomaron los perfiles y primeros planos.

| Caso | Resultado |
| --- | --- |
| Machete | Punta a 36,9° en reposo, marcha, agachado y marcha agachada. En carrera midió 31,1°. Se observó el ataque con incremento de `MeleeSerial` y la salida de voltereta con el arma delante del cuerpo. [Comparación](Evidence/ART-UG-05/machete-bate.jpg) |
| Bate | Se revisaron el reposo y la carrera. La punta mantiene la diagonal ascendente en ambos casos. [Capturas](Evidence/ART-UG-05/machete-bate.jpg) |
| Pistola | Se revisó el encaje del guante en guardia, apuntado, carrera y recarga. Dos muestras sostenidas con `WeaponFacing = true` midieron un producto escalar boca–objetivo de 1,0000. El disparo incrementó `ShotSerial`. La recarga terminó con el HUD en 12/57. [Primeros planos](Evidence/ART-UG-05/pistola.jpg) · [Cámara sobre el hombro](Evidence/ART-UG-05/disparo.jpg) |

Unity Console devolvió cero errores después de la prueba. Se restauró la clase seleccionada antes de la prueba y el editor quedó en `MainMenu`. [Antes](Evidence/ART-UG-05/before.txt) · [Después](Evidence/ART-UG-05/after.txt)

## Estado de los MCP

- **Coplay**. Hubo un cierre del WebSocket entre el servidor y Unity durante Play Mode. El log registró un fallo de keep-alive y el ping al editor quedó sin respuesta mientras `/health` seguía en `healthy` (10.3.0). Después de salir de Play Mode desde Unity, el panel volvió a mostrar `Session Active (Game)` y Coplay ejecutó una consulta de editor y leyó Console. La espera de compilación también agotó su límite de 60 s en esta revisión. Se confirmó la compilación terminada mediante una consulta posterior. [Configuración del puente](../MCP_SETUP.md)
- **Blender MCP**. Respondió al inicio y al cierre con Blender 5.2.3 y `Ugeer_Medic.blend` abierto.

Para repetir, entra a «Abrir paso» como Médico. Revisa el machete al quedarte quieto, correr y agacharte. Cambia a pistola, apunta, dispara y recarga.
