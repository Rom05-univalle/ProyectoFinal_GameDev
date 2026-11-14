# AUDIO-01A · Audio de «Abrir paso»

Fecha local 2026-11-13. Unity 6000.5.6f1, Fusion 2.1.3, Play Mode individual y Coplay MCP. Base de integración `c95ba80`. Clips [originales del proyecto](../ASSETS.md).

## Configuración

- El prefab `GameAudio` está en MainMenu, MissionLoading y Mission01 para permitir probar cualquiera de las escenas. El servicio conserva las camas entre escenas y usa fundido al entrar en Mission01. Cada escena tiene un AudioListener.
- `IndustrialMix` expone `MasterVolume`, `MusicAmbienceVolume`, `SFXVolume` y `UIVolume`. Snapshot inicial en −12, −9, −10 y −10 dB respectivamente. Las opciones del usuario se integrarán con ACC-01A.
- `IndustrialSoundBank` contiene 42 señales con rangos de volumen y pitch. Los efectos 3D usan 14 fuentes logarítmicas preasignadas, con un máximo de tres para infectados. Cada infectado retrasa su siguiente respiración de 3,5 a 6,5 segundos y limita la reacción de impacto a una cada 0,38 segundos.
- Fusion publica resultados de presentación desde la autoridad. El audio usa cambios de estado y seriales de combate, salud e interacciones. El impacto de superficie en cuerpo a cuerpo usa un raycast aparte del volumen de daño. Checkpoint y resultados derivan de datos replicados de misión.

## Comprobado

- 54 WAV de 32 kHz y 16 bits, cuatro importados en streaming Vorbis. Se verificaron canales, duración y ausencia de saturación en los WAV. Pico máximo de archivo de −0,92 dBFS. Suite de equipo con el SDK incluido en Unity, 21 casos y 195 comprobaciones.
- MainMenu y preparación recorridos con los eventos uGUI. Fuentes activas para hover, clic, volver y confirmar. Entrada a Mission01 desde MissionLoading.
- Secuencias de prueba dirigidas que enviaron `PlayerCommand` por Fusion en Play Mode. Se observaron clips de caminar, correr, agacharse, saltar, aterrizar, voltereta, disparos de pistola y fusil, tres fases de ambas recargas, clic vacío, machete, bate, headshot, impacto en cuerpo y superficie, daño, crítico, caída, curación, reposición con E, despliegue con G y recogida.
- Se prepararon posiciones, munición y blancos mediante Coplay. Se acortaron temporalmente las esperas de compuerta, bombas y extracción para comprobar checkpoint, maquinaria, defensa, victoria y derrota. Se observaron respiración, alerta, ataque, impacto y caída de infectados.
- Prueba de carga con ocho infectados adicionales y refuerzos activos, máximo de 16 infectados vivos. Se observaron 12 voces de mundo simultáneas y tres voces de infectados. El mayor pico muestreado durante esa secuencia fue 0,06025 de escala completa (−24,4 dBFS). La lectura de 256 muestras por canal en el hilo principal es una comprobación dirigida y su cobertura depende de la frecuencia de muestreo del editor.

## Prueba del autor y NET-01B

1. Abrir MainMenu e iniciar campaña individual. Revisar continuidad entre preparación, MissionLoading e intro. Escuchar la transición del ambiente de calle a las bombas y el retorno al menú.
2. Probar ambos disparos y recargas. Escuchar diferencia de cuerpo y cola entre armas, impacto de cabeza frente a cuerpo y contacto del machete o bate en paredes. Repetir durante PumpHold.
3. Probar E en estación y recogibles, G para desplegar, H tras daño, y derrota o extracción. Revisar fatiga, inteligibilidad de señales, balance y verosimilitud de las voces sintetizadas.
4. En NET-01B iniciar host y cliente desde la misma revisión por el cambio del esquema de Fusion. Alternar disparo, impacto y recarga en ambos sentidos. Comprobar audio posicional, tiempo de reacción y ausencia de duplicados, además de los eventos de etapa y checkpoint.

## Revisión final · 2026-11-14

Las pruebas dirigidas corresponden al recorrido anterior a la integración carmesí. Se corrigieron el registro del servicio al recargar scripts y la lectura de estado al cerrar Fusion. Falta repetir el flujo combinado con Coplay y comprobar el retorno al menú después del cierre de sesión.
