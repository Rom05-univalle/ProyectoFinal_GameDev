# Línea de Ruptura

## Documento de diseño del juego - versión 0.3

Proyecto académico: ProyectoFinal_GameDev. Fecha del diseño: 29 de octubre de 2026. Actualización técnica: 2 de noviembre de 2026. Decisiones de juego actualizadas: 6 de diciembre de 2026.

Documento de diseño vigente para revisión del autor y del docente. El título es provisional. Las secciones distinguen requisitos, propuestas y valores por probar. El estado de implementación y de pruebas se mantiene en Docs/STATE.md.

## Resumen ejecutivo

Línea de Ruptura es una propuesta de campaña cooperativa de acción 3D para Windows. Sus misiones encadenan desplazamientos entre lugares, objetivos, puntos de control y momentos de aguante. El equipo abre camino, resiste cuando la situación lo exige y alcanza el destino del capítulo. Entre misiones desarrolla personajes, habilidades y perks persistentes.

El avance por mapas y la progresión constituyen el eje del juego. La extracción aparece ocasionalmente como objetivo o cierre de una misión; las expediciones de recuperación son variantes secundarias. No se fija una proporción numérica ni una cantidad de capítulos antes de medir el prototipo y revisar la rúbrica. La primera misión debe demostrar avance y aguante, sin depender de transportar una carga o activar una extracción. Se priorizan personajes y enemigos humanoides.

La referencia principal de jugabilidad indicada por el autor es World War Z: cámara sobre el hombro que se acerca al apuntar, acción cooperativa, continuidad de animaciones y objetivos encadenados. No se adoptan por ello zombis, su escala de multitudes, armas concretas ni un acabado fotorrealista. La ambientación global sigue abierta. La primera misión, «Abrir paso», transcurre en un complejo industrial. El juego no depende de una historia larga, un mundo abierto continuo ni generación procedural completa.

## Índice

1. Estado del diseño y requisitos.
2. Visión, público y pilares.
3. Estructura de una partida.
4. Controles, movimiento e interacción.
5. Campaña, misiones y cierres.
6. Operadores, especialidades y equipamiento.
7. Combate, enemigos y cooperación.
8. Progresión, economía y guardado.
9. Mundo, niveles y contenido.
10. Dirección artística, animación y sonido.
11. Interfaces, accesibilidad y game feel.
12. Multiplayer y decisiones técnicas.
13. Alcance, producción y uso de IA.
14. Validación, riesgos y decisiones abiertas.
15. Referencias y cambios.

## 1. Estado del diseño y requisitos

### 1.1 Cómo interpretar este documento

- **Confirmado:** restricción o preferencia aceptada por el autor.
- **Base v0.3:** propuesta operativa para poder evaluar y descomponer el juego. Puede cambiar después de la revisión; no debe interpretarse como una aprobación individual de cada detalle.
- **Por validar:** valor de balance, rendimiento o alcance que necesita medición.
- **Opcional:** ampliación que no debe implementarse hasta comprobar tiempo y valor.

Las identificaciones entre corchetes permiten relacionar diseño y tareas. Modificar un sistema requiere actualizar su sección y los criterios afectados. La documentación de proceso vive fuera del GDD; este documento explica principalmente el juego.

### 1.2 Requisitos confirmados

- [REQ-01] Juego 3D multiplayer para Windows, desarrollado en Unity 6 con versión fija en ambos equipos.
- [REQ-02] Producto completo: flujo de inicio a fin, animaciones, interfaces cuidadas y game feel.
- [REQ-03] Rejugabilidad y contenido suficiente para jugar durante al menos un día. La interpretación y la evidencia exigida por el docente están pendientes.
- [REQ-04] No pertenecer a la categoría infinite runner.
- [REQ-05] Uso de IA durante el desarrollo y trazabilidad del trabajo realizado con los agentes.
- [REQ-06] Desarrollo individual con Codex y Antigravity, alternando PC y laptop.
- [REQ-07] Priorizar humanoides, avance cooperativo por mapas, puntos de aguante y progresión persistente con perks.
- [REQ-08] Cámara en tercera persona sobre el hombro inspirada en las referencias visuales aportadas por el autor, con acercamiento suave al apuntar.
- [REQ-09] Incluir agacharse, salto y esquiva en el diseño de la primera versión; validar su respuesta y sincronización desde el controlador inicial.
- [REQ-10] Campaña centrada en recorridos de avance y aguante, con puntos de control. Las extracciones son ocasionales y la recuperación es secundaria; no deben dominar la campaña.
- [REQ-11] Sala inicial mediante menú. La visualización de personajes queda aplazada en el primer incremento. Refugio jugable y zona de práctica son ampliaciones.
- [REQ-12] Priorizar animaciones fluidas y game feel; incluir combate cuerpo a cuerpo con arma equipable, primero machete. Mantener progresión y equipo permanente entre misiones; las consecuencias económicas de la derrota requieren decisión.
- [REQ-13] Poder jugar solo; bots aliados por evaluar, sin depender de ellos.
- [REQ-14] Historia breve con inicio/cierre y algunas escenas básicas.
- [REQ-15] Equipo inicial elegible y hallazgos de armas; desbloqueos mediante moneda jugando, sin microtransacciones.
- [REQ-16] Cada personaje tiene especialidad y habilidades propias; perks concretos pendientes.
- [REQ-17] Recorridos: checkpoints en normal y reinicio completo de misión en difícil cuando todo el equipo cae.

No está confirmado que el trabajo requiera IA generativa dentro del ejecutable. La propuesta usa agentes en producción; el comportamiento de enemigos forma parte del gameplay y se implementaría con lógica local.

Entrega confirmada: martes 1 de diciembre de 2026. Revisiones: martes y jueves. Dedicación humana orientativa: al menos unas diez horas semanales, variable; no equivale a trabajo automático sin supervisión. Historia breve con escenas básicas, según la entrevista.

### 1.3 Ficha de la propuesta

| Campo | Base v0.3 |
| --- | --- |
| Género | Acción cooperativa de campaña por etapas, avance y aguante |
| Perspectiva | Tercera persona sobre el hombro, con acercamiento al apuntar |
| Plataforma | Windows, teclado y ratón |
| Jugadores | De 1 a 4 por sala. Validación inicial de red con 2. |
| Duración de misión | Objetivo de 15-25 minutos, por validar |
| Estructura | Sala, misión/equipo/perks, avance y aguante, destino final, resultados |
| Estilo | 3D estilizado de complejidad moderada; URP |
| Tono | Suspense industrial; intensidad de terror por decidir |
| Modelo | Entrega académica; sin monetización ni compras reales |

La tercera persona fue elegida por el autor. Las distancias, FOV, sensibilidad y tiempos de transición deben probarse; no se deducen de las capturas como valores exactos.

## 2. Visión, público y pilares

### 2.1 Fantasía del jugador

Ser parte de una cuadrilla competente que entra en lugares hostiles, resuelve problemas bajo presión y vuelve mejor preparada. La diversión surge de tomar decisiones y coordinarse, además de combatir.

### 2.2 Público y experiencia buscada

Público objetivo provisional: jugadores de PC que disfrutan sesiones cooperativas cortas o medianas, progresión persistente y tensión durante una campaña de alcance acotado. La clasificación por edad no se fija hasta decidir violencia, lenguaje y temática. No se propone gore explícito en la primera versión.

### 2.3 Pilares

- [PIL-01] **Cooperación activa:** avanzar, defender y resolver objetivos juntos permite cubrirse, auxiliarse y completar tareas bajo presión.
- [PIL-02] **Ritmo y decisiones:** alternar avance, interacción, aguante y reagrupación; alcanzar el destino de cada misión. Las extracciones ocasionales y los desvíos deben servir a ese ritmo.
- [PIL-03] **Preparación que cambia opciones:** progresar permite actuar de otras formas; no solo aumentar números.
- [PIL-04] **Acciones claras y satisfactorias:** movimiento, interacción, impactos y resultados comunican lo que ocurre.

Cada función nueva debe apoyar al menos un pilar. La rejugabilidad no depende únicamente de que haya varios jugadores.

### 2.4 Historia [NAR-01]

El autor confirmó historia breve que conecte misiones, con inicio y cierre, contexto de personajes/diálogos y algunas escenas básicas. Evitar muchas cinemáticas. Propuesta de alcance: presentación breve de situación, mensajes contextuales y cierre que muestre la consecuencia. Usar cámara y animaciones existentes cuando sea posible. Cantidad y contenido dependen de ambientación y elenco; la regla para saltar escenas en cooperativo se define al implementarlas. El prototipo puede usar texto provisional mientras se valida gameplay.

## 3. Estructura de una partida

### 3.1 Ciclo principal [LOOP-01]

Sala -> elegir misión, personaje, perks y equipo -> iniciar misión -> avanzar por sus objetivos -> completar cierre/salida o fracasar -> recibir resultado -> mejorar preparación.

La campaña encadena misiones con una continuidad narrativa breve. Dentro de cada mapa se avanza desde un punto inicial a un destino, alternando tramos de combate, interacción y aguante. Los checkpoints normales permiten retomar el recorrido; en difícil se reinicia la misión completa al caer todo el equipo. La distribución exacta de capítulos sigue abierta. Recuperación y extracción se intercalan ocasionalmente, sin desplazar este ciclo principal.

La portada presenta los modos y el acceso a Clases y mejoras. Operaciones reúne la lista y la ficha de misión. Preparación individual muestra la clase equipada y permite cambiarla. La sala cooperativa muestra cuatro plazas, elección propia y estado listo. Cada pantalla interior tiene fondo independiente de la portada. La campaña individual conserva su pantalla de carga. Un refugio explorable, campo de práctica y animaciones de gesto son ampliaciones.

### 3.2 Estados [FLOW-01]

- Inicio: menú, opciones y perfil local.
- Sala: crear o unirse, elegir personaje con su especialidad propia y equipamiento, marcar listo.
- Carga: transición con estado visible y explicación breve del contrato.
- Misión: etapa actual, objetivos y estado compartidos.
- Cierre: extracción en los contratos que la requieren, o cumplimiento de la etapa final en recorridos.
- Resultados: éxito, fracaso o abandono; desglose de recompensas.
- Preparación: comprar, equipar, repetir o salir.

El anfitrión inicia cuando todos están listos. La propuesta actual no permite incorporarse una vez iniciada la misión. Cancelar una carga o perder la conexión produce un mensaje claro y una ruta de vuelta al menú.

### 3.3 Una sesión ilustrativa

Dos jugadores preparan sus personajes, perks y equipo para Abrir paso. Salen de un acceso seguro, atraviesan un tramo hostil y alcanzan un punto de control. Activan un mecanismo para abrir la siguiente ruta y resisten mientras termina. Después se reagrupan y avanzan hasta el punto de enlace que cierra el capítulo. Un desvío de suministros es opcional. En resultados revisan progreso y opciones de mejora antes de la misión siguiente. «Abrir paso» es la primera misión jugable. Quedan la aceptación del recorrido completo y el balance con el autor.

## 4. Controles, movimiento e interacción

### 4.1 Movimiento [MOV-01]

Caminar, correr, agacharse, saltar, esquivar, orientar cámara y apuntar forman parte del alcance inicial del controlador. La aceleración y el frenado deben dar respuesta rápida sin cambios bruscos de animación. El controlador supera pequeños desniveles; salto y esquiva no deben atravesar paredes ni salir del área jugable. Se probará una voltereta evasiva con desplazamiento corto y consumo de stamina, cancelación de recarga y reducción parcial de daño durante el desplazamiento. Correr y atacar cuerpo a cuerpo también consumen stamina. La stamina se regenera tras dejar de correr, esquivar o atacar durante una pausa. Sin stamina, correr y esquivar quedan bloqueados hasta recuperar la necesaria; el machete permite golpes más lentos y débiles. Costes, pausa, regeneración, penalizaciones y porcentaje de protección requieren prueba; no se aprobó invulnerabilidad.

Agacharse cambia altura y animación; comprobar espacio sobre el personaje antes de levantarse. El salto necesita despegue, fase aérea y aterrizaje legibles, sin cortes bruscos. La esquiva cancela recarga; interrupciones de apuntado e interacción siguen pendientes de concretar al probar el controlador. El escenario inicial debe permitir evaluar estas acciones, no impedirlas por falta de espacio.

### 4.1.1 Cámara sobre el hombro [CAM-01]

En movimiento normal, el personaje queda desplazado a un lado del encuadre y se conserva visibilidad del entorno. Al apuntar, la cámara se aproxima al hombro y reduce el campo visible mediante una transición suave de posición y/o FOV. Al soltar, vuelve suavemente al encuadre normal. La referencia aportada muestra al personaje a la izquierda de pantalla; cambio de hombro y zoom configurable permanecen abiertos.

Evitar atravesar paredes, ocultar la mira detrás del personaje o disparar a través de obstáculos cercanos al cañón. Comprobar cámara al agacharse, saltar, esquivar, transportar y usar cuerpo a cuerpo. Priorizar respuesta y visibilidad sobre vibración o balanceo excesivos. Ofrecer sensibilidad ajustable e inversión vertical. No se adopta root motion para el desplazamiento de red antes de comprobar su integración.

Decisión consolidada (2026-12-02, `CAMERA-WALL-GUARD-01` y `MISSION03-03`): contra paredes y rincones de `90°`, la cámara mantiene alineación exacta de puntería sin giro oblicuo automático, permanece estrictamente dentro de la geometría navegable (`[DefaultExecutionOrder(-50)]`, sondeo diagonal desde la cabeza, corte de `Damping` junto a muros y guardia post-Cinemachine con `SphereCast`/`CheckSphere`) y aplica **Opción A** (ocultado local mediante `ShadowCastingMode.ShadowsOnly` bajo `0,46 m`, restaurando sobre `0,54 m` y conservando visibilidad normal para aliados en red) para garantizar cero pantallas negras, cero exploits y cero recortes internos de cabeza/arma. En escaleras y pendientes, la física de locomoción evita lanzamientos espurios cuesta arriba y pérdida de contacto cuesta abajo al correr (`Shift`), preservando intactas las animaciones de salto y caída real.

### 4.2 Asignación inicial [INPUT-01]

| Acción | Entrada vigente |
| --- | --- |
| Moverse | WASD |
| Cámara y apuntado | Ratón |
| Correr | Shift izquierdo |
| Agacharse | Ctrl izquierdo |
| Saltar | Espacio |
| Esquivar (voltereta) | Alt izquierdo |
| Apuntar / disparar o cuerpo a cuerpo | Botón derecho / izquierdo |
| Cambiar de arma (ranuras 1 y 2) | 1 / 2 |
| Interactuar y reanimar aliado caído | E |
| Recargar (manual; automática al vaciar cargador) | R |
| Botiquín propio (o aliado cercano si salud completa) | H |
| Curar directamente a aliado herido con tu botiquín | F |
| Desplegar caja de munición (Fusilero) | G |
| Granada de Granadero (mantener arco, soltar lanzar) | Q |
| Alternar cámara espectador al caer o morir | Clic izquierdo / derecho (Espacio volver si caído) |
| Menú de sesión, controles y opciones | Escape |

Las asignaciones son propuestas. Evitar que una misma entrada provoque acciones incompatibles. El soporte de mando es opcional; navegación y feedback de teclado/ratón son obligatorios.

### 4.3 Interacción [INT-01]

Una interacción muestra objetivo, acción, disponibilidad y progreso. Las acciones prolongadas se cancelan al alejarse, quedar incapacitado o soltar la entrada. Recibir daño interrumpe reparación y reanimación en la propuesta actual; esta regla se evalúa para evitar frustración.

Si dos jugadores intentan recoger el mismo objeto, la autoridad acepta una sola operación. El otro recibe un estado actualizado, sin duplicar el objeto. La interacción no depende únicamente del texto o del color del marcador.

### 4.4 Transporte [INT-02]

Solo en misiones que incluyan transporte, la carga se representa como un objeto visible. Este sistema secundario no es requisito de la primera misión de avance y aguante. Solo un jugador lo lleva; se puede soltar para combatir o pasarlo a un compañero. Reduce movilidad y bloquea el arma principal. El objeto nunca puede quedar irrecuperable fuera del área jugable: una recuperación controlada por autoridad lo devuelve a un punto válido si cae fuera del nivel.

## 5. Campaña, misiones y cierres

### 5.1 Tipos [MIS-01]

| Contrato | Objetivo principal | Cooperación | Riesgo opcional |
| --- | --- | --- | --- |
| Recuperación | Obtener y extraer una carga | Escoltar al transportista y abrir acceso | Recuperar una segunda carga |
| Restablecimiento | Activar sistemas en secuencia | Reparación y protección | Reactivar un terminal secundario |
| Contención | Neutralizar una amenaza o dispositivo | Identificar, asegurar y defender | Asegurar un depósito adicional |
| Reconocimiento | Escanear puntos y recuperar datos | Cubrir rutas e interacciones | Investigar un punto peligroso |
| Recorrido por etapas | Avanzar, defender un punto y alcanzar la etapa final | Reagruparse, cubrir accesos y moverse juntos | Desvíos o suministros compatibles con la secuencia |

Los recorridos por etapas son la estructura principal. Restablecimiento, contención y reconocimiento pueden aparecer como objetivos dentro de esos recorridos, sin requerir modos separados. Recuperación y extracción quedan como variantes ocasionales, a incorporar después de validar la misión principal. No se promete una cantidad de mapas ni un porcentaje de extracciones. Se revisará la secuencia de campaña para evitar repetir el mismo cierre.

### 5.2 Estado y generación controlada [MIS-02]

Una definición de contrato referencia sector, objetivos compatibles, recompensas y nivel de amenaza. La ruta principal y sus puntos se diseñan manualmente; las variantes opcionales se seleccionan entre combinaciones compatibles, cuando se implementen. No se genera un mundo completo ni se sortean objetivos imposibles de alcanzar.

Estados mínimos: preparado, activo, etapa completada, cierre habilitado, finalizado o fallido. Solo las misiones que la usen añaden extracción disponible. Un evento de objetivo ya procesado no puede pagar dos veces. Los objetivos opcionales son independientes del éxito principal y aparecen identificados como tales.

Para recorridos, añadir etapa actual y condición de transición: llegar a un punto, resolver interacción, defender durante un tiempo o asegurar la salida. Cada etapa declara victoria, fracaso y si exige presencia del equipo. No usar siempre la misma cuenta regresiva. El ejemplo del autor de defender cinco minutos expresa la mecánica; la duración real se medirá, sin fijarla para todas las defensas.

### 5.3 Amenaza [MIS-03]

Un nivel de alerta de 0 a 3 controla la presión. Reparaciones ruidosas, combate e incidentes pueden aumentarlo. El jugador recibe una señal visual y sonora antes de una escalada. Existen límites de enemigos activos y pausas; no se propone una aparición infinita sin control.

Los modificadores iniciales candidatos son baja visibilidad, sistemas inestables y patrullas reforzadas. Cada uno debe cambiar una decisión concreta. Aumentar únicamente la salud enemiga no cuenta como una nueva variante significativa.

### 5.4 Extracción de contratos de recuperación [EXT-01]

Estas reglas son una propuesta para expediciones de recuperación. No se aplican automáticamente a todos los recorridos ni definen pérdida de equipo permanente. Para recorridos, el cierre depende de la última etapa; se aplican checkpoints en normal y reinicio de misión en difícil; intentos y recursos restaurados siguen abiertos.

Al completar el principal se habilita una zona de extracción señalizada. Un jugador activa la salida y comienza una cuenta regresiva propuesta de 20 segundos. El equipo puede cancelarla antes del cierre. Solo extraen quienes permanecen dentro de la zona al finalizar; la interfaz identifica quién falta.

La carga principal debe estar dentro del área. Dejarla atrás impide el éxito del contrato aunque un jugador logre salir. Para cobrar la recompensa principal debe extraer al menos un jugador con la carga. Los jugadores vivos fuera del área se consideran abandonados y no extraen su inventario de misión.

La salida anticipada sin completar el principal se realiza en esa misma zona, con confirmación compartida de lo que se perderá: paga solo suministros extraídos y no concede la recompensa de contrato. La disponibilidad y conveniencia de esta opción se revisarán durante el prototipo.

### 5.5 Nivel 1: Abrir paso [MIS-AV-01]

Duración objetivo solicitada por el autor: 10–15 minutos por misión. El tiempo depende de combate, exploración y recuperación. Se mide en partidas completas antes de cerrar el balance.

- Acceso industrial. El personaje aparece dentro del complejo. La introducción presenta la primera compuerta y orienta al jugador. Avanzar, activar el mecanismo y sobrevivir mientras se abre.
- Galería de servicio. Llegar a dos bombas separadas por la distribución de la sala. Restablecer A, arrancar B y aguantar la puesta en marcha que abre el patio. Los refuerzos pueden llegar hasta agotar el temporizador cuando hay espacio y una entrada válida fuera de vista.
- Patio de carga. Rodear contenedores y coberturas, llegar al control de despacho, resistir durante la apertura y alcanzar el punto de evacuación.
- Las apariciones se buscan detrás de cobertura o fuera del ángulo de visión, a distancia del equipo. Las raíces fúngicas señalan zonas de ingreso. Los enemigos conservan un recorrido físico desde esos puntos.
- «Abrir paso» mantiene refuerzos durante los trayectos y concentra los grupos más grandes en las defensas temporizadas. La salud más baja entre los jugadores vivos y la caída de un compañero reducen la presión. Cada etapa tiene una cadencia y un límite simultáneo que se ajustan en pruebas.
- Checkpoints normales en acceso, galería y patio. Conservan instantánea de llegada y reinician los objetivos de la etapa. Difícil reinicia la misión.
- El cierre de «Abrir paso» exige que el equipo vivo cruce la persiana de despacho y llegue al punto seguro. La persiana aísla el patio y cualquier infectado que haya cruzado debe ser abatido antes del cierre narrativo. Resultados y progreso enlazan con preparación para la siguiente misión según las tareas de progresión.

Criterios: viable con una persona y comprobada con dos clientes; etapa y objetivos compartidos; avance, aguante y llegada distinguibles; checkpoint normal y reinicio difícil verificados; éxito/fracaso y recompensa única; una nueva partida limpia el estado de la anterior. Un desvío opcional no bloquea el recorrido.

La antigua propuesta Recuperar núcleo [MIS-REC-01] se conserva como variante secundaria futura de recuperación con transporte y extracción, fuera de la primera misión. No se implementa por conservar su identificador histórico.

### 5.6 Continuidad de campaña: Niveles 2, 3, 4 y 5 (cierre de campaña)

La campaña encadena sus `5` capítulos hacia el **Laboratorio Norte** y su extracción final manteniendo continuidad diegética directa y permitiendo pasar al siguiente capítulo desde la pantalla de victoria sin abandonar la sesión Photon, conservando las armas, munición y suministros equipados del capítulo anterior (`NextMission` carryover):

- **Nivel 2 — «Avenida cortada» (`Mission02.unity`):** arranca saliendo por la persiana `DESPACHO INDUSTRIAL` del cierre de Nivel 1 hacia calles urbanas cortadas bajo lluvia (`3` sectores en L/S: avenida con tráfico bloqueado, pasaje comercial cubierto con subestación y plaza de la estación) y cierra descendiendo por la persiana `METRO · LÍNEA NORTE`.
- **Nivel 3 — «Línea subterránea» (`Mission03.unity`):** continúa desde las escaleras húmedas tras la persiana sellada `METRO · LÍNEA NORTE` sin lluvia interior (`3` sectores / `3` aguantes: vestíbulo y taquilla, corredor técnico y subestación de vías con módulos `PowerA`/`PowerB`, y andén principal con tren héroe articulado). Al finalizar el aguante final se abren las puertas corredizas del vagón central, el escuadrón aborda y el tren acelera por el túnel norte hacia el siguiente destino.
- **Nivel 4 — «Viaducto roto» (`Mission04.unity`):** arranca con el mismo tren emergiendo del túnel norte sobre un cañón fluvial canalizado al amanecer dorado con llovizna residual (bastiones macizos de hormigón descendiendo al río, presa hidroeléctrica río abajo, acantilados basálticos con pinares y ribera urbana lejana) y frenando ante el tramo colapsado del viaducto (`3` sectores en S / `3` aguantes `60 / 80 / 95 s`: andén del viaducto junto al tren, torre de señalización de `2` niveles reales con pasarela elevada `+3,60 m` y bahía cubierta inferior, y puente basculante motorizado de `26 m` sobre el canal navegable que desciende en tiempo real hasta la esclusa blindada exterior del Laboratorio). Al cruzar y sellar la esclusa con luz clínica blanca, la compuerta interior enlaza directamente con el Nivel 5.
- **Nivel 5 — «Núcleo del laboratorio» (`Mission05.unity`):** capítulo de cierre de campaña que arranca dentro de la esclusa interior descontaminada (`3` sectores en S / `3` aguantes `60 / 80 / 95 s`): (1) Esclusa interior y Ala de Triaje con paneles clínicos, arcos de descontaminación y primera brecha fúngica; (2) Galería de Cultivo de `2` plantas (`Y = 0,0` y `+3,60 m`) con `4` cilindros monumentales intactos y fracturados, pasarela de observación superior para descargar datos de biocontención (`PowerA`) y purga del núcleo central (`PowerB`); y (3) rampa cubierta hacia la Azotea y Helipuerto `H` bajo cielo matutino despejado, donde el escuadrón transmite la baliza de extracción y resiste mientras el helicóptero (`Hero_ExtractionHeli`) desciende sobre la pista para sellar el helipuerto y despegar sobre el cañón cerrando el arco iniciado en el Nivel 1.

## 6. Operadores, especialidades y equipamiento

### 6.1 Separación de sistemas [CHAR-01]

El autor eligió personajes con especialidad y habilidades propias. Cada personaje referencia su conjunto de habilidades/perks; no se puede asignar cualquier especialidad a cualquier personaje. Equipamiento es otro sistema: armas/herramientas elegidas o encontradas, con restricciones por clase pendientes. Las variantes cosméticas no implican habilidades nuevas. Esta decisión reemplaza la propuesta anterior de operador y especialidad independientes.

El juego sigue a un elenco de personajes humanos. Durante el prototipo se usó un maniquí provisional. Los cuatro operadores ya tienen apariencia propia. El combate con armas sigue siendo la acción central. La sección 6.2 describe el elenco actual y la sección 8 describe su progresión.

### 6.2 Especialidades [CLASS-01]

Los cuatro operadores tienen apariencia fija y selección libre en sala (autoasignación diversa al entrar, cambio libre entre los 4 participantes sin bloqueo y acceso directo a Clases y mejoras sin abandonar la sala). Cada árbol tiene cuatro niveles acumulativos. Los cuatro pueden activar los objetivos y evacuar en individual desde nivel cero.

| Clase | N1 | N2 | N3 | N4 |
| --- | --- | --- | --- | --- |
| Granadero | Una granada inicial | Dos iniciales | Repone una cada 120 s hasta tres | Interrumpe 1,15 s a los infectados alcanzados |
| Médico | Un botiquín inicial | Cura en 1,5 s | Restaura 75 propio / 90 a aliado | Restaura 90 propio / 100 a aliado y reanima en 2,5 s |
| Fusilero | Recarga un 25 % más rápida | FOV de 43° al apuntar | Dos cajas iniciales de dos usos | Fusil inicial con 30/90 y machete |
| Bombero | Coste cuerpo a cuerpo de 14 de estamina | Voltereta por 22 | Regenera 27,5 por segundo en reposo | Hachazo con estamina de 64 de daño |

Granadero mantiene Q para ver el arco y suelta para lanzar. La cobertura protege a los infectados y la explosión respeta a los aliados. En N3 y N4 empieza con dos cargas y la reposición se detiene al llegar a tres. En Normal recupera las cargas y el tiempo guardados. Difícil reinicia con la dotación de su nivel.

### 6.3 Equipamiento [GEAR-01]

El autor eligió equipo inicial elegible y armas adicionales en el mapa. El progreso permite abrir opciones iniciales mejores con moneda del juego, sin microtransacciones. Las armas exclusivas por clase siguen abiertas; no se confirma que encontrar un arma implique desbloqueo permanente. Se confirman dos espacios compartidos entre armas de fuego y cuerpo a cuerpo. Granadero, Médico y Fusilero empiezan con pistola y machete. En N4, Fusilero sustituye la pistola por el fusil. Bombero empieza con pistola y hacha de rescate equipada. Un fusil se encuentra cerca del inicio para sustituir una de las dos armas. No existe un tercer espacio exclusivo para cuerpo a cuerpo. Recoger un arma reemplaza la equipada; la sustituida queda en el suelo y puede recuperarse. La selección de equipo permanece en el alcance. Reparación, escaneo y ayuda médica siguen como herramientas candidatas, sin aprobar implementación.

Decisión del autor del 2026-11-10. El bate es otra arma recogible desde el banco inicial. Pistola, machete, bate y hacha son Tier 1 en la primera prueba del Bombero. El fusil y las armas superiores que se incorporen son Tier 2. Tier 3 queda por confirmar. El HUD identifica arma equipada, tier, cargador, reserva y los dos espacios. La munición se repone mediante estaciones fijas y cajas que despliega el jugador. Las granadas usan cargas de la habilidad del Granadero, independientes de las ranuras y de las cajas de munición.

Cada jugador puede llevar dos armas Tier 1 o una Tier 1 y una Tier 2. Si ya lleva un arma Tier 2, puede recoger otra al seleccionar el espacio donde lleva la primera. Al cambiar, el arma sustituida queda en el suelo con su munición. Si selecciona el otro espacio, el HUD indica cómo cambiar y el objeto sigue disponible.

Las mejoras deben ofrecer intercambios: más capacidad frente a recarga lenta, mayor alcance frente a manejo reducido, o herramienta especializada frente a menos usos. No se incluyen rarezas aleatorias, cientos de piezas, inventario por cuadrícula ni fabricación extensa en la base.

## 7. Combate, enemigos y cooperación

### 7.1 Combate [COM-01]

El combate usa apuntado, disparo, recarga, munición, salud y cuerpo a cuerpo. La autoridad valida impactos y daño. El tirador puede recibir feedback visual inmediato, pero la confirmación de daño depende del resultado autorizado. Fuego amigo desactivado inicialmente como propuesta. Se confirma arma cuerpo a cuerpo equipable para combatir; primero un machete, con alcance medio y ataques relativamente rápidos. Sus ataques consumen stamina; valores, combos y bloqueo siguen pendientes. La captura con motosierra es una referencia, no una selección obligatoria de arma.

Los disparos a la cabeza hacen más daño. Ambos golpes cuerpo a cuerpo provocan reacción de impacto, interrumpen el ataque del infectado y lo desplazan. El machete hace más daño con un empuje menor. El bate inflige 30 puntos de daño con stamina y 15 sin ella. Aplica más empuje y aturdimiento que el machete, con desaceleración al final del desplazamiento. Las cifras siguen sujetas a balance jugable.

### 7.1.1 Cuerpo a cuerpo [COM-02]

Incluir al menos una acción cuerpo a cuerpo con anticipación, ventana de impacto, reacción y recuperación claras. Evitar daño repetido al mismo objetivo por múltiples detecciones de un solo golpe. Definir alcance y colisiones en autoridad, sincronizar la acción y conservar respuesta local. Los ataques cuerpo a cuerpo consumen stamina. Costes, combos, bloqueo y armas especiales quedan pendientes; no se presuponen.

El diseño debe permitir reconocer ataque, ventana de reacción y resultado. La dificultad aumenta mediante colocación, cooperación enemiga y presión de objetivos, además de ajustar valores. La predicción y compensación de latencia concretas requieren un prototipo de Fusion.

### 7.2 Arquetipos humanoides [AI-01]

| Arquetipo | Comportamiento | Lectura y respuesta |
| --- | --- | --- |
| Patrullero | Vigila, investiga estímulos y persigue | Rutas observables y señal de detección |
| Hostigador | Ataca a distancia desde posiciones limitadas | Preparación de disparo reconocible y cobertura |
| Interventor | Avanza para presionar a quien repara o transporta | Silueta distinta y aproximación anunciada |

Primer enemigo confirmado para el MVP: infectado humanoide resistente inspirado en The Last of Us, con persecución más rápida y ataques de brazos amplios. Un golpe cuerpo a cuerpo que conecte durante la preparación puede interrumpir su ataque. Origen de la infección, aspecto y valores de ataque siguen abiertos. Los arquetipos de la tabla son propuestas para contenido posterior; no se exige implementar sus comportamientos en este primer enemigo. Otros enemigos podrán compartir rig y clips si comunican su función.

Estados mínimos: patrullar, investigar, perseguir, atacar, reaccionar y morir. Navegación y decisiones autoritativas evitan que cada cliente simule un enemigo distinto. No se requiere aprendizaje automático.

### 7.3 Salud e incapacitación [COOP-01]

Cada operador puede llevar dos botiquines. `H` aplica cura propia (o a un aliado herido cercano si el operador está al `100 %` de salud) y `F` cura directamente a un aliado herido usando tu botiquín. Balance vigente (`COOP-FEEDBACK-02`): la cura base tarda `2 s` y restaura `60` de salud (`75` cuando un Médico cura a un aliado; Médico N3 restaura `75`/`90` y N4 `90`/`100`, con tope `100` y velocidad `1,5 s` desde N2). Recibir daño, disparar o esquivar cancela el uso. Los aguantes completados conceden un respiro táctico de `14 s` para curar, recargar y reanimar.

Un operador con salud cero queda caído e inmóvil (`Death01`) con temporizador de desangrado de `60 s` (pausado mientras un aliado lo reanima) y placa superior compacta translúcida (`CAÍDO · XX s`). Un aliado vivo a `2,5 m` o menos, con línea de visión, puede mantener `E` durante `5 s` (`2,5 s` con Médico N4) para devolverle `35` de salud; el reanimador queda inmóvil mirando al caído sin poder disparar. Si expira el desangrado, el operador pasa a estado eliminado hasta el cierre o reintento. Tanto caído como eliminado puede alternar cámara espectador sobre aliados vivos. La caída de todo el equipo termina el intento: en Normal se recupera la instantánea personal del checkpoint; en Difícil se reinicia la misión.

### 7.4 Comunicación [COOP-02]

Marcadores contextuales de objetivo, peligro, ayuda y extracción. Los estados esenciales deben entenderse sin voz externa. Chat de voz integrado es opcional; no bloquear la entrega por no implementarlo.

## 8. Progresión, economía y guardado

### 8.1 Progresión [PROG-01]

El saldo y las mejoras pertenecen al personaje jugado. Las cuatro clases pagan 150, 250, 350 y 450 puntos en orden. El total por árbol es 1.200. Con victorias de 200 puntos y saldo inicial cero se alcanzan los niveles tras 1, 2, 4 y 6 misiones. El menú permite inspeccionar cualquier nodo y confirmar la compra del siguiente nivel.

### 8.2 Economía [ECON-01]

Una victoria paga 200 puntos en ambas dificultades a cada participante vivo al presentarse el resultado. Si el operador sigue caído, cobra según la etapa de su caída. La derrota usa el mismo baremo personal. Abandonar, desconectarse o cerrar el juego antes del resultado paga cero. El recibo del intento evita repetir el pago al volver a mostrar el resultado.

| Etapa alcanzada | Puntos |
| --- | --- |
| Acceso, defensa de compuerta, cruce | 10, 25, 45 |
| Bomba A, bomba B, defensa de bombas | 60, 75, 90 |
| Patio, defensa de salida, evacuación o sellado | 110, 130, 150 |

Al reintentar desde un checkpoint, las derrotas sucesivas pagan el avance adicional por encima del máximo personal ya reconocido. Una victoria posterior concede sus 200 puntos. Un reinicio completo abre un intento desde cero.

### 8.3 Guardado [SAVE-01]

El perfil local versionado debe conservar saldos, niveles y desbloqueos por personaje, además de equipamiento y opciones. Guardar al confirmar compras y resultados, con escritura que evite dejar un archivo parcial y una copia de recuperación. Un archivo inválido debe producir una recuperación explícita.

Cada equipo conserva su perfil de juego local. Sincronizar el repositorio de desarrollo no sincroniza partidas del jugador. Guardado en nube, cuentas propias, economía segura contra trampas y progreso cruzado quedan fuera del alcance base.

Un identificador de resultado permite evitar aplicar dos veces la misma recompensa en el flujo normal de sesión. Esto no convierte el guardado local en un sistema resistente a manipulaciones o fallos distribuidos.

## 9. Mundo, niveles y contenido

### 9.1 Estructura [LVL-01]

Mapas delimitados conectados como capítulos de campaña. Predominan recorridos de avance/aguante con checkpoints según dificultad y un destino final; las variantes ocasionales de recuperación ofrecen entrada, carga y extracción. Se priorizan puntos reconocibles y recorridos útiles sobre un mapa vacío de gran tamaño.

Objetivo de entrega propuesto: un conjunto visual modular y hasta tres sectores, si el calendario lo permite. El mínimo jugable completo se define por un sector pulido que soporte el ciclo; no se lo considera automáticamente suficiente para el requisito de duración.

### 9.2 Sectores candidatos

- Depósito: enseña transporte, visibilidad y rutas alternativas.
- Planta de energía: combina reparación, accesos y exposición.
- Laboratorio: ofrece recorridos más tensos y datos opcionales.

Son nombres funcionales provisionales. No se producen tres colecciones artísticas independientes. Los módulos se reutilizan con distribución, iluminación y objetivos distintos.

### 9.3 Rejugabilidad [CONTENT-01]

Combinar sectores compatibles, contratos, puntos de objetivos, amenazas y equipo. La selección debe asegurar accesibilidad de objetivos y suministros mínimos. Un cambio cosmético de contrato no se cuenta como una misión nueva.

La progresión abre nuevas opciones y dificultades. Los modificadores cambian decisiones: rutas con energía inestable, visibilidad limitada o patrullas en accesos alternativos. El contenido opcional debe competir con recursos, salud y alerta.

### 9.4 Requisito de un día [CONTENT-02]

Pendiente de definición con el docente. Si significara 24 horas efectivas, expediciones de 20 minutos exigirían unas 72 partidas sin contar preparación; esa cuenta no demuestra que sean variadas o atractivas. No se promete esa duración solo por multiplicar combinaciones.

Validación propuesta: registrar duración de sesiones, contratos completados, decisiones opcionales, desbloqueos disponibles y repetición percibida. Revisar si el progreso ofrece elecciones y si quedan desafíos después de varias sesiones. Acordar con el docente un criterio medible antes de cerrar el alcance de producción.

## 10. Dirección artística, animación y sonido

### 10.1 Imagen [ART-01]

Acceso industrial confirmado para el MVP. El autor elige explorar acabado semirrealista para la primera muestra: proporciones humanas, entorno creíble y detalle moderado. Ambientación global, paleta y assets concretos siguen pendientes; mantener siluetas claras y vocabulario visual coherente. La elección de Unity no impone gráficos básicos; el acabado se ajustará a assets, iluminación, tiempo y rendimiento. La prioridad del autor es que jugar se sienta bien. URP ya está instalado en el proyecto. Los colores definitivos requieren una lámina de referencia aprobada.

Oscuridad debe producir tensión sin ocultar sistemáticamente objetivos o enemigos. Neón y cyberpunk son alternativas; se decide una dirección antes de mezclar paquetes incompatibles. No se presupone arte final generado por IA listo para usar sin revisión.

Para el MVP se confirman cinemáticas breves al inicio y al final, con texto o subtítulos y sin doblaje inicial. Guion, duración y posibilidad de saltar siguen por definir. Las cuatro capturas del autor se conservan como referencias candidatas en Docs/References/Visual/README.md; no aprueban un globo mundial, PvP ni copia de interfaz.

### 10.2 Assets y animaciones [ANIM-01]

Para cada humanoide comprobar: licencia, rig, Avatar, escala, materiales URP, rendimiento y clips necesarios. Jugador: reposo, caminar/correr, apuntar, disparar, recargar, interactuar, transportar, recibir daño e incapacitarse. Enemigo inicial: locomoción, ataque, reacción y muerte.

Agregar clips o soluciones coherentes para agacharse, salto/aterrizaje, esquiva y cuerpo a cuerpo. Priorizar fluidez: mezcla entre direcciones y velocidades, transiciones sin cortes injustificados, pies sin deslizamientos notorios y continuidad del torso al apuntar. Usar capas o variantes para transporte e interacción; definir interrupciones por daño, ayuda o recarga. No usar tiempos de mezcla iguales por plantilla sin probarlos.

Comprobar cambio normal/apuntado, caminar/correr/agacharse, despegar/aterrizar, esquivar y volver a locomoción, atacar y recuperar control, tanto local como remotamente. La acción no debe sentirse lenta solo para acomodar un clip. No comprar un modelo por su apariencia sin confirmar sus animaciones.

### 10.3 Efectos y audio [AUDIO-01]

Prioridades: sonido de interacción, disparo, impacto, detección, compañero incapacitado, extracción y recompensa. Audio de ambiente comunica maquinaria y amenazas. La mezcla debe separar música, efectos y volumen principal; evitar fatiga por alarmas repetidas.

VFX limitados y coherentes: impacto, daño, reparación, escaneo y extracción. No requieren shaders complejos para cada acción. Los efectos no deben ocultar peligros ni producir flashes intensos sin opción de reducción.

## 11. Interfaces, accesibilidad y game feel

### 11.1 Pantallas [UI-01]

Menú principal; crear/unirse a sala; preparación y selección de equipo; selección de contrato; HUD; pausa/opciones; resultados; mejoras. Cada pantalla necesita estados de carga, vacío, error y navegación atrás cuando corresponda.

Flujo de navegación: menú -> sala -> preparación -> misión -> resultados -> mejoras/preparación. Las opciones pueden abrirse desde menú y misión. En multiplayer, abrir el menú no pausa a los demás.

Clases y mejoras presenta cuatro pestañas, retrato, saldo propio y cuatro insignias circulares por clase. Cada nodo indica estado y el panel de detalle muestra su efecto. Opciones reúne controles locales de audio y cámara desde portada y pausa.

### 11.2 HUD [UI-02]

Prioridades: objetivo principal, salud propia, munición, estado del equipo y señal contextual de interacción. Mostrar alerta y extracción cuando sean relevantes. Objetivos opcionales ocupan un nivel secundario. No llenar el HUD con todos los datos disponibles.

El compañero muestra identificación, estado y distancia cuando ayuda a decidir. El transportista tiene un indicador claro. La cuenta de extracción informa presencia de carga y jugadores. Un estado desconocido de red no se presenta como una confirmación de éxito.

### 11.3 Sistema visual [UI-03]

Clases y Opciones usan fondos grafito, texto claro y acentos carmesí. Los pictogramas de especialidad combinan siluetas claras con detalles rojos. Cada ficha lleva un retrato del operador en pose de servicio. Al abrir Opciones, los botones comparten el mismo estado de reposo. El foco visible aparece al navegar.

Antes de implementar todas las pantallas, aprobar una pantalla de preparación y una muestra de HUD. Definir tipografía, escala, espaciado, botones, iconos y estados normal, hover, foco, deshabilitado y error. Evitar paneles genéricos sin jerarquía y controles que solo difieren por color.

Base propuesta: uGUI y TextMeshPro para el primer prototipo, por su aplicación a HUD y elementos de mundo. Evaluar UI Toolkit si existe una ventaja concreta; no mantener dos sistemas para resolver la misma pantalla sin motivo.

### 11.4 Accesibilidad [ACC-01]

Texto legible, sensibilidad ajustable, inversión de cámara, volúmenes separados, opción de reducir sacudida y flashes. Acompañar señales críticas de sonido con información visual. Probar 1280x720 y 1920x1080, escalado del sistema y diferentes relaciones de aspecto disponibles. Remapeo de entradas es objetivo deseable; la solución concreta se decide con el Input System.

### 11.5 Game feel [FEEL-01]

| Acción | Respuesta buscada | Comprobación |
| --- | --- | --- |
| Movimiento | Inicio/frenado responsivos y animación coherente | Cambiar dirección sin sensación de retraso injustificado |
| Disparo | Animación, sonido e impacto distinguibles | Distinguir disparo, fallo e impacto confirmado |
| Interacción | Foco, progreso y final claros | Entender por qué no se puede usar un objeto |
| Transporte | Peso visible sin perder control | Reconocer quién lleva la carga y sus restricciones |
| Daño | Señal direccional legible y breve | Identificar peligro sin perder visión |
| Recompensa | Desglose y transición cortos | Saber cuánto se ganó y qué se puede comprar |

Evitar pausas globales de impacto que detengan la simulación multiplayer. Sacudidas de cámara y efectos locales no alteran la autoridad de red. La calidad se evalúa jugando; no puede certificarse únicamente por ausencia de errores.

## 12. Multiplayer y decisiones técnicas

### 12.1 Base [NET-01]

Photon Fusion 2 está confirmado por el autor como solución multiplayer. Host Mode sigue siendo la topología propuesta para PC: el anfitrión mantendría autoridad de misión, enemigos, daño, objetos y recompensa de sesión. Cada cliente controlaría su entrada y presentación local dentro del modelo elegido. La integración corresponde a H1; confirmar versión de SDK, topología y controlador antes de construir el resto del juego.

El prototipo debe probar dos procesos/clientes desde el inicio y permitir una partida de un jugador real, no solo depuración. Sincronizar locomoción, agachado, salto, esquiva, apuntado y cuerpo a cuerpo con la autoridad; cada cámara permanece local. Bots aliados quedan por evaluar, sin bloquear el desarrollo. Jugar solo no implica modo sin Internet: ese requisito no está confirmado.

### 12.2 Sala y conectividad [NET-02]

Crear o unirse por código a una sala con cuatro plazas, clase visible y estado de preparación. El anfitrión puede iniciar cuando todos los presentes estén listos y tengan clases distintas, incluso si juega solo.

Durante una misión, una plaza libre admite a un espectador que puede alternar la cámara entre operadores y esperar el regreso a la sala. Los espectadores ocupan una de las cuatro plazas, carecen de personaje y empiezan a jugar al elegir clase y marcar listo para la próxima partida. Si el anfitrión elige la siguiente misión con espectadores conectados, el grupo vuelve a la sala con esa misión seleccionada. Si reintenta la actual, los espectadores siguen mirando. Validar región y conexión en los dos equipos disponibles.

Si un cliente abandona, se libera su carga en un punto válido y se recalcula la condición de derrota con participantes restantes. Si abandona el anfitrión, la base termina la misión sin recompensas nuevas y vuelve al menú con explicación. Migración de host y reconexión durante misión son ampliaciones; no quedan ocultas como funcionalidades supuestas.

### 12.3 Datos, código y carpetas [TECH-01]

El proyecto Unity existe dentro de `Game/`, con versión 6000.5.6f1 y URP 17.5.0 confirmadas. El repositorio incluye documentación en la raíz. El editor abre `Game/`; los agentes abren preferentemente la raíz completa. Versionar `Assets`, `Packages`, `ProjectSettings` y archivos `.meta`; excluir cachés y ajustes locales.

Dentro de `Game/Assets/_Project/`, organizar por funciones: Core, Player, Networking, Missions, Interaction, Combat, AI, Progression y UI. Separar contenido compartido en Art, Audio y Scenes según necesidad. Mantener paquetes de terceros fuera del código propio. Las definiciones de armas, contratos y mejoras pueden ser ScriptableObjects; el estado de sesión y guardado no debe sobrescribir esos assets.

No imponer contenedores de dependencias, ECS, event buses globales o múltiples capas por plantilla. Usar límites claros, nombres consistentes y dependencias comprensibles. Las decisiones de implementación detalladas se registran cuando haya un prototipo que las justifique.

### 12.4 Rendimiento [PERF-01]

Objetivo provisional: 60 FPS a 1080p en un equipo de referencia por registrar. Medir también la laptop, incluyendo su papel de host. Establecer presupuestos de enemigos, efectos y luces después del primer perfilado. No fijar requisitos mínimos de hardware sin evidencia.

Verificar builds Windows además del editor. Cuando exista combate, probar conexión degradada y observar acciones críticas con latencia; los umbrales de aceptación requieren medición. Rendimiento y red deben tener resultados documentados, no solo una valoración subjetiva.

## 13. Alcance, producción y uso de IA

### 13.1 Capas de alcance [SCOPE-01]

- **Primera porción completa:** misión viable solo y comprobada también con dos jugadores; controlador con agachado/salto/esquiva, cámara normal/apuntado, una opción cuerpo a cuerpo, una misión con etapas pequeñas, un sector, un enemigo, arma/herramienta mínima, opcional compatible, cierre, resultados y primera mejora guardada. Dividir implementación en tareas; no ejecutar todo a la vez.
- **Objetivo de entrega:** hasta cuatro jugadores. Variedad de contratos y sectores, cuatro clases base con habilidades acotadas, enemigos diferenciados, catálogo pequeño y acabado de UI, audio, animación y opciones.
- **Ampliaciones:** bots aliados, refugio jugable con zona de práctica, animaciones de gesto, operadores comprables, progresión de armas, voz, host migration, mando, eventos adicionales y personalización.
- **Fuera de base:** mundo abierto continuo, dinosaurios como dependencia central, vehículos, PvP, crafting extenso, cuentas propias, nube, historia cinematográfica larga y monetización.

El objetivo de entrega debe ajustarse al calendario y al requisito de duración. Recortar una ampliación requiere actualizar la documentación; no convertir silenciosamente el prototipo en el alcance final.

### 13.2 Hitos [PLAN-01]

H0: revisar GDD y requisitos; preparar Git, herramientas y proyecto. H1: sala y movimiento de dos jugadores. H2: misión Abrir paso con avance, aguante, checkpoint y resultado. H3: mejora persistente y especialidad inicial. H4: animación, UI, audio y game feel de esa misión. H5: ampliar contenido validado. H6: pruebas, correcciones, build y defensa académica.

Entrega confirmada: 1 de diciembre de 2026; revisiones martes y jueves y unas diez horas semanales de dedicación humana. El calendario propuesto se conserva en ROADMAP.md; no convierte cada fecha intermedia en una promesa de todas las funciones. Validar una primera misión pronto y reservar el final para corrección y demostración. Cada hito tiene tareas y criterios verificables en CHECKLISTS.md. Trabajar un hito activo a la vez; investigar otros no autoriza implementarlos.

### 13.3 IA y autoría [AI-DEV-01]

Codex y Antigravity ayudan con diseño, código, revisión y uso de Unity por MCP. El autor dirige decisiones y pruebas. Documentar por tarea el agente utilizado, objetivo, archivos, verificación y resultado humano cuando exista. No es necesario guardar razonamientos privados; bastan instrucciones, decisiones y evidencia del resultado.

### 13.3.1 Skills compartidas y procedencia

Las veintiocho skills ya están versionadas en `.agents/skills/` y disponibles para Codex y Antigravity. Son instrucciones de trabajo, no sistemas instalados dentro del juego. La base de diez tiene evidencia en Docs/Tests/SET-05.md; las cuatro incorporadas el 29 de octubre tienen validación estática local en Docs/Tests/SET-08.md, con descubrimiento confirmado en el catálogo actual de Codex y pendiente en Antigravity. Ninguna autoriza ampliar el alcance ni sustituye la revisión humana.

| Skill | Para qué se usa | Procedencia |
| --- | --- | --- |
| unity-developer | Base Unity/C#, ciclo de vida, assets, rendimiento y buenas prácticas | sickn33, comunitaria adaptada |
| unity-animator | Controllers, estados, parámetros, capas y animaciones de personajes | Besty0728, comunitaria adaptada |
| unity-timeline | Cinemáticas breves, pistas, clips, bindings y retorno al juego | Besty0728, comunitaria adaptada |
| unity-cinemachine | Seguimiento, composición, blends y cámaras de secuencias | Besty0728, comunitaria adaptada |
| gamedev-architecture | Carpetas, responsabilidades C# y separación de simulación, presentación y red | Propia del proyecto |
| gamedev-game-feel | Movimiento, cámara, animación y respuesta audiovisual | Propia del proyecto |
| gamedev-visual-review | Dirección visual, jerarquía, legibilidad y revisión renderizada | Propia del proyecto |
| ui | Elegir la guía adecuada al framework de UI existente | Unity Technologies, adaptada |
| ui-ugui | Canvas, RectTransform, layouts y prefabs UI | Unity Technologies, adaptada |
| ui-uitk | UI Toolkit, UXML, USS y elementos personalizados | Unity Technologies, adaptada |
| ui-imgui | Inspectores y herramientas de editor IMGUI existentes | Unity Technologies, adaptada |
| urp-postprocessing | Volumes y efectos de postprocesado URP | Unity Technologies, adaptada |
| shader-graph-create-custom-node | Funciones HLSL como nodos de Shader Graph | Unity Technologies, adaptada |
| validate-urp-render-graph-renderer-feature | Revisar features y recursos de Render Graph en URP | Unity Technologies, adaptada |

Las siete guías de Unity proceden de [Unity Technologies, unity-agent-plugin](https://github.com/Unity-Technologies/unity-agent-plugin/tree/3831ddbf8d2f4b7c58d2f53474cfe99b812c77c6/skills), commit fijado `3831ddbf8d2f4b7c58d2f53474cfe99b812c77c6`, con Unity Companion License conservada en `.agents/UNITY_LICENSE.md`. Se adaptaron a AGENTS y Coplay sin instalar otra colección ni otro puente. Las tres guías propias fueron creadas para las necesidades del proyecto con skill-creator. Docs/SKILLS.md contiene procedencia, adaptaciones y límites. Tener guías para varios frameworks no decide mezclarlos.

Las cuatro guías comunitarias se incorporaron el 2026-10-29: [unity-developer de sickn33](https://github.com/sickn33/antigravity-awesome-skills/tree/753c5f7bb64650b7d3ac0ab84d9b24892d7aed8b/skills/unity-developer), commit `753c5f7bb64650b7d3ac0ab84d9b24892d7aed8b`, y [módulos de Besty0728](https://github.com/Besty0728/Unity-Skills/tree/af92763137c5c85674e97474ca32e2a70bcf7a14/SkillsForUnity/unity-skills~/skills), commit `af92763137c5c85674e97474ca32e2a70bcf7a14`. Licencias MIT conservadas por carpeta. No son oficiales: se adaptaron al proyecto y a Coplay, retirando instrucciones de otro puente. No se instaló el servidor del proveedor de skills; los paquetes Unity adicionales se incorporaron posteriormente en SET-10. Timeline 1.8.12 ya estaba en el proyecto; Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 se añadieron por solicitud del autor. Importación/compilación, Play Mode y build Windows comprobados en laptop; evidencia Docs/Tests/SET-10.md. Las guías propias se conservan como complemento específico. Docs/SKILLS.md detalla cambios y límites.

### 13.3.1.1 Producción de assets Blender

El autor autorizó crear o adaptar modelos y animaciones cuando no se encuentre un recurso adecuado. Se preparó en laptop Blender 5.2.3 LTS ya instalado, Rigify y MCP for Blender 2.2.6 como puente independiente de Coplay/Unity. No se habilitaron servicios generativos de pago. Un agente modifica cada instancia/archivo; se conservan fuentes editables y se revisan licencias antes de reutilizar assets.

Catorce guías comunitarias adicionales de [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills/tree/71d031dab8bc6729504d11a78cbe91945401045f), commit `71d031dab8bc6729504d11a78cbe91945401045f`, MIT, completan el catálogo de 28:

| Skill | Función |
| --- | --- |
| blender-animation | Acciones, NLA y bake |
| blender-asset-qa | QA de geometría y vistas |
| blender-character-rigging | Rigify, huesos y pesos |
| blender-core | Ejecución bpy y selección de guías |
| blender-export-pipelines | Exportación FBX y revisión |
| blender-game-optimization | Optimización para juego |
| blender-hardsurface-modeling | Props y superficies rígidas |
| blender-lighting-lookdev | Iluminación para revisión |
| blender-pbr-materials | Materiales PBR |
| blender-rendering | Render y salidas |
| blender-retopology-uv | Retopología y UV |
| blender-scene-setup | Unidades y organización de escena |
| blender-sculpting | Esculpido orgánico |
| blender-texture-baking | Horneado de texturas |

Las skills se adaptaron a las reglas y versión del proyecto conservando licencia y recursos. La prueba inicial verificó el protocolo MCP, Rigify, deformación, FBX y render local. Antigravity comprobó el puente nativo con SET-09. Codex confirmó la conexión con Blender abierto durante ART-UG-05. Ver BLENDER_SETUP.md y Tests/ART-UG-05.md. El MCP comunitario es [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender).

El criterio de aceptación de un asset incluye silueta/topología, materiales/UV, deformación y contacto de pies en animación, escala y reproducción en Unity. Generar huesos o exportar un archivo no demuestra calidad visual ni jugable. Los modelos/animaciones existentes adecuados se pueden reutilizar con licencia; las herramientas no obligan a producir todo desde cero.

### 13.3.1.2 IA para producir modelos y animaciones

El autor confirmó apoyo de Tripo, Meshy y alternativas como Hunyuan3D para producir bases 3D o recursos que no se encuentren adecuados. Son herramientas de producción, no IA ejecutada dentro del juego. El flujo combina generación/reutilización con limpieza, retopología/UV/materiales, rigging, animación y exportación en Blender. AGENTS regla 14 exige usar siempre blender-core y las skills específicas, tanto por MCP como por bpy/background.

Se registran procedencia, licencia y atribución por asset en ASSETS.md. El plan gratuito web de un proveedor no garantiza acceso API gratuito; se comprobarán cuenta, créditos y condiciones antes de generar. Hunyuan3D requiere evaluar versión/licencia/hardware y modo local o alojado; no se promete coste cero. No hay credenciales conectadas ni generación de estos proveedores comprobada en esta etapa. GENERATIVE_ASSETS.md detalla el plan.

La calidad se acepta después de revisar anatomía/silueta, topología, pesos, deformación, movimiento y aspecto dentro de Unity. Un resultado generado o auto-rig no es una entrega final por sí solo. El autor conserva la aprobación artística.

### 13.3.2 Puente del editor: Coplay MCP

Se usa [MCP for Unity de Coplay](https://github.com/CoplayDev/unity-mcp/releases/tag/v10.3.0), paquete `com.coplaydev.unity-mcp` y servidor `mcpforunityserver` fijados en 10.3.0. Conecta Codex y Antigravity con Unity mediante HTTP local en `127.0.0.1:8080/mcp`. Permite inspeccionar proyecto, escenas, jerarquía y Console, editar assets y ejecutar comprobaciones o builds. Un solo agente modifica cada editor a la vez; las escenas y prefabs siguen siendo assets persistentes.

La preparación y pruebas de PC/laptop están registradas en Docs/MCP_SETUP.md y Docs/Tests/SET-03.md, SET-04.md y H0-LAPTOP-REVIEW.md. La configuración y credenciales son locales y no viajan por Git. MCP es una herramienta de desarrollo; no es el multiplayer del juego. Photon Fusion 2.1.3 Stable Build 2390 se importó y comprobó en laptop el 2 de noviembre: build Windows y conexión básica Host/Client entre editor y ejecutable, sin gameplay. Compatibilidad comprobada empíricamente con Unity 6000.5.6f1; falta la prueba entre equipos y los sistemas H1. Configuración local y evidencia en Docs/PHOTON_SETUP.md y Docs/Tests/NET-01A.md. No se instala Unity CLI/Pipeline para ejecutar ejemplos de skills.

### 13.4 Assets y licencias [ASSET-01]

Mantener procedencia y licencia en `ASSETS.md`. Registrar modelos, animaciones, sonidos, fuentes y texturas, incluidos recursos generados o modificados con IA. No subir al repositorio material cuya licencia prohíba redistribuirlo; definir el procedimiento de importación para esos casos. No atribuir al autor recursos de terceros.

## 14. Validación, riesgos y decisiones abiertas

### 14.1 Aceptación [QA-01]

La entrega permite iniciar, crear/unirse, preparar equipo, jugar, completar o fallar, ver resultado, progresar y repetir sin reiniciar el editor. No tiene errores de compilación, referencias faltantes ni excepciones propias reproducibles durante la ruta de prueba acordada.

Demostrar en dos equipos: movimiento, objetos únicos, sincronización de objetivos, ayuda, etapas, cierre/extracción y recompensas. Probar también con un jugador, sin bloqueos que exijan compañeros. Verificar éxito, checkpoint normal/reinicio difícil, salida de cliente, pérdida de host y nueva sala. Compras, perks y opciones persisten al cerrar el ejecutable. El contenido se valida con un criterio de duración acordado y evidencia de sesiones.

La prueba técnica precede al commit de implementación; después el autor evalúa jugabilidad. Marcar tareas como implementadas y pendientes de prueba humana cuando corresponda. Compilar no demuestra calidad visual, diversión ni ausencia de fallos de red.

### 14.2 Riesgos principales

- Alcance excesivo: validar primero una misión completa; ampliar solo después.
- Assets incompatibles: probar un humanoide y sus clips antes de elegir temática definitiva.
- Red tardía: validar dos jugadores en H1 y mantener la autoridad definida.
- Progresión repetitiva: probar elecciones y recompensa desde la primera misión.
- UI genérica: aprobar muestra visual y estados antes de multiplicar pantallas.
- Conflictos entre agentes: memoria en Git, un editor activo y tareas delimitadas.
- Requisito de duración ambiguo: resolverlo con el docente antes de comprometer cantidad final.
- Dependencia de host: comunicar la limitación y probar su salida; estimar migración solo si resulta necesaria.

### 14.3 Preguntas para la revisión

- ¿Qué significa exactamente contenido para un día y cómo se demostrará?
- ¿Cuál es la rúbrica completa? La fecha ya está confirmada para el 1 de diciembre de 2026.
- ¿Se exige IA dentro del juego o basta documentar su uso en desarrollo?
- ¿Se acepta el alcance de la campaña por etapas y el máximo propuesto de cuatro jugadores?
- ¿Qué costes/regeneración de stamina, porcentaje de protección e interrupciones restantes tendrá la esquiva corta? ¿Cómo se equilibrará el machete equipable?
- ¿Cuántos intentos permiten los checkpoints y qué recursos se restauran en cooperativo? En normal ya se confirmó instantánea de equipo/recursos al llegar y reinicio de enemigos/objetivos de etapa.
- ¿Qué hallazgos temporales podrán conservarse en futuras misiones?
- ¿Cómo se obtienen armas y qué permanece al completar o perder una misión?
- ¿Cómo se define la ambientación global más allá del complejo industrial de «Abrir paso»?
- ¿Qué assets y presupuesto están disponibles?
- ¿Cuál es la hora/rúbrica de revisión? Presentación individual en laptop con internet confirmada para el MVP; red del producto sigue pendiente de validar entre equipos.

## 15. Referencias y cambios

### 15.1 Referencias de estructura

Se consultaron guías públicas para organizar visión, alcance y documentación evolutiva. No existe un formato profesional único; este GDD se adapta al proyecto y usa identificadores para relacionar diseño y checklists. Las mecánicas y valores aquí propuestos son diseño de este proyecto.

- [Unity: One-Page Game Design Document](https://unity.com/blog/one-page-game-design-document). Referencia para resumen y límites de alcance.
- [Game Developer: How To Write a Game Design Document](https://www.gamedeveloper.com/design/how-to-write-a-game-design-document). Referencia de organización y revisión continua.
- [Unity: plantilla pública de GDD](https://connect-prd-cdn.unity.com/20201215/83f3733d-3146-42de-8a69-f461d6662eb1/Game-Design-Document-Template.pdf). Recurso adicional para consulta; no se ha copiado su contenido.
- [Photon: selección de topología](https://doc.photonengine.com/fusion/current/fusion-choose). Referencia técnica; confirmar contra SDK instalado.
- [Unity: retargeting de humanoides](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html). Referencia para evaluar reutilización de animaciones.

El autor aportó tres capturas de World War Z como referencia: encuadre normal con personaje desplazado a la izquierda, aproximación al hombro al apuntar y uso de un arma cuerpo a cuerpo. Sus explicaciones también inspiran etapas de avance/defensa, progresión y preparación. No se reproduce su arte, interfaz o contenido, ni se afirma que el proyecto deba replicar sus sistemas exactos. Las imágenes no implican una decisión de zombis o grandes multitudes; las descripciones relevantes quedan preservadas en BRIEFING.md sin depender de archivos temporales del chat.

### 15.2 Historial

0.1 - 2026-10-28: primera propuesta integral. Requisitos confirmados, ciclo, sistemas, primera misión, alcance y criterios de revisión. Pendiente de aprobación académica y pruebas de prototipo.

0.2 - 2026-10-28: incorpora cámara, movilidad completa, cuerpo a cuerpo, misiones mixtas y fluidez. Cuatro rondas de entrevista: sala con personajes visibles; jugar solo; historia breve; equipo inicial más hallazgos; personajes con especialidad propia; checkpoints normales y reinicio difícil. Registra Unity, entrega y revisiones. Perks, esquiva, modalidad cuerpo a cuerpo, bots y consecuencias económicas siguen abiertos.

0.3 - 2026-10-29: título provisional Línea de Ruptura; campaña de avance, checkpoints y aguante como eje, con perks persistentes y extracción ocasional. Primera misión propuesta Abrir paso; Recuperar núcleo pasa a variante secundaria. Catálogo de diez skills con función/procedencia y Coplay MCP documentados. Pendientes de revisión académica y decisiones de balance.

Actualización documental de v0.3 (2026-10-29): catálogo ampliado a catorce skills con cuatro guías comunitarias adaptadas; sin cambios de diseño ni paquetes Unity.

Actualización de herramientas v0.3 (2026-10-29): Blender/MCP/Rigify preparados en laptop y catorce guías Blender adicionales, 28 totales. Sin nuevas mecánicas ni paquetes Unity.

Actualización de producción v0.3 (2026-10-29): Blender obligatorio con skills; apoyo Tripo/Meshy/Hunyuan3D documentado. Tres paquetes Unity UPM añadidos y Fusion pendiente de descarga autenticada.

Actualización técnica v0.3 (2026-11-02): Fusion 2.1.3 Build 2390 instalado y conexión básica comprobada en dos procesos de laptop; sin cambios de mecánicas ni aprobación de nuevos recortes de MVP. Codex coordina requisitos e integración, con tareas acotadas para Antigravity según Docs/CHAT_HANDOFF.md.


Actualización de decisiones v0.3 (2026-11-03): varios personajes humanos/clases, combatiente probable para MVP; infectado lento y resistente; esquiva corta con stamina, cancelación de recarga y reducción parcial de daño; correr y machete consumen stamina; dos espacios compartidos, inicio pistola/machete y fusil cercano; checkpoint solo normal con restauración y reinicio de etapa; misión industrial hacia lugar seguro y cinemáticas de inicio/cierre sin doblaje. Valores, habilidades, cooperación y progreso siguen abiertos.


Seguimiento de decisiones v0.3 (2026-11-03, ronda 3): recoger sustituye arma equipada y deja anterior recuperable; stamina regenera tras pausa sin acciones consumidoras; machete agotado sigue con golpes lentos/débiles; habilidades y árbol de perks aplazados por ahora; mejoras específicas de cada personaje, sin primera compra seleccionada.


Seguimiento de decisiones v0.3 (2026-11-03, ronda 4): puerta activada una vez, sobrevivir mientras abre; botiquines recogibles de uso manual; primera muestra semirrealista con proporciones humanas, entorno creíble y detalle moderado. Balance y assets por validar.


Aclaración de checkpoint durante implementación (2026-11-03): el autor pide «el estado que esté al llegar al checkpoint». Se guarda instantánea de equipo, recursos y posición; esta aclaración prevalece sobre restaurar siempre munición inicial. Sin cambios en reinicio completo de difícil.

Actualización del 8 de noviembre de 2026. El autor eligió The Last of Us como referencia para los infectados y pidió probar una voltereta evasiva. La versión inicial prueba una voltereta terrestre. La variante con salto queda por evaluar. Los valores de velocidad, alcance y tiempo de reacción siguen sujetos a prueba jugable.

Nivel 1 — Abrir paso (2026-11-08). El autor convierte la misión industrial del MVP en la primera experiencia del juego. El personaje aparece ya dentro del complejo, sin una explicación previa. La escena inicial presenta el lugar y orienta hacia la compuerta. El primer encuentro se activa al dejar la zona de llegada. Los infectados entran escalonados y la defensa de la compuerta presenta el combate bajo presión. Cruzar abre el corredor de servicio como enlace narrativo. Se mantiene por evaluar el motivo de llegada y el contenido del nivel siguiente.

Actualización del 17 al 19 de noviembre de 2026. Se acuerdan monedas propias de cada personaje y compra secuencial. El siguiente encargo define las dos clases restantes y las habilidades de las cuatro. Se registra un borrador de granadas para Granadero con cuatro niveles provisionales.

Actualización del 22 de noviembre de 2026. Se consolida el elenco de cuatro operadores, su equipo inicial y el estado de la progresión. El complejo industrial corresponde a la primera misión y la ambientación global sigue abierta.

Actualización del 25 de noviembre al 3 de diciembre de 2026. Se cierra `CHAR-POLISH-01` (estabilización de cabeza en carrera y refinamiento final del elenco de 4 operadores), se integra la arquitectura multimisión (`MissionCatalog`, `MissionDirector` reutilizable, selector en menú/sala, paso directo entre capítulos con carryover completo de armas/munición/suministros y sala cooperativa flexible sin bloqueo de 4 jugadores con acceso en vivo a `Clases y mejoras`), se renueva `Mission01` («Abrir paso») bajo tormenta/shaders `EnvironmentWearLit.shader` y se incorporan los capítulos jugables **Nivel 2 («Avenida cortada»)**, **Nivel 3 («Línea subterránea»)** y **Nivel 4 («Viaducto roto»)** con bibliotecas modulares propias en Blender (`CityStreets_Kit`, `SubwayMetro_Kit`, `ViaductLab_Kit` ampliado a `19` FBX y `7` juegos PBR `2048 px` con entorno de cañón fluvial y luz solar de amanecer en `MISSION04-02`). Se consolidan mejoras cooperativas (`COOP-FEEDBACK-01/02`: placas compactas, desangrado `60 s` + espectador, curación `F`/`H` con balance `60/75 HP`, respiro `14 s` y recarga automática), estabilización física en escaleras/pendientes (`MISSION03-03`), blindaje global suave de cámara Opción A (`CAMERA-WALL-GUARD-01` + `CAMERA-SMOOTH-01`) y el pase integral `CAMPAIGN-POLISH-01` (disparos sin artefacto agudo, `0` vacíos en las 4 misiones, barandas/hitboxes/letreros metálicos sobrios en `Mission04` y UI `Pause`/`Controls`/`Result` cuadrada), dejando el interior del Laboratorio listo para un futuro `Mission05`.
