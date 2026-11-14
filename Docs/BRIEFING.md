# Briefing de diseño y entrevista

Las decisiones posteriores sobre «Abrir paso», enemigos, interfaz, equipo y refuerzos están en [DECISIONS](DECISIONS.md#2026-11-13--decisiones-consolidadas-del-8-al-10-de-noviembre). Las rondas siguientes conservan las respuestas originales.

Fecha: 2026-10-28. Fuente: decisiones del autor en el chat y respuestas a entrevista. Diseño vigente: GDD.md v0.2. Una opción sin respuesta no es autorización; conservar como pendiente. Aún no estoy seguro es una respuesta válida, no un requisito descartado.

## Referencia de jugabilidad

World War Z es la referencia principal del autor para cámara, acción cooperativa, misiones por etapas y progresión persistente. Las tres capturas aportadas muestran: encuadre normal sobre el hombro con personaje a la izquierda; acercamiento al apuntar; uso de arma cuerpo a cuerpo. Se preserva su significado aquí sin depender de rutas temporales de imágenes.

No se decide por estas referencias que habrá zombis, motosierra, multitudes masivas, copias de interfaz ni gráficos fotorrealistas. Se busca respuesta y fluidez. Unity no limita el proyecto a gráficos básicos; se definirá un acabado viable según assets, iluminación, rendimiento y tiempo.

## Confirmaciones del mensaje inicial

- Cámara en tercera persona sobre el hombro y acercamiento al apuntar.
- Agacharse, saltar y esquivar incluidos en la primera versión del diseño.
- Cuerpo a cuerpo incluido como sistema; modalidad y armas concretas por definir.
- Animaciones fluidas, sin cortes injustificados; validar locomoción y transiciones de acciones.
- Avance entre puntos, defensa temporal y desplazamiento al siguiente objetivo como parte de la variedad.
- Prohibición de emojis en chat, documentación, código y logs propios.
- Armas por clase o por mapa siguen abiertas; ambientación y tipo de enemigo también.

## Ronda 1 - Misiones, sala y fracaso

- Estructura: mixta, con recorridos por etapas y expediciones de recuperación. Confirmado.
- Sala inicial: menú con personajes visibles; refugio jugable como ampliación. Confirmado.
- Derrota: pendiente el pago exacto. El autor no quiere perder progresión o equipo permanente ya obtenido.
- Perks: progreso persistente de personaje que se lleva a cualquier partida.
- Recompensas deseadas: moneda y puntos/mejoras de perks; nomenclatura y balance abiertos.
- Idea pendiente: las armas encontradas en una misión podrían perderse como adquisición temporal al fracasar; no se decide todavía qué sucede con ellas al ganar.

## Ronda 2 - Esquiva, cuerpo a cuerpo y calendario

- Esquiva: decidir después de probar desplazamiento corto y voltereta. Ninguna está aprobada todavía. Mantener abierto el diseño de invulnerabilidad y recursos.
- Cuerpo a cuerpo: aún no está decidido si será ataque rápido, arma equipable o ambos. No convertir la captura de motosierra en arma obligatoria.
- Entrega: martes 1 de diciembre de 2026, juego completo y con historia.
- Revisiones: martes y jueves. Se anotan como calendario de proyecto; no se han programado notificaciones automáticas.
- Dedicación orientativa: al menos unas diez horas semanales, variable. La estimación incluye tiempo humano de revisión, pruebas e integración; usar IA no garantiza una fecha por funcionalidad.
- Primera versión jugable: debe estar bastante antes de la entrega; establecer objetivos revisables de corto plazo.

## Ronda 3 - Historia, juego individual y armas

- Historia breve que conecte misiones, con inicio/cierre y algunas escenas básicas. Contexto de personajes y diálogos sin complicarse con muchas cinemáticas.
- Jugar solo es requisito. Bots aliados deseables, pero por evaluar y sin bloquear la partida de una persona. No se confirmó modo sin Internet.
- Equipo inicial elegible y armas adicionales en el mapa. El progreso permite opciones iniciales mejores con moneda del juego; sin microtransacciones.
- Las restricciones de armas por clase siguen abiertas.
- El autor quiere una progresión que motive a repetir: recompensas claras y nuevas opciones. No se presuponen pagos reales, azar obligatorio o esperas artificiales.

## Ronda 4 - Checkpoints, personajes y perks

- Recorridos: checkpoints en dificultad normal y reinicio completo de misión en difícil si todo el equipo cae. Intentos, recursos restaurados y reglas específicas de recuperación siguen pendientes.
- Cada personaje tiene su propia especialidad y habilidades. Reemplaza la propuesta de operador/especialidad intercambiables.
- Perks concretos: aún no está seguro. No elegir por defecto solo valores numéricos ni árboles extensos.

Esta ronda de entrevista queda cerrada. Los asuntos pendientes se retomarán según su efecto en el prototipo, sin volver a preguntar decisiones ya confirmadas.

## Próximas decisiones de entrevista

Seguimiento 2026-11-02: el autor desea MVP para la revisión del martes 3 de noviembre y confirma que quiere instalar Obsidian para organizar Docs. Pide concretar campaña, personajes y gráficos; no están cerrados por mencionarlos. Exige checklist posterior con dependencias solo hacia tareas anteriores y fronteras para repartir trabajo sin choques. Pendientes y propuesta en PRE_MVP_REVIEW.md; aún no se aprobó una reducción concreta del GDD.

Priorizar por su efecto en el primer prototipo, sin preguntar todo a la vez:

- Regla de checkpoints: reaparición, reinicio de etapa o fracaso de misión.
- Posibilidad de abandonar voluntariamente; peso ya aclarado: campaña de avance/aguante principal y extracción ocasional.
- Condiciones de derrota, pago parcial y destino de hallazgos temporales.
- Ventajas/perks concretos; relación personaje/especialidad ya confirmada como propia de cada personaje.
- Ambientación, antagonistas, tono y tratamiento de historia.
- Velocidad de movimiento, stamina, reglas de salto y esquiva, controles.
- Diseño de sala, UI y referencias visuales propias.
- Criterio académico de duración y condiciones de demostración.

Después de cada ronda actualizar GDD, decisiones, checklists y estado solo donde la respuesta cierre o cambie una decisión. No sustituir respuestas abiertas por una opción recomendada sin indicarlo como propuesta.

## 2026-10-29 - Campaña, aguante y perks como eje

El autor aclaró que las extracciones deben ser pocas y no constituir lo principal. La dirección confirmada prioriza una campaña de avance entre lugares, checkpoints, puntos de aguante y progresión/perks, tomando como referencia la estructura de campaña de World War Z. Recuperación y extracción quedan como variantes ocasionales. Esta aclaración sustituye el peso equivalente de las dos estructuras de la propuesta anterior; no fija número de capítulos, porcentaje de extracciones, ambientación ni perks concretos.

Por solicitud de sustituir el título anterior, Codex propone Línea de Ruptura como título provisional, sujeto a valoración del autor. Primera misión propuesta: Abrir paso [MIS-AV-01], centrada en avance, aguante y llegada. Recuperar núcleo [MIS-REC-01] deja de ser el prototipo principal y queda secundaria, sin autorización de implementación. GDD v0.3 y CHECKLISTS reflejan el cambio. Se incorporan al GDD las diez skills con función/procedencia y el MCP elegido. REV-01 y REV-02 siguen pendientes; no se implementó gameplay.

## 2026-11-03 - Referencias candidatas y primera prueba de personaje

El autor pide conservar cuatro capturas como posibles referencias visuales; guardadas en Docs/References/Visual con índice y límites de uso. Acepta personaje principal prácticamente humano y probar esquiva de desplazamiento corto. No aprueba por ello invulnerabilidad, stamina, tiempos ni interrupciones. Tampoco se cierra enemigo, dirección artística o interfaz final. Solicita entrevista crítica sobre decisiones pendientes: DESIGN_INTERVIEW.md organiza tres rondas. No se implementó gameplay ni se cambió el diseño definitivo del GDD/PDF.

## 2026-11-03 - Respuestas de entrevista, ronda 1

- El juego tiene varios personajes humanos con clases, sin un protagonista único. Para el MVP, el autor considera combatiente la opción más probable, no un elenco final cerrado. El foco es combatir con armas, no improvisar herramientas como actividad central. La relación personaje/especialidad previamente confirmada se conserva; no se aprobó intercambiar clases libremente.
- Primer infectado lento y resistente, que presiona y bloquea el paso. Origen y arte pendientes.
- Esquiva de desplazamiento corto consume stamina y cancela recarga. Se interpreta «histamina» en el contexto de la opción de stamina; confirmar si el autor quiso otro recurso. Protección leve es posibilidad, no decisión aceptada. Coste, regeneración e interrupción de interacción pendientes.
- Cuerpo a cuerpo mediante arma equipable para combatir. Arma concreta, daño y reglas de cambio pendientes.
- En normal, al caer solo se vuelve al checkpoint con salud y munición inicial; enemigos y objetivos de la etapa se reinician. Difícil conserva reinicio completo. Intentos y reglas de caída cooperativa siguen abiertos.
- Pareja elegida de armas iniciales: pistola y fusil. No cerrar todavía si se llevan ambas o solo una: la respuesta nombra la pareja, sin desarrollar ranuras ni sustitución por hallazgos.

Estado: decisiones registradas para continuidad; falta integrar esta ronda en las secciones del GDD y regenerar/verificar su PDF conjuntamente. No considerar GDD/PDF actualizados con estas respuestas todavía. Sin implementación ni pruebas Unity.


## 2026-11-03 - Respuestas de entrevista, ronda 2

- Dos espacios compartidos entre armas de fuego y cuerpo a cuerpo. Inicio MVP con pistola y machete; fusil cerca del inicio para reemplazar una de las dos armas. No hay tercer espacio para machete. Selección de equipo sigue dentro del alcance, con carga inicial MVP acordada. Destino del arma sustituida y selección de ranura pendientes.
- Machete de alcance medio y ataques relativamente rápidos.
- Stamina consumida por correr, esquivar y atacar cuerpo a cuerpo. Costes, regeneración y agotamiento por definir/probar.
- Esquiva corta con reducción parcial de daño durante el desplazamiento y cancelación de recarga; no invulnerabilidad.
- Primera misión: atravesar zona infestada hacia un punto seguro, abriendo acceso industrial y resistiendo.
- Cinemáticas breves al inicio y al final con texto/subtítulos, sin doblaje inicial. Guion, duración y posibilidad de saltar pendientes.

Ambas rondas integradas en GDD.md y PDF en esta actualización; esta nota resuelve el pendiente de sincronización de la ronda 1. No se implementó gameplay.


## 2026-11-03 - Ronda 3: armas, agotamiento y progresión aplazada

Recoger reemplaza el arma equipada y deja la anterior en el suelo para recuperarla. Stamina regenera tras una pausa sin correr, esquivar ni atacar; valores pendientes de prueba. Machete sin stamina permite golpes más lentos y débiles; correr/esquivar requieren recuperar recurso suficiente.

El autor no quiere implementar habilidades propias ni árbol de perks ahora: avanzar primero con combate normal. Mejoras dependerán de cada personaje; no seleccionó primera compra y no se impone mejora genérica. Se entiende la referencia al árbol en contexto de progresión/perks, no como autorización para crear mascotas. El contenido final del árbol sigue abierto. Esta pausa no borra requisitos del juego completo ni cierra alcance de progresión del MVP definitivo. Sin gameplay implementado.


## 2026-11-03 - Ronda 4: aguante, curación y muestra visual

El autor elige activar el mecanismo una vez y sobrevivir mientras termina de abrir la puerta. No se pide interacción mantenida ni defensa de la salud del mecanismo. Curación mediante botiquines recogibles usados manualmente; capacidad, cantidad curada, tiempo y cancelación pendientes. Primera muestra visual semirrealista: proporciones humanas, entorno creíble y detalle moderado, no promesa de acabado fotorrealista.

Estas decisiones se integran en GDD/PDF y plan. Sin gameplay nuevo; las cifras de balance se proponen como ajustes de prueba, sin hacer otra entrevista para cada valor. Próxima preparación: contratos MVP-03 y selección acotada de assets MVP-02 con licencia/coste claros. No se han despachado otros agentes.
