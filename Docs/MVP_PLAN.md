# Plan de desarrollo del MVP

Vigencia al 2026-11-13. Este plan conserva el orden y contratos del primer MVP. Los resultados, ampliaciones del Nivel 1 y pendientes actuales están en [STATE](STATE.md) y [MVP_RESUME](MVP_RESUME.md). Para repartir trabajo nuevo consulta [AGENT_EFFICIENCY](AGENT_EFFICIENCY.md).

Fecha: 2026-11-02. Coordinador e integrador: Codex. Fuente de diseño: GDD.md v0.3. Complementa CHECKLISTS.md; no sustituye el plan del juego completo.

## Estado real de implementación

Actualización 2026-11-05: pausa revocada por el autor. Mission01 tiene prototipo funcional y correcciones de cámara/animación/pickups/reinicio; build Windows del gameplay generada una vez y prueba parcial de dos procesos en laptop. Estado y límites en MVP_RESUME.md y Tests/MVP-FIX-01.md. No declarar MVP completo ni tareas de la tabla validadas por existir código. La tabla conserva dependencias/contratos originales; las reglas abiertas del producto siguen pendientes. Pruebas habituales en Play Mode, sin build por cada prueba.

## Alcance confirmado y límites

Inicio autorizado por el autor: maniquíes grises propios decentes para jugador/enemigo y escenario industrial con geometría propia sin assets externos. Contrato inicial MVP-03 redactado y bloque MVP-03S estático creado. MVP-02C sustituye búsqueda de packs como primer encargo artístico; no equivale a modelos ya hechos. Ver Docs/Tasks/MVP-02C.md y Tests/MVP-SCENE-01.md.

Aclaración de producción posterior: prioridad a assets propios con Blender y apoyos por evaluar; grayboxing o recursos provisionales del MVP son propuestas aún no elegidas. MVP-02 debe entregar plan de producción y alternativas provisionales separadas. No asumir packs finales comprados. Coplay se comprueba al recibir orden de empezar, sin repetir instalaciones.

Estado consolidado al 2026-11-03; sustituye los pendientes resueltos de las rondas de entrevista. Referencia de decisiones: GDD.md y DECISIONS.md.

- La misión industrial corta fue el alcance inicial del MVP. El autor amplió su sucesora, Nivel 1, a acceso, galería de bombas, patio y evacuación. Objetivo de 10–15 minutos por partida, pendiente de cronometrar y equilibrar. Ver GDD 5.5.
- Varios personajes humanos/clases; combatiente probable para MVP. Sin habilidades propias ni árbol de perks durante el primer incremento, por decisión del autor. Mejoras por personaje pendientes para una fase posterior; no se eliminan del producto.
- Movilidad completa, cámara hombro/apuntado, agachado, salto y esquiva corta. Correr/esquivar/machete consumen stamina; regenera tras pausa. Esquiva cancela recarga y reduce parcialmente daño. Sin stamina no corre/esquiva; machete golpea más lento y débil. Cifras e interrupciones restantes pendientes de prueba.
- Dos espacios compartidos. Inicio pistola/machete, fusil cercano. Recoger sustituye equipada y deja anterior recuperable. Selección de equipo y armas recogibles permanecen en alcance.
- Primer infectado lento y resistente; arte/origen pendientes. Botiquines recogibles/manuales; tiempo/cantidad/capacidad/cancelación por concretar antes de implementarlos.
- Normal solo: checkpoint restaura instantánea del estado al llegar (equipo/recursos/posición) y reinicia enemigos/objetivos de etapa. Difícil: reinicio completo. Intentos y detalle cooperativo abiertos.
- Muestra semirrealista, entorno creíble, proporciones humanas y detalle moderado. Referencias candidatas en References/Visual/README.md; assets/licencias por aprobar antes de importar.
- Cinemáticas breves inicio/final, texto/subtítulos y sin doblaje inicial. Guion, duración y salto pendientes; contenido adicional no cuantificado.

La presentación deseada del martes 3 de noviembre es individual en laptop con internet, sin exigir mostrar multiplayer. El producto conserva Fusion/cooperación; presentación individual no valida red. No se garantiza completar todo el alcance en esa fecha. Hora/rúbrica pendientes; no bloquean preparar el primer incremento.

Ya puede empezar la preparación: contratos, selección de assets y guiones de prueba. Ver [MVP_ASSIGNMENTS.md](MVP_ASSIGNMENTS.md) para los encargos listos. MVP-01 tiene alcance suficiente validado para esas tareas; no representa cierre de todas las reglas del juego completo.

## Base existente

Unity 6000.5.6f1, URP y paquetes documentados instalados. Fusion 2.1.3 Build 2390 tiene conexión técnica editor/build en la misma laptop (NET-01A). No hay gameplay propio ni assets de personajes seleccionados. No reinstalar ni repetir pruebas técnicas sin una causa concreta. Pendiente PC/laptop para validar la red entre equipos.

## Reglas de ejecución y contratos

Estado: alcance de MVP-01 validado para preparación del primer incremento; implementación y entregables de las otras tareas pendientes. Solo se inicia una cuando sus dependencias están validadas y sus decisiones abiertas están resueltas. Cada ID MVP descompone IDs existentes, no marca estos últimos como completados. Cada entrega incluye commit y evidencia; Codex mantiene STATE, CHECKLISTS y DECISIONS. El autor prueba jugabilidad después del commit técnico.

Rutas de la tabla relativas a la raíz. Base de assets propia: `Game/Assets/_Project/`. Se permiten los `.meta` correspondientes. Las rutas propuestas aún no existen salvo Tests/Fusion; Codex confirma convenciones en MVP-03 antes de crear código. No modificar SDK, paquetes ni configuración secreta. Cada agente modifica solo rutas de su encargo. Antigravity y OpenCode no controlan Unity hasta transferencia expresa. Trabajo simultáneo: checkouts separados, sin superponer archivos; integración secuencial por Codex. No se han lanzado ni despachado agentes.

Contratos propuestos que debe cerrar MVP-03: entrada de jugador separada de simulación; cámara local; autoridad de daño/objetivos; equipo identificado por ID; estado de misión con etapa, progreso y resultado; UI consumidora del estado, sin aplicar daño ni avanzar objetivos. Una partida individual debe reutilizar las reglas de simulación previstas para Fusion, sin crear un segundo juego offline. Topología y firmas exactas se revisan contra el SDK instalado, no se inventan aquí como hechos.

## Orden y tareas

Cada dependencia aparece exclusivamente en una fila anterior. Las pruebas indicadas son por ejecutar. Además de su prueba específica, toda implementación Unity requiere importación/compilación terminadas, revisión de errores y diff; cambios de red requieren dos clientes reales, aunque ambos procesos corran en laptop.

| ID / relación checklist | Depende de | Responsable / archivos permitidos | Entrega, aceptación y prueba |
| --- | --- | --- | --- |
| MVP-01 / MVP-PLAN-01, REV-01 | Ninguna | Codex + autor; Docs/MVP_PLAN.md, Docs/DECISIONS.md | Cerrar reglas abiertas necesarias para cada incremento y distinguir alcance final del MVP y corte de revisión. Registrar respuestas; revisión documental del autor. Preparación del primer incremento habilitada por las cuatro rondas aceptadas. Reglas de fases posteriores siguen abiertas; no bloquean MVP-02, MVP-02B ni MVP-03. |
| MVP-02 / ART-01A | MVP-01 | Antigravity / Argon; Docs/Assets/MVP_CANDIDATES.md | Propuesta de producción propia de humanoide, clips y entorno industrial; opciones provisionales separadas. Documentar origen, licencia, coste y faltantes cuando intervengan bases externas. Sin comprar, descargar ni instalar. Aceptación: candidato realizable aprobado por autor; verificar fuentes y faltantes. Enemigo final puede esperar a MVP-08. |
| MVP-02B / H1-QA | MVP-01 | OpenCode / DeepSeek; Docs/Tests/MVP_MOVEMENT_CASES.md | Transcribir doce casos acordados de movimiento/cámara/stamina a guion manual; numeración y expectativas completas, sin inventar cifras ni resultados. Encargo exacto en MVP_ASSIGNMENTS.md. |
| MVP-03 / PLAN-DEP-01 | MVP-01 | Codex; Docs/Contracts/MVP.md | Contratos exactos de input, estado, autoridad, equipo, misión y presentación; rutas/clases antes de encargos de código. Revisar productores/consumidores, solo y dos clientes. No codificar sistemas en esta tarea. |
| MVP-02C / ART-01A | MVP-03 | Antigravity / Argon; rutas exactas en Docs/Tasks/MVP-02C.md | Dos maniquíes grises propios, rig/pesos, fuentes Blender, FBX y QA visual; sin Unity ni packs/servicios de pago. Encargo listo sin despachar. |
| MVP-03S / MIS-AV-01A preparación | MVP-03 | Codex; Scenes/Mission01_Blockout.unity, Art/Materials y Docs/Tests/MVP-SCENE-01.md | Bloque estático persistente industrial guardado y render revisado; sin gameplay. No requiere humanoides para definir espacio. |
| MVP-04 / ART-01A, ANIM-01B | MVP-03, MVP-02C | Codex; Game/Assets/_Project/Art/, Animations/, Prefabs/Characters/, Docs/Tests/MVP-04.md | Importar humanoide/clips autorizados, Avatar y prefab persistente. Probar escala, rig, transiciones disponibles y licencia en Unity; registrar faltantes, sin afirmar animación final. |
| MVP-05 / NET-02A, SOLO-01 | MVP-03 | Codex; Game/Assets/_Project/Scripts/Session/, Scenes/Boot.unity, Prefabs/Session/, Docs/Tests/MVP-05.md | Arranque individual y ciclo de sesión reutilizable, sin exigir segundo jugador. Probar inicio/salida/reinicio; si modifica conexión, dos procesos. No usar GUI de diagnóstico como menú final. |
| MVP-06 / MOV-01A, CAM-01A | MVP-04, MVP-05 | Codex; Game/Assets/_Project/Scripts/Player/, Scripts/Camera/, Prefabs/Characters/, Prefabs/Camera/, Docs/Tests/MVP-06.md | Caminar/correr, ratón, cámara hombro y apuntado. Validar paredes, obstrucción y control local; dos clientes para propiedad/sincronización. Prueba humana de encuadre y respuesta. |
| MVP-07 / MOV-01B, MOV-01C, ANIM-01B | MVP-06 | Codex; mismas rutas de jugador, Game/Assets/_Project/Animations/, Docs/Tests/MVP-07.md | Agachado con techo, salto/aterrizaje, esquiva elegida con autor. Probar colisiones, interrupciones, animaciones y dos clientes; no introducir stamina/invulnerabilidad por suposición. |
| MVP-08 / AI-01A, COM-01A, COM-02A | MVP-02, MVP-03, MVP-07 | Codex; Game/Assets/_Project/Scripts/Combat/, Scripts/Enemies/, Prefabs/Enemies/, Prefabs/Weapons/, Docs/Tests/MVP-08.md | Un arma, recarga, daño, enemigo humanoide navegando/atacando y cuerpo a cuerpo según decisión MVP-01. Aprobar referencia enemiga antes de asset final; probar impacto único, muerte, obstáculos y autoridad con dos clientes. Dividir en subencargos antes de implementar si excede una sesión. |
| MVP-09 / GEAR-01A | MVP-08 | Antigravity; Game/Assets/_Project/Scripts/Equipment/, Data/Equipment/, Docs/Tests/MVP-09.md | Modelo de equipo inicial y sustitución por arma recogida según contrato MVP-03. Pruebas de selección válida/inválida, propiedad y recogida única. Sin editar escenas/prefabs; Codex integra en MVP-12. |
| MVP-10 / INT-01A, MIS-02A, MIS-02B | MVP-03, MVP-08 | Codex; Game/Assets/_Project/Scripts/Mission/, Scripts/Interaction/, Docs/Tests/MVP-10.md | Estado avance/activación/aguante/destino, resultado único y reset. Probar cancelación, temporizador, transiciones inválidas y dos clientes; ningún reloj solo visual controla la victoria. |
| MVP-11 / UI-03A, UI-01A, UI-LOBBY-01 | MVP-03, MVP-09, MVP-10 | Antigravity; Docs/UI/MVP_SPEC.md | Especificación corta de menú/preparación con personaje, selección, HUD, resultado y errores. Campos y acciones ligados a contratos; revisión de legibilidad y cobertura de estados. Sin elegir framework ni crear UI runtime por suposición. |
| MVP-12 / MIS-AV-01A, GEAR-01A | MVP-07, MVP-09, MVP-10 | Codex; Game/Assets/_Project/Scenes/Mission01.unity, Prefabs/Level/, Scripts/Equipment/, Docs/Tests/MVP-12.md | Escenario persistente industrial: avance, puerta, defensa y destino; recogida y equipo conectados. Probar ruta solo, sin bloqueos ni referencias perdidas; integración de red con dos clientes. Duraciones se ajustan jugando. |
| MVP-13 / UI-01A, UI-01B, AUDIO-01A, ACC-01A | MVP-05, MVP-11, MVP-12 | Codex; Game/Assets/_Project/UI/, Audio/, Scripts/Presentation/, Scenes/Boot.unity, Scenes/Mission01.unity, Docs/Tests/MVP-13.md | Integrar menú/preparación, HUD, resultados/repetir, audio crítico y errores. Probar teclado/ratón, 720p/1080p, cambios de arma/salud/objetivo y nueva partida limpia. Consultar skills UI/visual antes de construir. |
| MVP-14 / CHECK-01, COOP-01A | MVP-12, MVP-13 | Codex; Game/Assets/_Project/Scripts/Mission/, Scripts/Player/, Scenes/Mission01.unity, Docs/Tests/MVP-14.md | Implementar fracaso/checkpoint y cooperación según reglas cerradas en MVP-01. Probar solo y dos clientes, recursos restaurados, derrota/reinicio y salida. No suponer que «no mostrar red» elimina cooperación del producto. |
| MVP-15 / CLASS-01A, ECON-01A, PROG-01A, SAVE-01A | MVP-09, MVP-13, MVP-14 | Codex; Docs/Contracts/Progression.md; rutas de implementación se autorizan al cerrar reglas | Cerrar primero personaje/habilidad, primer perk, recompensa y guardado con autor. Después subdividir implementación y pruebas de compra, efecto, persistencia y pago único. Bloque pendiente de definición: no autoriza omisión ni implementar economía inventada. |
| MVP-16 / NAR-01A | MVP-12, MVP-13 | Codex + autor; Docs/Narrative/MVP.md, Game/Assets/_Project/Timeline/, Scenes/Mission01.unity, Docs/Tests/MVP-16.md | Guion mínimo de inicio/cierre aprobado antes de Timeline; cinemáticas breves con retorno correcto al control. Probar comienzo/fin/repetición y coherencia de misión; duración y posibilidad de saltar por decidir. |
| MVP-17 / ASSET-01A, QA-01A | MVP-02, MVP-11 | OpenCode; Docs/Assets/MVP_CREDITS_REVIEW.md, Docs/Tests/MVP_DEMO_SCRIPT.md | Revisar créditos/licencias de selecciones y redactar guion de prueba derivado del alcance. Identificar referencias ausentes y casos éxito/fracaso/reinicio/equipo/movilidad. No declarar pruebas ejecutadas; Codex coteja assets finalmente integrados. |
| MVP-18 / REL-01, FEEL-01A, QA-01A | MVP-13, MVP-14, MVP-15, MVP-16, MVP-17 | Codex + autor; Docs/Tests/MVP-18.md, Docs/STATE.md, Docs/CHECKLISTS.md; EditorBuildSettings por Coplay | Build completa MVP identificada por commit, recorrido solo y prueba humana; red se valida separadamente con dos procesos y PC/laptop cuando disponible. Registrar rendimiento observado y limitaciones. Corregir mediante tareas acotadas. No marcar cierre mientras falten bloques aceptados. |

MVP-08 y MVP-15 son bloques que necesitan subdivisión antes de recibir código; no se entregan como encargos amplios a un apoyo. Las demás fichas también se concretan con interfaces MVP-03 y commits de dependencias al despachar.

## Incrementos y corte del martes

1. Base jugable: MVP-01 a MVP-07, con elección visual y contratos. Primer objetivo de revisión humana: movimiento/cámara completos.
2. Misión funcional: combate, equipo, objetivos, escenario y presentación hasta MVP-13. Mostrar solo lo realmente validado; una ruta incompleta se llama avance parcial.
3. MVP completo: reglas de derrota/progreso, cinemáticas, revisión de assets y build MVP-18. No convertir la fecha del martes en autorización para quitar funciones.

Si el martes llega antes del incremento completo, Codex crea una tarea de build de corte con las dependencias que sí estén validadas y lista explícita de ausencias; no marca MVP-18 ni requisitos completos. No requiere PC ni demostración multiplayer para la presentación individual.

## Primer reparto preparado

Encargos ejecutables en [MVP_ASSIGNMENTS.md](MVP_ASSIGNMENTS.md): MVP-02 para Antigravity/Argon y MVP-02B para OpenCode/DeepSeek. Codex conserva MVP-03, networking e integración. Son tareas independientes que dependen solo del alcance inicial ya aceptado. Modelos solicitados por el autor, disponibilidad/selección no comprobadas en esos clientes. No se han despachado encargos.

En un checkout compartido se ejecutan secuencialmente con transferencia de control. Para paralelismo usar ramas/checkouts separados. Unity sigue teniendo un controlador por instancia. Contratos exactos y assets aprobados son prerrequisitos de las tareas de implementación consumidoras, no de estos dos encargos documentales.

## Validación de este plan

Revisión documental: dependencias hacia filas anteriores, rutas separadas por encargo, decisiones pendientes explícitas y conservación de requisitos del juego completo. No se ejecutó Unity, build ni gameplay para redactarlo. El GDD y su PDF no cambian: este documento concreta producción y alcance de revisión, sin reescribir el diseño.
