# Plan de desarrollo del MVP

Fecha: 2026-11-02. Coordinador e integrador: Codex. Fuente de diseño: GDD.md v0.3. Complementa CHECKLISTS.md; no sustituye el plan del juego completo.

## Alcance confirmado y límites

Ronda 4 (2026-11-03): activación única de puerta y supervivencia hasta apertura; botiquines recogibles de uso manual; muestra visual semirrealista. Incluir estado de curación en MVP-03 y subdividir su implementación dentro de MVP-08 antes de despachar. MVP-02 debe buscar proporciones humanas y entorno industrial creíble con detalle moderado. No usar el criterio anterior de industrial estilizado como dirección aprobada. Duraciones/cantidades y reglas de uso de botiquín aún por proponer/validar.

Ronda 3 (2026-11-03): prioridad al primer incremento sin habilidades propias ni árbol de perks por instrucción del autor; mejoras por personaje se concretarán después. MVP-03 y movimiento no dependen de elegir una habilidad. MVP-15 permanece pendiente para el alcance completo; revisar su inclusión/cierre con el autor después del incremento, sin eliminar requisitos. Recoger reemplaza equipada y deja anterior recuperable; stamina regenera tras pausa; machete agotado golpea lento/débil.

Seguimiento ronda 2 (2026-11-03): carga MVP pistola/machete, dos espacios compartidos, fusil cercano sustituye una de ellas; correr/esquivar/machete gastan stamina, esquiva reduce parcialmente daño y cancela recarga. Primera misión cruza zona infestada hacia punto seguro, con cinemáticas inicial/final sin doblaje. GDD/PDF sincronizados. Cuerpo a cuerpo y recursos de checkpoint normal solo ya están resueltos; las menciones anteriores de pendiente se limitan ahora a balance, cooperación y reglas restantes.

Seguimiento 2026-11-03: autor acepta personaje principal prácticamente humano y probar desplazamiento corto para la esquiva. Interrupciones, invulnerabilidad y balance siguen abiertos. Cuatro referencias candidatas preservadas en [References/Visual/README.md](References/Visual/README.md). Entrevista por rondas en [DESIGN_INTERVIEW.md](DESIGN_INTERVIEW.md); no se implementa gameplay durante la definición.

El autor acepta una misión corta de avance, activación de puerta, aguante y llegada, en acceso industrial. Confirma para el MVP movilidad completa (agachado, salto y esquiva), selección de equipo, armas recogibles, cinemáticas y contenido. No se aprueba el aplazamiento general propuesto anteriormente. La cámara sobre el hombro, combate y presentación básica forman parte del recorrido aceptado. La movilidad está confirmada en diseño, no implementada.

La presentación deseada del martes 3 de noviembre será en solitario, en laptop con internet; no exige mostrar multiplayer. El juego completo conserva Fusion y cooperación. Presentar una build individual no valida multiplayer. No existe garantía de completar este alcance para esa fecha: se entregará evidencia del incremento realmente terminado, identificando pendientes.

La misión tendrá un escenario compacto y una secuencia de avance/aguante/llegada. Duración total de 3–5 minutos y defensa de unos 45 segundos siguen siendo valores propuestos para probar. No se fija cantidad adicional de mapas o enemigos bajo la palabra «contenido».

Amenaza pendiente: preferencia por algo parecido a zombis/infectados; Resident Evil e infectados por cordyceps son referencias, no autorización para copiar personajes, arte o historia. Robots no aprobados. Las referencias visuales adicionales llegarán después; «watcher» requiere aclaración antes de interpretarlo como un asset concreto.

Falta confirmar antes de sus tareas: forma de esquiva e interrupciones; modalidad cuerpo a cuerpo; incapacitación/checkpoint y recursos; primer personaje/habilidad; recompensa/perk/guardado; contenido y duración de cinemáticas. No se considera aprobado quitar estas funciones por aceptar el resto del alcance. Hora y rúbrica de revisión no comunicadas.

## Base existente

Unity 6000.5.6f1, URP y paquetes documentados instalados. Fusion 2.1.3 Build 2390 tiene conexión técnica editor/build en la misma laptop (NET-01A). No hay gameplay propio ni assets de personajes seleccionados. No reinstalar ni repetir pruebas técnicas sin una causa concreta. Pendiente PC/laptop para validar la red entre equipos.

## Reglas de ejecución y contratos

Todas las tareas siguientes están pendientes. Solo se inicia una cuando sus dependencias están validadas y sus decisiones abiertas están resueltas. Cada ID MVP descompone IDs existentes, no marca estos últimos como completados. Cada entrega incluye commit y evidencia; Codex mantiene STATE, CHECKLISTS y DECISIONS. El autor prueba jugabilidad después del commit técnico.

Rutas de la tabla relativas a la raíz. Base de assets propia: `Game/Assets/_Project/`. Se permiten los `.meta` correspondientes. Las rutas propuestas aún no existen salvo Tests/Fusion; Codex confirma convenciones en MVP-03 antes de crear código. No modificar SDK, paquetes ni configuración secreta. Cada agente modifica solo rutas de su encargo. Antigravity y OpenCode no controlan Unity hasta transferencia expresa. Trabajo simultáneo: checkouts separados, sin superponer archivos; integración secuencial por Codex. No se han lanzado ni despachado agentes.

Contratos propuestos que debe cerrar MVP-03: entrada de jugador separada de simulación; cámara local; autoridad de daño/objetivos; equipo identificado por ID; estado de misión con etapa, progreso y resultado; UI consumidora del estado, sin aplicar daño ni avanzar objetivos. Una partida individual debe reutilizar las reglas de simulación previstas para Fusion, sin crear un segundo juego offline. Topología y firmas exactas se revisan contra el SDK instalado, no se inventan aquí como hechos.

## Orden y tareas

Cada dependencia aparece exclusivamente en una fila anterior. Las pruebas indicadas son por ejecutar. Además de su prueba específica, toda implementación Unity requiere importación/compilación terminadas, revisión de errores y diff; cambios de red requieren dos clientes reales, aunque ambos procesos corran en laptop.

| ID / relación checklist | Depende de | Responsable / archivos permitidos | Entrega, aceptación y prueba |
| --- | --- | --- | --- |
| MVP-01 / MVP-PLAN-01, REV-01 | Ninguna | Codex + autor; Docs/MVP_PLAN.md, Docs/DECISIONS.md | Cerrar reglas abiertas necesarias para cada incremento y distinguir alcance final del MVP y corte de revisión. Registrar respuestas; revisión documental del autor. Alcance principal registrado; reglas abiertas pendientes. |
| MVP-02 / ART-01A | MVP-01 | Antigravity; Docs/Assets/MVP_CANDIDATES.md | Lista corta de humanoide, clips de movilidad/combate y entorno industrial: origen, licencia, coste, rig, clips faltantes. Sin comprar, descargar ni instalar. Aceptación: candidato realizable aprobado por autor; verificar fuentes y faltantes. Enemigo final puede esperar a MVP-08. |
| MVP-03 / PLAN-DEP-01 | MVP-01 | Codex; Docs/Contracts/MVP.md | Contratos exactos de input, estado, autoridad, equipo, misión y presentación; rutas/clases antes de encargos de código. Revisar productores/consumidores, solo y dos clientes. No codificar sistemas en esta tarea. |
| MVP-04 / ART-01A, ANIM-01B | MVP-02, MVP-03 | Codex; Game/Assets/_Project/Art/, Animations/, Prefabs/Characters/, Docs/Tests/MVP-04.md | Importar humanoide/clips autorizados, Avatar y prefab persistente. Probar escala, rig, transiciones disponibles y licencia en Unity; registrar faltantes, sin afirmar animación final. |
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

Todavía no hay encargos de implementación listos: MVP-01 necesita resolver las reglas que afecten al primer incremento y MVP-03 debe fijar contratos. Después, Antigravity recibe MVP-02; OpenCode puede preparar la revisión documental MVP-17 cuando existan sus entradas. Codex lleva contratos, Unity e integración. Los prompts usan CHAT_HANDOFF.md con IDs, commits y rutas exactas; el autor los transmite a los otros clientes. No asignar STATE.md simultáneamente.

## Validación de este plan

Revisión documental: dependencias hacia filas anteriores, rutas separadas por encargo, decisiones pendientes explícitas y conservación de requisitos del juego completo. No se ejecutó Unity, build ni gameplay para redactarlo. El GDD y su PDF no cambian: este documento concreta producción y alcance de revisión, sin reescribir el diseño.
