# Zona de Recuperación

## Documento de diseño del juego - versión 0.1

Proyecto académico: ProyectoFinal_GameDev. Fecha: 28 de octubre de 2026.

Estado: propuesta inicial completa para revisión del autor y del docente. No representa funcionalidades implementadas. El título es provisional. Los requisitos confirmados se distinguen de las decisiones de diseño propuestas y de los valores que requieren pruebas.

## Resumen ejecutivo

Zona de Recuperación es un juego cooperativo 3D para Windows en el que un equipo entra a instalaciones peligrosas para recuperar recursos y restablecer sistemas. Cumplir el contrato abre la posibilidad de regresar con ganancias o asumir más riesgo por recompensas opcionales. Entre expediciones, los jugadores desbloquean herramientas y mejoran su equipamiento y especialidad.

La propuesta combina la estructura de expediciones de Zona de Recuperación con incidentes de reparación y supervivencia de Último Turno. La cooperación surge al repartir tareas, proteger a quien interactúa con una máquina, transportar objetivos y auxiliar a compañeros. Se priorizan personajes y enemigos humanoides para facilitar el uso de modelos y animaciones compatibles.

La experiencia buscada es una tensión legible: el jugador entiende el peligro y puede decidir cómo afrontarlo. La ambientación de trabajo es industrial con elementos de ciencia ficción y suspense, todavía modificable. El juego no depende de una historia larga, un mundo abierto continuo ni generación procedural completa.

## Índice

1. Estado del diseño y requisitos.
2. Visión, público y pilares.
3. Estructura de una partida.
4. Controles, movimiento e interacción.
5. Contratos, misiones y extracción.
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
- **Base v0.1:** propuesta operativa para poder evaluar y descomponer el juego. Puede cambiar después de la revisión; no debe interpretarse como una aprobación individual de cada detalle.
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
- [REQ-07] Priorizar humanoides, objetivos de misión, recompensa opcional, extracción y mejoras.

No está confirmado que el trabajo requiera IA generativa dentro del ejecutable. La propuesta usa agentes en producción; el comportamiento de enemigos forma parte del gameplay y se implementaría con lógica local.

### 1.3 Ficha de la propuesta

| Campo | Base v0.1 |
| --- | --- |
| Género | Acción y exploración cooperativa por expediciones |
| Perspectiva | Tercera persona con cámara sobre el hombro |
| Plataforma | Windows, teclado y ratón |
| Jugadores | 2-4; primera validación con 2 |
| Duración de expedición | Objetivo de 15-25 minutos, por validar |
| Estructura | Refugio, selección de contrato, sector, extracción, resultados |
| Estilo | 3D estilizado de complejidad moderada; URP |
| Tono | Suspense industrial; intensidad de terror por decidir |
| Modelo | Entrega académica; sin monetización ni compras reales |

La tercera persona aprovecha las animaciones de los humanoides y hace visible el estado de los compañeros. Es una decisión de base que debe probarse temprano por su coste de cámara, apuntado y animación.

## 2. Visión, público y pilares

### 2.1 Fantasía del jugador

Ser parte de una cuadrilla competente que entra en lugares hostiles, resuelve problemas bajo presión y vuelve mejor preparada. La diversión surge de tomar decisiones y coordinarse, además de combatir.

### 2.2 Público y experiencia buscada

Público objetivo provisional: jugadores de PC que disfrutan sesiones cooperativas cortas o medianas, progresión persistente y tensión sin necesitar una campaña extensa. La clasificación por edad no se fija hasta decidir violencia, lenguaje y temática. No se propone gore explícito en la primera versión.

### 2.3 Pilares

- [PIL-01] **Cooperar tiene consecuencias:** trabajar juntos reduce exposición, permite auxiliarse y mejora las probabilidades de recuperar la carga.
- [PIL-02] **Riesgo voluntario:** una vez logrado el objetivo existe una decisión informada entre salir y seguir explorando.
- [PIL-03] **Preparación que cambia opciones:** progresar permite actuar de otras formas; no solo aumentar números.
- [PIL-04] **Acciones claras y satisfactorias:** movimiento, interacción, impactos y resultados comunican lo que ocurre.

Cada función nueva debe apoyar al menos un pilar. La rejugabilidad no depende únicamente de que haya varios jugadores.

## 3. Estructura de una partida

### 3.1 Ciclo principal [LOOP-01]

Refugio -> elegir contrato y equipo -> entrar al sector -> explorar y completar objetivos -> evaluar riesgo adicional -> extraerse -> recibir resultado -> mejorar preparación.

El refugio inicial es una pantalla de preparación con una escena pequeña de fondo; un espacio social explorable queda como ampliación. Esta decisión reduce trabajo que no valida el ciclo principal.

### 3.2 Estados [FLOW-01]

- Inicio: menú, opciones y perfil local.
- Sala: crear o unirse, elegir especialidad y equipamiento, marcar listo.
- Carga: transición con estado visible y explicación breve del contrato.
- Expedición: objetivos y estado compartidos.
- Extracción: cuenta regresiva y presencia de jugadores/carga.
- Resultados: éxito, fracaso o abandono; desglose de recompensas.
- Preparación: comprar, equipar, repetir o salir.

El anfitrión inicia cuando todos están listos. En la base v0.1 no se permite incorporarse una vez iniciada la expedición. Cancelar una carga o perder la conexión produce un mensaje claro y una ruta de vuelta al menú.

### 3.3 Una sesión ilustrativa

Dos jugadores eligen Recuperar núcleo. La técnica equipa una herramienta de reparación y el apoyo lleva una carga médica. Llegan al depósito, activan un terminal y descubren que deben restablecer el suministro. Mientras una persona repara, la otra vigila una entrada. Recuperan el núcleo, reciben autorización para extraerse y descubren un almacén opcional. Deciden si el estado de salud y suministros justifica el desvío. Al regresar ven qué ganaron y cómo usarlo.

## 4. Controles, movimiento e interacción

### 4.1 Movimiento [MOV-01]

Caminar, correr, orientar cámara y apuntar. La aceleración y el frenado deben dar respuesta rápida sin cambios bruscos de animación. El controlador debe superar pequeños desniveles de los niveles. Salto, agacharse y esquiva quedan fuera del primer prototipo; solo se añaden si el diseño de niveles o combate los necesita.

La cámara evita obstáculos, conserva visibilidad y ofrece sensibilidad ajustable e inversión vertical. El apuntado aproxima el encuadre sin impedir leer el entorno. No se adopta root motion para el desplazamiento de red antes de comprobar su integración.

### 4.2 Asignación inicial [INPUT-01]

| Acción | Entrada propuesta |
| --- | --- |
| Moverse | WASD |
| Cámara y apuntado | Ratón |
| Correr | Shift izquierdo |
| Apuntar / disparar | Botón derecho / izquierdo |
| Interactuar | E |
| Recargar | R |
| Herramienta | Q |
| Marcar punto contextual | Botón central |
| Soltar objetivo transportado | G |
| Menú de sesión y opciones | Escape |

Las asignaciones son propuestas. Evitar que una misma entrada provoque acciones incompatibles. El soporte de mando es opcional; navegación y feedback de teclado/ratón son obligatorios.

### 4.3 Interacción [INT-01]

Una interacción muestra objetivo, acción, disponibilidad y progreso. Las acciones prolongadas se cancelan al alejarse, quedar incapacitado o soltar la entrada. Recibir daño interrumpe reparación y reanimación en la base v0.1; esta regla se evalúa para evitar frustración.

Si dos jugadores intentan recoger el mismo objeto, la autoridad acepta una sola operación. El otro recibe un estado actualizado, sin duplicar el objeto. La interacción no depende únicamente del texto o del color del marcador.

### 4.4 Transporte [INT-02]

El objetivo principal se transporta como un objeto visible. Solo un jugador lo lleva; se puede soltar para combatir o pasarlo a un compañero. Reduce movilidad y bloquea el arma principal. El objeto nunca puede quedar irrecuperable fuera del área jugable: una recuperación controlada por autoridad lo devuelve a un punto válido si cae fuera del nivel.

## 5. Contratos, misiones y extracción

### 5.1 Tipos [MIS-01]

| Contrato | Objetivo principal | Cooperación | Riesgo opcional |
| --- | --- | --- | --- |
| Recuperación | Obtener y extraer una carga | Escoltar al transportista y abrir acceso | Recuperar una segunda carga |
| Restablecimiento | Activar sistemas en secuencia | Reparación y protección | Reactivar un terminal secundario |
| Contención | Neutralizar una amenaza o dispositivo | Identificar, asegurar y defender | Asegurar un depósito adicional |
| Reconocimiento | Escanear puntos y recuperar datos | Cubrir rutas e interacciones | Investigar un punto peligroso |

El prototipo incluye solo Recuperación. Los otros contratos pertenecen al objetivo de entrega condicionado al calendario, no a la primera implementación.

### 5.2 Estado y generación controlada [MIS-02]

Una definición de contrato referencia sector, objetivos compatibles, recompensas y nivel de amenaza. Los puntos posibles se diseñan manualmente; la partida selecciona una combinación válida. No se genera un mundo completo ni se sortean objetivos imposibles de alcanzar.

Estados mínimos: preparado, activo, principal completado, extracción disponible, finalizado o fallido. Un evento de objetivo ya procesado no puede pagar dos veces. Los objetivos opcionales son independientes del éxito principal y aparecen identificados como tales.

### 5.3 Amenaza [MIS-03]

Un nivel de alerta de 0 a 3 controla la presión. Reparaciones ruidosas, combate e incidentes pueden aumentarlo. El jugador recibe una señal visual y sonora antes de una escalada. Existen límites de enemigos activos y pausas; no se propone una aparición infinita sin control.

Los modificadores iniciales candidatos son baja visibilidad, sistemas inestables y patrullas reforzadas. Cada uno debe cambiar una decisión concreta. Aumentar únicamente la salud enemiga no cuenta como una nueva variante significativa.

### 5.4 Extracción [EXT-01]

Al completar el principal se habilita una zona de extracción señalizada. Un jugador activa la salida y comienza una cuenta regresiva propuesta de 20 segundos. El equipo puede cancelarla antes del cierre. Solo extraen quienes permanecen dentro de la zona al finalizar; la interfaz identifica quién falta.

La carga principal debe estar dentro del área. Dejarla atrás impide el éxito del contrato aunque un jugador logre salir. Para cobrar la recompensa principal debe extraer al menos un jugador con la carga. Los jugadores vivos fuera del área se consideran abandonados y no extraen su inventario de misión.

La salida anticipada sin completar el principal se realiza en esa misma zona, con confirmación compartida de lo que se perderá: paga solo suministros extraídos y no concede la recompensa de contrato. La disponibilidad y conveniencia de esta opción se revisarán durante el prototipo.

### 5.5 Primera misión: Recuperar núcleo [MIS-REC-01]

- Entrada segura con tutorial contextual de movimiento, interacción y compañero.
- El terminal señala un acceso sin energía.
- El equipo localiza y repara el generador; se activa una amenaza controlada.
- Abre el depósito y recoge un núcleo transportable.
- Se habilita la extracción y se ofrece un almacén opcional visible.
- Los jugadores pueden recuperar el contenido del almacén o regresar directamente.
- La extracción produce resultados, ganancias y acceso a una primera mejora.

Criterios: dos clientes ven el mismo avance; el núcleo no se duplica; se pueden completar ambas rutas; el fracaso vuelve a preparación; la recompensa se aplica una sola vez; reiniciar una misión limpia su estado anterior.

## 6. Operadores, especialidades y equipamiento

### 6.1 Separación de sistemas [CHAR-01]

Operador es la identidad visual; especialidad es el conjunto de ventajas; equipamiento son las armas y herramientas elegidas. La base v0.1 permite cualquier especialidad en cualquier operador y no asigna ventajas numéricas a una apariencia.

El prototipo puede usar un solo modelo con identificación visual por jugador. Dos operadores visuales son un objetivo posterior dependiente de assets. La compra de personajes queda opcional para evitar multiplicar contenido antes de validar la progresión.

### 6.2 Especialidades [CLASS-01]

| Especialidad | Función | Ventaja inicial propuesta | Restricción de diseño |
| --- | --- | --- | --- |
| Técnica | Resolver sistemas | Reparación más rápida y herramienta de estabilización | Todos pueden hacer la misión sin ella |
| Exploración | Leer entorno | Escáner con marcas temporales de recursos o amenazas | No revelar automáticamente todo el mapa |
| Apoyo | Mantener al equipo activo | Mejor eficiencia de ayuda y carga médica | No volver obligatoria su presencia |

Ninguna composición es requisito para completar un contrato básico. Dos jugadores pueden usar la misma especialidad. Los valores y herramientas activas se introducen gradualmente; no se construyen tres árboles completos en el primer hito.

### 6.3 Equipamiento [GEAR-01]

Un arma principal, una herramienta y consumibles limitados. El armamento inicial es un arma de fuego de comportamiento simple, un segundo arquetipo distinto se agrega después de validar combate y red. Las herramientas candidatas son reparación, escaneo y ayuda médica.

Las mejoras deben ofrecer intercambios: más capacidad frente a recarga lenta, mayor alcance frente a manejo reducido, o herramienta especializada frente a menos usos. No se incluyen rarezas aleatorias, cientos de piezas, inventario por cuadrícula ni fabricación extensa en la base.

## 7. Combate, enemigos y cooperación

### 7.1 Combate [COM-01]

El combate usa apuntado, disparo, recarga, munición y salud. La autoridad valida impactos y daño. El tirador puede recibir feedback visual inmediato, pero la confirmación de daño depende del resultado autorizado. Fuego amigo desactivado inicialmente. Combate cuerpo a cuerpo queda opcional.

El diseño debe permitir reconocer ataque, ventana de reacción y resultado. La dificultad aumenta mediante colocación, cooperación enemiga y presión de objetivos, además de ajustar valores. La predicción y compensación de latencia concretas requieren un prototipo de Fusion.

### 7.2 Arquetipos humanoides [AI-01]

| Arquetipo | Comportamiento | Lectura y respuesta |
| --- | --- | --- |
| Patrullero | Vigila, investiga estímulos y persigue | Rutas observables y señal de detección |
| Hostigador | Ataca a distancia desde posiciones limitadas | Preparación de disparo reconocible y cobertura |
| Interventor | Avanza para presionar a quien repara o transporta | Silueta distinta y aproximación anunciada |

Un solo arquetipo en el prototipo. Los demás pueden compartir rig y clips siempre que su silueta, audio y comportamiento comuniquen su función. Robots bípedos, infectados o humanos hostiles son posibles interpretaciones artísticas, no facciones ya decididas.

Estados mínimos: patrullar, investigar, perseguir, atacar, reaccionar y morir. Navegación y decisiones autoritativas evitan que cada cliente simule un enemigo distinto. No se requiere aprendizaje automático.

### 7.3 Salud e incapacitación [COOP-01]

Al llegar a cero de salud el jugador queda incapacitado y puede ser reanimado. Ventana inicial propuesta: 45 segundos; interacción de ayuda: 5 segundos. Ambos valores son por validar. Quien ayuda se expone y debe mantener la interacción. La interfaz muestra tiempo y distancia al compañero.

Si vence la ventana, el jugador queda fuera de la expedición y observa a un compañero. Si todos los participantes activos quedan incapacitados o fuera, la misión termina en fracaso. El observador puede abrir opciones y salir. Resurrecciones ilimitadas, respawn de combate y sistemas de heridas complejos quedan fuera de la base.

### 7.4 Comunicación [COOP-02]

Marcadores contextuales de objetivo, peligro, ayuda y extracción. Los estados esenciales deben entenderse sin voz externa. Chat de voz integrado es opcional; no bloquear la entrega por no implementarlo.

## 8. Progresión, economía y guardado

### 8.1 Progresión [PROG-01]

Dos líneas iniciales: créditos para desbloquear equipamiento y experiencia de especialidad para elegir ventajas limitadas. Se propone un pequeño catálogo determinista, sin cajas aleatorias ni compras reales. Los desbloqueos deben mostrar su efecto antes de gastar.

La base propone cinco rangos por especialidad con elecciones pequeñas, sujetos al tiempo de producción. Al principio se valida solo una mejora comprable y una ventaja. La progresión de armas independiente se conserva como ampliación inspirada en la referencia del usuario a World War Z.

### 8.2 Economía [ECON-01]

Ganancia = recompensa del contrato exitoso + valor de carga opcional extraída + bonificaciones explícitas. Las recompensas compartidas se conceden una vez a cada participante elegible; no se dividen de una forma que penalice jugar acompañado. El inventario temporal se pierde al fracasar; los desbloqueos permanentes y el equipo comprado no se destruyen.

En una misión exitosa, un miembro caído que permanezca conectado recibe la recompensa base de equipo para no penalizar el rol de apoyo. Los bonos de extracción personal requieren salir. Abandonar voluntariamente o desconectarse antes de resultados no paga automáticamente ni guarda una recompensa parcial oculta.

Valores para probar el primer ciclo: contrato 100 créditos, objetivo opcional 40, primera mejora 200. Son ejemplos de balance y no requisitos fijos. La primera sesión debe permitir entender y alcanzar una mejora sin repetir excesivamente la misma tarea.

### 8.3 Guardado [SAVE-01]

Perfil local con versión de esquema: créditos, experiencia, desbloqueos, equipamiento y opciones. Guardar al confirmar compras y resultados, con escritura que evite dejar un archivo parcial y una copia de recuperación. Un archivo inválido debe producir una recuperación explícita; no borrar silenciosamente el progreso.

Cada equipo conserva su perfil de juego local. Sincronizar el repositorio de desarrollo no sincroniza partidas del jugador. Guardado en nube, cuentas propias, economía segura contra trampas y progreso cruzado quedan fuera del alcance base.

Un identificador de resultado permite evitar aplicar dos veces la misma recompensa en el flujo normal de sesión. Esto no convierte el guardado local en un sistema resistente a manipulaciones o fallos distribuidos.

## 9. Mundo, niveles y contenido

### 9.1 Estructura [LVL-01]

Sectores delimitados conectados narrativamente, cargados como expediciones independientes. Cada sector tiene entrada, objetivo, ruta alternativa, oportunidad opcional y extracción. Se priorizan puntos reconocibles y recorridos cortos sobre un mapa vacío de gran tamaño.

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

Base propuesta: industrial estilizado, siluetas claras, materiales sencillos y un vocabulario visual limitado. URP permite este enfoque sin buscar fotorrealismo. Paleta de trabajo: fondos de bajo contraste, luz cálida para refugio y señales de interacción reconocibles. Los colores definitivos requieren una lámina de referencia aprobada.

Oscuridad debe producir tensión sin ocultar sistemáticamente objetivos o enemigos. Neón y cyberpunk son alternativas; se decide una dirección antes de mezclar paquetes incompatibles. No se presupone arte final generado por IA listo para usar sin revisión.

### 10.2 Assets y animaciones [ANIM-01]

Para cada humanoide comprobar: licencia, rig, Avatar, escala, materiales URP, rendimiento y clips necesarios. Jugador: reposo, caminar/correr, apuntar, disparar, recargar, interactuar, transportar, recibir daño e incapacitarse. Enemigo inicial: locomoción, ataque, reacción y muerte.

Usar capas o variantes cuando sea necesario para mostrar transporte y acciones sin deslizamientos evidentes. Validar transiciones y sincronización con el estado de juego. No comprar un modelo por su apariencia sin confirmar sus animaciones.

### 10.3 Efectos y audio [AUDIO-01]

Prioridades: sonido de interacción, disparo, impacto, detección, compañero incapacitado, extracción y recompensa. Audio de ambiente comunica maquinaria y amenazas. La mezcla debe separar música, efectos y volumen principal; evitar fatiga por alarmas repetidas.

VFX limitados y coherentes: impacto, daño, reparación, escaneo y extracción. No requieren shaders complejos para cada acción. Los efectos no deben ocultar peligros ni producir flashes intensos sin opción de reducción.

## 11. Interfaces, accesibilidad y game feel

### 11.1 Pantallas [UI-01]

Menú principal; crear/unirse a sala; preparación y selección de equipo; selección de contrato; HUD; pausa/opciones; resultados; mejoras. Cada pantalla necesita estados de carga, vacío, error y navegación atrás cuando corresponda.

Flujo de navegación: menú -> sala -> preparación -> misión -> resultados -> mejoras/preparación. Las opciones pueden abrirse desde menú y misión. En multiplayer, abrir el menú no pausa a los demás.

### 11.2 HUD [UI-02]

Prioridades: objetivo principal, salud propia, munición, estado del equipo y señal contextual de interacción. Mostrar alerta y extracción cuando sean relevantes. Objetivos opcionales ocupan un nivel secundario. No llenar el HUD con todos los datos disponibles.

El compañero muestra identificación, estado y distancia cuando ayuda a decidir. El transportista tiene un indicador claro. La cuenta de extracción informa presencia de carga y jugadores. Un estado desconocido de red no se presenta como una confirmación de éxito.

### 11.3 Sistema visual [UI-03]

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

Photon Fusion 2 en Host Mode es la propuesta para PC. El anfitrión mantiene autoridad de misión, enemigos, daño, objetos y recompensa de sesión. Cada cliente controla su entrada y presentación local dentro del modelo elegido. Confirmar versión de SDK y controlador antes de construir el resto del juego.

El prototipo debe probar dos procesos/clientes desde el inicio. Un jugador en una sesión privada puede servir para desarrollo, pero bots aliados o una campaña individual adaptada no son requisitos actuales.

### 12.2 Sala y conectividad [NET-02]

Crear/unirse mediante identificador o lista simple, mostrar participantes y disponibilidad. Sin matchmaking competitivo ni servidores dedicados propios en la base. Validar región y conexión en los dos equipos disponibles. No prometer compatibilidad LAN sin Internet si no se implementa y prueba.

Si un cliente abandona, se libera su carga en un punto válido y se recalcula la condición de derrota con participantes restantes. Si abandona el anfitrión, la base termina la expedición sin recompensas nuevas y vuelve al menú con explicación. Migración de host y reconexión durante misión son ampliaciones; no quedan ocultas como funcionalidades supuestas.

### 12.3 Datos, código y carpetas [TECH-01]

Unity vivirá dentro de `Game/` y el repositorio incluirá documentación en la raíz. El editor abre `Game/`; los agentes abren preferentemente la raíz completa. Versionar `Assets`, `Packages`, `ProjectSettings` y archivos `.meta`; excluir cachés y ajustes locales.

Dentro de `Game/Assets/_Project/`, organizar por funciones: Core, Player, Networking, Missions, Interaction, Combat, AI, Progression y UI. Separar contenido compartido en Art, Audio y Scenes según necesidad. Mantener paquetes de terceros fuera del código propio. Las definiciones de armas, contratos y mejoras pueden ser ScriptableObjects; el estado de sesión y guardado no debe sobrescribir esos assets.

No imponer contenedores de dependencias, ECS, event buses globales o múltiples capas por plantilla. Usar límites claros, nombres consistentes y dependencias comprensibles. Las decisiones de implementación detalladas se registran cuando haya un prototipo que las justifique.

### 12.4 Rendimiento [PERF-01]

Objetivo provisional: 60 FPS a 1080p en un equipo de referencia por registrar. Medir también la laptop, incluyendo su papel de host. Establecer presupuestos de enemigos, efectos y luces después del primer perfilado. No fijar requisitos mínimos de hardware sin evidencia.

Verificar builds Windows además del editor. Cuando exista combate, probar conexión degradada y observar acciones críticas con latencia; los umbrales de aceptación requieren medición. Rendimiento y red deben tener resultados documentados, no solo una valoración subjetiva.

## 13. Alcance, producción y uso de IA

### 13.1 Capas de alcance [SCOPE-01]

- **Primera porción completa:** dos jugadores, una misión, un sector, un enemigo, un arma/herramienta mínima, objetivo opcional, extracción, resultados y primera mejora guardada.
- **Objetivo de entrega:** hasta cuatro jugadores; variedad de contratos y sectores; tres especialidades acotadas; enemigos diferenciados; catálogo pequeño; UI, audio, animación y opciones pulidos.
- **Ampliaciones:** operadores comprables, progresión de armas, voz, host migration, mando, eventos adicionales y personalización.
- **Fuera de base:** mundo abierto continuo, dinosaurios como dependencia central, vehículos, PvP, crafting extenso, cuentas propias, nube, historia cinematográfica larga y monetización.

El objetivo de entrega debe ajustarse al calendario y al requisito de duración. Recortar una ampliación requiere actualizar la documentación; no convertir silenciosamente el prototipo en el alcance final.

### 13.2 Hitos [PLAN-01]

H0: revisar GDD y requisitos; preparar Git, herramientas y proyecto. H1: sala y movimiento de dos jugadores. H2: misión Recuperar núcleo con extracción y resultado. H3: mejora persistente y especialidad inicial. H4: animación, UI, audio y game feel de esa misión. H5: ampliar contenido validado. H6: pruebas, correcciones, build y defensa académica.

No se asignan fechas inventadas: falta conocer la entrega. Cada hito tiene tareas y criterios verificables en `CHECKLISTS.md`. Trabajar un hito activo a la vez; investigar otros no autoriza implementarlos.

### 13.3 IA y autoría [AI-DEV-01]

Codex y Antigravity ayudan con diseño, código, revisión y uso de Unity por MCP. El autor dirige decisiones y pruebas. Documentar por tarea el agente utilizado, objetivo, archivos, verificación y resultado humano cuando exista. No es necesario guardar razonamientos privados; bastan instrucciones, decisiones y evidencia del resultado.

Las skills son apoyo técnico y de proceso. Candidata base: Unity Agent Plugin; comunidades y skills propias complementan carencias comprobadas. Antes de instalar, revisar contenido, versión y conflictos con reglas. Ninguna skill habilita cambios de alcance o sustituye el GDD.

### 13.4 Assets y licencias [ASSET-01]

Mantener procedencia y licencia en `ASSETS.md`. Registrar modelos, animaciones, sonidos, fuentes y texturas, incluidos recursos generados o modificados con IA. No subir al repositorio material cuya licencia prohíba redistribuirlo; definir el procedimiento de importación para esos casos. No atribuir al autor recursos de terceros.

## 14. Validación, riesgos y decisiones abiertas

### 14.1 Aceptación [QA-01]

La entrega permite iniciar, crear/unirse, preparar equipo, jugar, completar o fallar, ver resultado, progresar y repetir sin reiniciar el editor. No tiene errores de compilación, referencias faltantes ni excepciones propias reproducibles durante la ruta de prueba acordada.

Demostrar en dos equipos: movimiento, objetos únicos, sincronización de objetivos, ayuda a compañeros, extracción y recompensas. Probar éxito, fracaso, salida de cliente, pérdida de host y reentrada a una nueva sala. Las compras y opciones persisten al cerrar el ejecutable. El contenido se valida con un criterio de duración acordado y evidencia de sesiones.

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
- ¿Cuál es la fecha de entrega y la rúbrica completa?
- ¿Se exige IA dentro del juego o basta documentar su uso en desarrollo?
- ¿Se acepta el cooperativo por expediciones y el máximo propuesto de cuatro jugadores?
- ¿Tercera persona y suspense industrial son adecuados para la propuesta?
- ¿Qué assets y presupuesto están disponibles?
- ¿Qué condiciones de red y equipos tendrá la demostración?

## 15. Referencias y cambios

### 15.1 Referencias de estructura

Se consultaron guías públicas para organizar visión, alcance y documentación evolutiva. No existe un formato profesional único; este GDD se adapta al proyecto y usa identificadores para relacionar diseño y checklists. Las mecánicas y valores aquí propuestos son diseño de este proyecto.

- [Unity: One-Page Game Design Document](https://unity.com/blog/one-page-game-design-document). Referencia para resumen y límites de alcance.
- [Game Developer: How To Write a Game Design Document](https://www.gamedeveloper.com/design/how-to-write-a-game-design-document). Referencia de organización y revisión continua.
- [Unity: plantilla pública de GDD](https://connect-prd-cdn.unity.com/20201215/83f3733d-3146-42de-8a69-f461d6662eb1/Game-Design-Document-Template.pdf). Recurso adicional para consulta; no se ha copiado su contenido.
- [Photon: selección de topología](https://doc.photonengine.com/fusion/current/fusion-choose). Referencia técnica; confirmar contra SDK instalado.
- [Unity: retargeting de humanoides](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html). Referencia para evaluar reutilización de animaciones.

World War Z fue mencionado por el autor como referencia conceptual de misiones y progresión. No se reproduce su contenido ni se asume exactitud de sus sistemas particulares.

### 15.2 Historial

0.1 - 2026-10-28: primera propuesta integral. Requisitos confirmados, ciclo, sistemas, primera misión, alcance y criterios de revisión. Pendiente de aprobación académica y pruebas de prototipo.
