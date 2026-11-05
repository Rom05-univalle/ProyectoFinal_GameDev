# MVP-FIX-01 - Correcciones de presentación y ciclo de vida

Fecha: 2026-11-05. Responsable: Codex. Unity 6000.5.6f1, Fusion 2.1.3 Build 2390. IDs relacionados: MVP-04/05/07/09/10/11/13/16/18, ANIM-01B, CAM-01A, MOV-01B, NET-02B y REL-01. Son correcciones de los módulos existentes, no cierre automático de sus checklists.

## Defectos y cambios

- Stack del usuario: WorldPickup.IsMedkit -> Label -> SessionPresenter.Update. FindObjects puede devolver un objeto todavía no Spawned o ya Despawned durante ese frame. Ready protege Label, presentación e interacción; se desactiva antes de despawn. Objeto de prueba sin spawn devolvió etiqueta vacía; intercambio real fusil/pistola no reprodujo el error.
- Timeline AnimationPlayableAsset.removeStartOffset=true quitaba la posición inicial de cámara: inicio en origen, intermedio bajo suelo. Se desactiva en Intro/Outro. Evaluación de intro corregida: inicio(7,4,-5), intermedio(5.5,3.4,-2.5). Muestreo runtime: altura 3.97->3.25 y yaw 341.09->343.26 en cinco puntos, sin giro completo. En sesión limpia Playing=false al finalizar y control recuperado. Captura UI confirma vista elevada y subtítulo. Revisar ambos encuadres con el autor.
- Modelos propios: variantes facetadas, cuello más corto y torso central más ancho; originales Rigify intactos. Fuentes, FBX, QA y round-trip Blender en ART-LOWPOLY-01. Un rig, 23 huesos, escala 1 en cada maniquí; biblioteca externa un rig, 53 huesos y 23 acciones. Ambos Avatars propios y Avatar donante válidos en Unity.
- Animaciones: biblioteca CC0 Quaternius Standard, procedencia/versión/licencia en Assets/QUATERNIUS_ANIMATIONS.md. No se atribuyen clips externos al proyecto. Controller de locomoción, máscara/capa de armas e IK de mano izquierda del fusil. Caminar y sprint distintos; sprint libera brazos de la pose de apuntado. Machete usa clip de espada; recarga/curación usan clips genéricos adaptados, sin aceptar aún su calidad final.
- Armas: socket recalibrado desde pose Humanoid; dirección del cañón dot = 0.9899 respecto al frente. Mano izquierda ajustada cerca del receptor del fusil; error medido 0.0336 m. Modelos de armas siguen provisionales.
- Muerte: root Y bloqueada a los pies y sin root motion de desplazamiento; clips no cíclicos. Mínimo de malla al muestrear muerte jugador 0.0058 m; enemigo 0.0084 m. Enemigo permanece 4 s antes de despawn para completar caída. Screenshot enemy-death.png revisado: cuerpo sobre suelo. Esto no valida cualquier pendiente/escalera.
- Machete: daño diferido hasta ventana de impacto, cadencia/velocidad distintas normal/agotado; reset de temporizadores al reintentar. SpawnIndex reiniciado con oleada. No se cambia el contrato de dos espacios.
- Sesión: Shutdown no oculta error de StartSession ni recarga durante Busy. Hallazgo 8 de revisión de Sonnet contrastado con sala inexistente. Revisión completa en MVP-REVIEW-02.md.

## Pruebas controladas

Se usaron comandos suministrados al lector, teletransportes, recursos preparados y enemigos congelados para aislar casos. Nada de esa preparación se guardó como gameplay. No equivale a completar la ruta con teclado/ratón.

| Caso | Observado |
| --- | --- |
| Normal/checkpoint | Recupera salud 73, fusil 7/41, botiquín1, z 14.2; Advance. |
| Difícil | Salud100, pistola, z=-4, checkpoint=false. |
| Éxito preparado/nueva misión | Advance, tres pickups y dos enemigos tras limpiar anteriores. Se preparó Success; no se repitió aguante completo por rutina. |
| Salida/nuevo Single | Runner nulo, Busy=false, sin jugador; segundo Single inicia con jugador. |
| Sala inexistente | No se pudo iniciar: GameNotFound; Busy=false, Runner=null; mensaje conservado. |
| Caminar/correr | Walk a 3.2002 m/s, Run a 5.4005 m/s; capa superior 0 al correr. Captura run.png. |
| Salto por frames | maxY=1.08447, fase aérea verdadera y regreso al suelo. |
| Esquiva por frames | Activa; stamina 100->72; recarga previa verdadera/durante falsa; golpe 10 produce 6 de daño; z=-4->-1.9643 incluyendo frenado. |
| Machete | Muestreo observó salud enemiga 90->30 tras ataques normales y 30->16 agotado; MeleeExhausted=true. El sondeo no aisló un solo golpe normal ni el instante visual de contacto. Revisión humana de esa sincronía pendiente. |

Datos en Evidence/MVP-FIX-01. animation-probe conserva dos muestras iniciales de Walk aún en transición/fin de introducción y un sondeo que no capturó salto. jump.json/jump-trace corresponden a una sesión de diagnóstico inválida por recarga/conexión del editor; no prueban fallo de salto. Resultado válido posterior: movement-frames.json, en sesión limpia sin modificar scripts durante Play. Un sondeo leyó Alive de un enemigo recién despawneado y falló: se corrigió el filtro del sondeo, no el código de producción.

Coplay perdió la sesión durante diagnóstico; se recuperó con Connect en su ventana, sin reinstalar. Scripts temporales de diagnóstico retirados. Compilación/importación explícitas con AssetDatabase.Refresh fuera de Play antes de validar. Console filtrada por LineaDeRuptura: cero errores en última consulta de ese pase; mensajes NoSubscription del paquete Unity AI persisten y no se ocultaron.

## Builds y límites

El autor pidió no construir Windows en cada prueba. Se registra en AGENTS 4 y WORKFLOW. Las comprobaciones anteriores son Play Mode; se solicitó una primera build del gameplay para entrega/red, no builds repetidas por cada caso. Resultado de build y dos procesos en el apartado siguiente.

Pendientes: prueba humana de fluidez/poses/recarga/curación, animación direccional de esquiva, mezcla de apuntado, opciones, QA 720p/1080p y cooperación completa. No cerrar MVP completo, H1-QA o REL-01 solo por este registro.

## Build y dos procesos realizados

Una sola build Windows64 Mono Development de Mission01, job build-bc04b726f7: Succeeded, 161.42 s, 192.36 MB, 0 errores y 500 advertencias. Quince advertencias corresponden al proyecto (API FindFirstObjectByType/FindObjectsSortMode obsoleta en esta versión); 485 al resto de la base. No se hizo una migración de APIs ajena a la corrección ni se ocultaron advertencias. Salida local ignorada: Game/Builds/MVP/LineaDeRuptura.exe. Datos build.json. El código/escena/assets corresponden al commit de estas correcciones; la documentación final se completó después de construir.

Editor Host y ejecutable Client con batchmode/nographics en la misma laptop: dos jugadores, Player:1 con input local y Player:2 remoto. Tras preparar un reintento y congelar enemigos, mover host de (3,0.02,-4) a (3,0.02,-0.81) dejó remoto en (0,0.02,-4), ambos salud 100. Host recogió fusil: quedó Rifle y remoto Pistol; mundo con dos botiquines y pistola recuperable. Al cerrar únicamente el proceso cliente de prueba, host quedó con un jugador/un objeto. Datos network.json.

La primera preparación se hizo tarde y ambos jugadores ya habían muerto; se descartó para comprobar movimiento y se preparó el reintento anterior. Cliente registró advertencias Fusion de buffer de input lleno durante instrumentación/pausas del editor. No se atribuyen a una causa definitiva ni se declara rendimiento de red aceptado. No se comprobó toda la misión/combate desde el cliente ni pérdida del host/PC-laptop. Dos procesos no equivalen a cooperación completa validada.

Ejecutable gráfico abierto a 1280x720: menú, inicio individual, cámara introductoria elevada, retorno a personaje/HUD y disparo por clic observados mediante CUA. No se completó la misión con teclado. Escape no quedó validado mediante pulsaciones automatizadas breves; no se modificó entrada por esa limitación. Se detectó entrada humana durante inspección y se dejó la ventana a su control, sin seguir operándola. Editor quedó fuera de Play, sin compilación y escena limpia en consulta final de ese pase. La partida del ejecutable no se altera desde el editor.

Autorrevisión final: fuentes C#/Python/documentación sin errores en git diff --cached --check dirigido. Diff completo señala espacios finales del serializador Unity en campos YAML vacíos (.meta/controllers/prefabs); se conservan, sin reformatear assets completos. No quedan logs temporales de salto ni componentes de setup. ProjectSettings conserva backend Standalone Mono y precarga de InputSystem_Actions generada por build; referencia resuelta al asset existente. Cambio automático de UnityConnect fue revertido al valor previo, sin ampliar servicios. Consulta de logs de ejecutable gráfico y cliente: cero coincidencias de excepciones C#/InvalidOperationException/NullReferenceException en ese pase. No equivale a cero advertencias ni a prueba exhaustiva.

Corrección dirigida posterior (2026-11-05): EnemyPresentation mantiene locomoción 0.2 s entre desplazamientos de red, evitando reinicios de mezcla Idle/Walk. WeaponGrip no fuerza rotación de muñeca; conserva orientación del clip y posición IK. Compilación sin fallo; comprobación breve Single/Console realizada, sin build ni pruebas exhaustivas. Calidad de muñeca y continuidad de pasos requieren revisión visual delegada en Docs/Tasks/MVP-AG-03.md. El ejecutable anterior no contiene estas dos correcciones; probar en editor. No se añadió carrera al enemigo lento.
