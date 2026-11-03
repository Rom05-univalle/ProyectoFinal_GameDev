# Entrevista de cierre de diseño

Fecha: 2026-11-03. Relacionada con MVP-01 y REV-01. Fuente: GDD.md, BRIEFING.md y respuestas actuales del autor. Las preguntas no son decisiones ni autorización para ampliar alcance. Responder por rondas; no es necesario resolver el juego completo antes del primer incremento.

## Confirmaciones actuales

Personaje principal prácticamente humano; se acepta un humanoide provisional. Probar desplazamiento corto como esquiva; no implica elegir definitivamente su balance, invulnerabilidad o interrupciones. Referencias candidatas guardadas en References/Visual/README.md. Misión industrial de puerta/aguante aceptada, movimiento completo, equipo/armas recogibles y cinemáticas incluidos. Presentación individual en laptop no elimina multiplayer del producto.

## Qué falta concretar en el GDD

El documento contiene visión y sistemas, pero varias bases siguen propuestas. Falta convertir en reglas verificables:

- Identidad: premisa, protagonista/especialidad, amenaza, motivo de la misión, inicio y cierre de historia.
- Acciones: velocidad/respuesta, esquiva, stamina, interrupciones, apuntado, cuerpo a cuerpo, armas y curación.
- Misión: duración de defensa, enemigos simultáneos, condición para abrir puerta y llegar, checkpoint y recursos restaurados.
- Derrota y cooperación: caída solo, incapacitación/reanimación, fracaso del equipo y consecuencias de abandono.
- Equipo/progreso: selección inicial, hallazgos temporales, primer perk con efecto concreto, moneda/recompensas y qué guarda el perfil.
- Contenido: número y duración de misiones medidos, variedad y alcance concreto de cinemáticas. «Contenido para un día» sigue requiriendo aclaración docente.
- Presentación: grado de realismo viable, lenguaje visual propio, primera muestra de sala/HUD, audio y accesibilidad.
- Técnica/evaluación: topología/controlador Fusion a cerrar técnicamente, requisitos de conectividad, equipo de rendimiento y rúbrica/hora de revisión. Codex propone la solución técnica; el autor decide sus implicaciones de producto.

## Qué falta en el proyecto

No falta repetir instalaciones: faltan assets elegidos con licencia, contratos, implementación de gameplay, escenas/prefabs persistentes, UI/audio/animación integrados y pruebas de ruta. La conexión técnica Fusion no verifica movimiento, combate u objetivos. Faltan pruebas de red entre equipos y rendimiento con contenido real. Inventario y orden de trabajo en MVP_PLAN.md; sin gameplay nuevo durante esta entrevista.

## Ronda 1: decisiones para poder jugar la primera misión

1. ¿Qué hace interesante al protagonista: combatiente, técnico que abre accesos o superviviente improvisado? ¿Qué habilidad propia tendría? Propuesta para discutir: técnico, sin cerrar su habilidad todavía.
2. ¿Prefieres infectados rápidos y agresivos, lentos y resistentes o una mezcla? Para el primer enemigo, elegir solo un comportamiento. Origen de la infección puede esperar.
3. Para la esquiva corta, ¿aceptas probar sin invulnerabilidad, con espera breve entre usos y sin stamina inicialmente? ¿Puede cancelar recarga o interacción? Todo esto es propuesta de prueba, no regla aprobada.
4. ¿Cuerpo a cuerpo rápido con arma de apoyo o arma equipable? ¿Empuja para ganar espacio o sirve principalmente para matar?
5. Si caes solo, ¿reinicias desde checkpoint o tienes oportunidad de levantarte? Propuesta: checkpoint antes de defender, restaura salud y munición inicial y reinicia enemigos/puerta de esa etapa; repetir sin límite para probar. No cambia el reinicio completo confirmado para difícil.
6. Para la primera build, ¿aceptas seleccionar entre dos armas iniciales y recoger una sustituta durante la misión? ¿Qué tipos quieres: pistola, escopeta o fusil? Cantidades y tipos pendientes de aceptación.

## Ronda 2: misión y presentación

Definir por qué se abre la puerta y qué hay al otro lado; cuánto dura el aguante; cómo escala amenaza sin exigir multitudes; cuándo se reúne el equipo; guion breve de inicio/cierre; cuál referencia visual priorizar y grado de acabado realista o estilizado. Aprobar una muestra de sala y HUD antes de ampliar pantallas. Aclarar qué significa «watcher» si vuelve a usarse como nombre de asset o referencia.

## Ronda 3: progreso y juego completo

Definir primera habilidad y perk, efecto verificable, recompensa por victoria/fracaso, persistencia de compras y hallazgos. Acordar cantidad de misiones tras medir una; reglas de cooperación, máximo de jugadores, conexión requerida, opciones/accesibilidad y evaluación docente. No volver a preguntar Windows, Fusion, campaña de avance/aguante, juego solo o movilidad confirmados.

## Método

Registrar cada respuesta aceptada en DECISIONS y BRIEFING, actualizar las secciones afectadas del GDD y regenerar/verificar su PDF cuando cambie el diseño. Mantener propuestas identificadas. MVP_PLAN se ajusta después; no despachar tareas de implementación con reglas incompatibles o abiertas que afecten su resultado.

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
