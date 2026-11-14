# AUDIO-01B · Pisadas, música y reacción a disparos

2026-11-14, America/La_Paz. Unity 6000.5.6f1. Base `ba40c4a`.

- Pisadas espaciales por distancia del infectado en movimiento, con tres variantes de bota y arrastre. Las pisadas se suspenden al aturdirse o morir. El máximo simultáneo de voces de enemigo sube de tres a cinco dentro del pool existente.
- Música original en bucle para menú y defensa. La defensa suma pulso grave y percusión. El ambiente de misión usa aire, resonancia y crujidos, con menor nivel. Hover seco y más discreto.
- Un disparo no letal provoca una inclinación breve del torso sobre la animación base. El cuerpo a cuerpo conserva Impact y las muertes conservan Down. Esta revisión mantiene el cálculo autoritativo de daño, los colliders y NavMesh.

## Comprobación

- Coplay en Play Mode individual desde MainMenu. Se observó Menu reproduciéndose y Mission a 0,48 tras cargar. En una prueba dirigida de PumpHold se observaron Pumps a 0,52, Defense a 0,54 y Mission a 0,48. Se activó Hover por la API y se observó el nuevo clip.
- Se generó un infectado de la misión en NavMesh y se observaron EnemyStep1, EnemyStep2 y EnemyStep3 en sus fuentes. Durante persecución, un daño controlado de 28 pasó la salud de 90 a 62 con Walk activo y sin aturdimiento. No se midió la pose del torso ni se usó un disparo de teclado/ratón en este caso.
- Console solo devolvió NoSubscription de Unity AI. Sin build y sin prueba de dos clientes. Los cambios de esta revisión son de presentación local.

Para revisar, entra desde MainMenu y espera a un infectado en el acceso. Escucha su aproximación, dispara mientras corre y compara con un golpe de bate. Activa la defensa de bombas para escuchar la capa musical con maquinaria y combate. Quedan la escucha del autor, el balance de volumen, revisar el gesto a distancia de combate y evaluar la mezcla con varios enemigos y dos jugadores.
