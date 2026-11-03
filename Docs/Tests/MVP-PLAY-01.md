# MVP-PLAY-01 - Comprobaciones controladas de prototipo en editor

Fecha: 2026-11-03. Agente: Codex. Unity 6000.5.6f1, Fusion 2.1.3 Build 2390. Escena persistente Mission01. Estado: smoke/integración Single parcial; pruebas humanas, build y red pendientes.

## Método y alcance

Se usó Coplay HTTP contra Game, con C# en memoria para inspección y pruebas. El controlador, UI, prefabs y escenas son assets/scripts persistentes; no hay setup runtime. En pruebas se deshabilitó el lector físico y se suministraron comandos de entrada a su campo interno desde el editor. Se usaron teletransportes para preparar posiciones, recursos controlados y congelación de agentes en casos aislados de movimiento/combate; esos controles no se guardaron como gameplay. En la prueba de aguante se mantuvieron navegación, daño y enemigos activos, sin rellenar salud durante su bucle.

## Resultados observados

- Inicio Fusion Single con un jugador, Avatar válido, dos enemigos y tres pickups. Ingreso/salida de Play ejecutados varias veces. No demuestra Host/Client ni propiedad entre dos equipos.
- Carrera movió al jugador de (4,0.10,-4) a (4,0.02,6.64), stamina 71.5625 tras partir de 100. Pausa recuperó 90.15625. Agachado height=1.05; intento de levantarse bajo obstáculo temporal permaneció agachado; fuera pudo levantarse. Esquiva consumió recurso; su ventana breve no se capturó activa en el sondeo. Sin stamina, Dodging=false. Datos movement-probe.json.
- Fusil recogido mediante interacción: equipado Rifle, cargador 30 y pistola recuperable en suelo. Botiquín recogido llevó contador a 1. Con salud de prueba 70, uso manual terminó en 100 y contador 0. Disparo consumió munición, enemigo pasó de 90 a 0; última bala no confirmó hit porque ya estaba muerto. Recarga terminó 30/70, cambio a Machete válido. Ataque agotado ejecutado. Datos combat-probe.json.
- Tras ese caso se ajustó la regeneración durante recuperación de machete y duración/cadencia visual agotada; compilaron y estuvieron presentes en la prueba posterior de misión, pero NO se repitió la comparación específica normal/agotado ni se acepta su game feel.
- Checkpoint activo tras entrada a z=14.2. Configuración controlada: salud 73, fusil 7/41, botiquín 1. Daño 500 produjo Failure/health=0. RPC_Retry restauró Advance, salud73, botiquín1 y fusil7/41 en posición de checkpoint; instantánea probada. No se verificó agotamiento/recurso exacto hasta precisión de tick ni matriz de cooperativo.
- Activación única del mecanismo inició Hold con duración configurada45s. Se ejecutó bucle de movimiento/apuntado/disparo mediante comandos normales alrededor del patio. No se aceleró el temporizador ni se rellenó salud durante aguante. Pasó a Exit con salud76; movimiento por puerta abierta alcanzó Success en (0.56,0.02,28.66). Panel final capturado tras espera de secuencia. Datos mission-probe.json.

## Incidencias corregidas y límites

Acceso a MissionDirector.HardDifficulty inmediatamente después de StartGame falló porque no había terminado Spawned. Se movió configuración a Spawned y se repitió Single: misión válida, enemigos y pickups presentes, ruta de estados alcanzó éxito. No se ocultó fallo con reinstalación o catches silenciosos.

Creación de assets en memoria tuvo un fallo de compilación CodeDom por variable sombreada; se corrigió el nombre antes de ejecutar la edición. No quedaron scripts de setup. Primer render de bloque antiguo vacío se corrigió usando petición URP; ahora screenshots de Play muestran UI real.

Menú en Game View panorámico recortaba elementos inferiores; CanvasScaler se ajustó a altura. Captura inicial menu.png documenta incidencia, revisión 720p/1080p aún pendiente. Gameplay/result revisados visualmente; no se certifican estética o fluidez.

Console final: cinco NoSubscription de Unity AI. Sin errores propios nuevos en la consulta final; no afirmar Console vacía. Editor final fuera de Play, cero runners, Mission01 guardada, compiling/updating=false. No se construyó ni ejecutó Windows build de este gameplay, ni dos clientes; siguen pendientes obligatorios.

GDD/PDF actualizados con instantánea de checkpoint por aclaración del autor; PDF reabierto/render dirigido a páginas10/13 y revisado, sin recortes visibles en esas páginas. No se rehizo revisión completa a tamaño real de todo el PDF.

Autorrevisión del diff por Codex: fuentes/configuración propias y .meta presentes; se conservan vacíos/espacios del serializador Unity en YAML, sin reformatear todo. Revisión de código, reinicios, red y pruebas humanas pendientes detalladas en MVP_RESUME.md. El usuario pidió detener implementación: no ejecutar más gameplay durante cierre.
