# INFECTADO-01 · Infectado Común

2026-11-13, America/La_Paz. ART-01A, AI-01A y ANIM-01A. Base de trabajo `e6e258f`.

## Implementación

- `ArtSource/Characters/Infected_Common.blend` conserva tres mallas, un esqueleto de 23 huesos y cinco acciones editables. El FBX y su atlas de color están en `ArtSource/Exports`. Procedencia en [ASSETS](../ASSETS.md).
- Reciente usa ropa civil azul y brotes pequeños. Esporulado tiene camisa abierta y placas en la cabeza y el brazo. Operario lleva un chaleco de trabajo y placas en hombro y espalda.
- `SlowInfected` activa un solo renderer por ID de Fusion. Las variantes comparten Avatar, material, cápsula y collider de cabeza de 0,185 m. Se conservaron salud, velocidad, daño y autoridad. La reacción visual al disparo se deduce de la caída de salud fuera de la animación de ataque para conservar la lectura del golpe enemigo.
- Idle suma inclinación y respiración. Walk adapta el apoyo al avance nominal de 4,1 m/s. Melee reutiliza el arco de lunge con otra distribución de tiempos y Unity lo espeja en MeleeMirror. Impact dura 0,333 s. Down corrige la altura de la caída con respecto al suelo.

## Comprobaciones ejecutadas

- Blender 5.2.3 LTS en vivo por MCP. Vista frontal, tres cuartos y posterior de las variantes. Se revisaron cinco muestras del ataque en Operario, incluidas la extensión de brazos y la flexión de rodilla.
- `qa_check.py`, perfil `game`, una variante a la vez. Reciente 9.184 triángulos, Esporulado 9.904 y Operario 9.544. Un material por variante, escala unitaria y cero errores de topología, normales, coplanaridad o islas flotantes. Cero vértices sin pesos, sin normalizar o con más de cuatro influencias. Las UV se solapan a propósito para reutilizar los colores del atlas. El punto inferior en reposo de malla queda 16,4 mm bajo el origen y hay una isla interior en Operario.
- Unity 6000.5.6f1, importación por Coplay. Avatar válido y humanoide, tres SkinnedMeshRenderer, cinco clips y material URP/Lit compartido. Compilación final correcta en el árbol local.
- Play Mode desde MainMenu con los botones de Campaña individual e Iniciar misión. En Advance se prepararon tres posiciones de NavMesh, con apariciones mediante `Runner.Spawn` del prefab de la misión. Los IDs 1043, 1044 y 1045 mostraron Reciente, Esporulado y Operario. Los tres tenían 90 de salud. Se observaron Idle, Walk y Melee por nombre de estado. El jugador pasó de 100 a 16 de salud durante los ataques.
- En otra entrada de Campaña individual se inmovilizó temporalmente un infectado a tres metros y se fijó el punto de mira. La ruta Shoot usó colliders reales con 28 de daño base. Se registraron 28 al cuerpo y 56 a la cabeza. Otro disparo no letal activó Impact. Se redujo temporalmente la escala de tiempo para consultar ese estado.
- A corta distancia, la ruta Melee con machete descontó 34 y aumentó ImpactSerial a 1. Se observó Down con salud cero, pero quedó sin aislar la causa de ese último estado. La consulta de Console durante Play Mode devolvió cinco mensajes NoSubscription de Unity AI y ningún error de Animator, Avatar, material ni Fusion.

## Pendientes

- Durante la sesión entraron cambios ajenos de audio al checkout y Play Mode se cerró antes de terminar la secuencia. Quedan por observar MeleeMirror, Impact tras machete, caída completa y lectura visual de las variantes bajo la iluminación de la galería. Falta medir deslizamiento y rendimiento con ocho infectados en Unity.
- Prueba humana y dos clientes (NET-01B / H2-QA). Desde MainMenu, iniciar «Abrir paso», dejar que un infectado ataque dos veces, alternar disparo y machete e inspeccionar la caída. En la galería de bombas, comprobar lectura de las variantes y que ambos clientes ven la misma apariencia por infectado.
