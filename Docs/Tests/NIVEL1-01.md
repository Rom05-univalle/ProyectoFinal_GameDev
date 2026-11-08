# NIVEL1-01 — Primer montaje de Abrir paso

Fecha 2026-11-08. H2: MIS-AV-01A, AI-01A. Apoyo a MOV-01C y ANIM-01B. El autor convierte Mission01 en Nivel 1. La llegada se presenta sin explicar el origen del personaje. La introducción enseña el acceso y orienta hacia la compuerta. La salida apunta al corredor de servicio.

- Dos primeras apariciones escalonadas tras z=2.3. Una sale del lado de la partición y la otra detrás de la cobertura oriental. El reintento completo rearma el encuentro. El checkpoint conserva su grupo de etapa. La defensa mantiene sus puntos laterales.
- Infectado a 4.1 m/s. Se conserva el camino mientras su destino siga siendo útil. Infected_Rush_Loop e Infected_Lunge derivan de clips CC0 con offsets de columna, hombro y brazo para una silueta inclinada y asimétrica.
- Voltereta terrestre a 5.4 m/s durante 0.55 s. La animación conserva su duración.
- Intro de 4.8 s y cierre de 4 s con encuadres y subtítulos nuevos. Marco propio Blender reutilizado en la compuerta y la puerta de servicio. Etiquetas uGUI en espacio mundial, luz de entrada y luz verde de salida. Se eligieron módulos para este interior. Terrain queda como opción para un exterior.

## Comprobación

Play Mode Single vía Coplay en Unity 6000.5.6f1. Inicio con cero infectados y control recuperado al acabar intro. Cruce preparado mediante teletransporte: un infectado a los 0.6 s, dos a los 2.1 s. Ambos sobre NavMesh y con Infected_Rush_Loop, velocidades medidas 4.10 y 4.08 m/s. Voltereta de 2.97 m durante la ventana medida. Cierre disparado con Success preparado y cámara a 2.05 m en el plano intermedio. Capturas revisadas de entrada y salida. No se repitió la ruta de defensa completa ni se generó build.

Blender: revisión de forma y wireframe, QA del marco aprobado con 220 triángulos, reimportación FBX de 5.10 × 4.05 × 0.36 m. Biblioteca reimportada con 26 acciones. Unity confirma ambos clips nuevos Humanoid y marco importado a escala. GDD y PDF regenerados, página de decisión revisada.

Prueba del autor: abrir Mission01 en Play, observar llegada, cruzar la abertura, esquivar en espacio despejado, activar la compuerta, resistir y llegar a la puerta verde. Pendientes balance con los enemigos más rápidos, naturalidad de la carrera y del ataque, reintento en una ruta jugada y validación cooperativa con dos procesos. El ajuste local previo de ProjectSettings.asset queda fuera del commit.
