# Interfaz y audio de pre-entrega

9 de diciembre de 2026. Unity 6000.5.6f1, base `9d8e13a`.

## Interfaz

- Protocolo Cuarentena Desgastado en carmesí y gris acero. Rajdhani Bold para títulos, Chivo para cuerpo, grano fino y esquinas en escuadra. Cambios guardados en el menú, carga, las cinco misiones y el prefab de opciones. [Lámina B](Evidence/UI_PROPOSALS/UI_Proposal_B.png).
- La comparación antes y después coincidió para las 33 imágenes con sprites previos, la geometría y los colliders de las cinco misiones, y los parámetros de 1.201 `RectTransform` en siete escenas y el prefab. En Game View se volvieron a comprobar 22 vistas a 1920×1080, 960×540, 1024×768 y 2560×1080. Las 88 combinaciones dieron cero recortes y solapes en las zonas medidas.
- En Play Mode se abrió Clases y se inició Viaducto desde el menú. Se vio el HUD con sus imágenes de armas. Con tres balas apareció «BAJA» en gris acero, y al vaciar cargador y reserva apareció «SIN MUNICIÓN» en carmesí.

## Ajuste del menú principal tras la revisión del autor

- La primera aplicación mantenía en los botones las franjas laterales del menú anterior. Se aplicaron los marcos en escuadra de la lámina B, las etiquetas en Chivo y la tarjeta de nombre en gris. El foco inicial usa esquinas carmesí y flecha, y los estados de puntero y pulsación tienen variantes propias.
- En el menú activo se comprobaron el foco inicial, el desplazamiento al siguiente botón, el puntero, la pulsación y el retorno desde Clases y Opciones. Los cinco botones permanecieron dentro del área visible y cada etiqueta quedó en una línea a 1920×1080, 960×540, 1024×768 y 2560×1080. Se revisaron capturas de Game View a 1920×1080 y 1024×768.

## Acabado de toda la interfaz y foco carmesí

- Los botones, tarjetas y divisores de menú, operaciones, preparación, sala, clases, opciones, carga, HUD, pausa y resultados comparten el acabado de la opción B. Los botones que representan opciones elegidas conservan su selección carmesí aunque la opción quede deshabilitada para evitar repetirla. Se sustituyó el ámbar de foco de los nodos de clase por gris acero.
- En el menú activo se comprobó que el foco carmesí vuelve tras perder la selección y que el estado bajo el puntero también lo muestra. El campo de nombre pudo conservar su propio foco. Las selecciones de dificultad, clase y pestaña de Opciones actualizaron su estilo.
- Se repitieron las 88 combinaciones de Game View en 22 vistas y cuatro resoluciones, sin recortes ni solapes en las zonas medidas. Se revisaron sala y cierre con contenido de prueba. En el Viaducto se verificaron el HUD con los iconos de pistola y machete y el foco carmesí de Continuar en pausa.
- La comparación de las siete escenas y el prefab de Opciones volvió a coincidir para los 1.201 `RectTransform`, 33 imágenes con sprites previos y las huellas de geometría y colisiones.

## Voces

- Tres cortes de dolor de 0,361, 0,333 y 0,251 s y uno de caída de 0,520 s. Mono de 32 kHz, GUID conservados y tono de Unity fijo en 1,00. La nueva muestra se cortó, filtró y niveló a velocidad natural. [Fuente de PlumpDev, CC BY-SA 4.0](https://opengameart.org/content/female-gruntwork-1).
- En Viaducto, un golpe dejó a la médica en 88 de salud y otro la derribó. Se detectaron en reproducción `VoicePainFemale2` y `VoiceDownFemale1` a 1,00. El muestreo del banco devolvió los cuatro clips. Se restauró el perfil previo tras la recompensa de diagnóstico. Queda confirmar el timbre y el volumen frente al resto de la mezcla al jugar.

## Regresión

La comprobación funcional previa cubrió dos clientes, reanimación y gracia, recursos, apertura de compuerta y puente, estadísticas y cierre de campaña, además de 152 rutas de aparición. Este pase repitió la matriz de interfaz y comprobó los cambios de estilo y voz dentro de la misión. [PREENTREGA-01](PREENTREGA-01.md).

La consola mostró cero errores o advertencias del juego y cinco entradas previas `NoSubscription` de Unity AI. Se salió de Play Mode y se restauraron cinco materiales reserializados por Unity durante la comprobación.
