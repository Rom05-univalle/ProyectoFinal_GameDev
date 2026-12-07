# Checklists de producción

Las casillas indican verificación completa, no intención. Estado al 2026-12-06: `Mission01` («Abrir paso»), `Mission02` («Avenida cortada»), `Mission03` («Línea subterránea»), `Mission04` («Viaducto roto») y `Mission05` («Núcleo del laboratorio», cierre final de campaña con extracción aérea) están implementados y validados en Play Mode con el elenco de 4 operadores (`CHAR-POLISH-01`), mejoras cooperativas (`COOP-FEEDBACK-01/02`), física de escaleras (`MISSION03-03`), cámara Opción A blindada (`CAMERA-WALL-GUARD-01`), pulido de campaña (`CAMPAIGN-POLISH-01`) y el sistema de combate/VFX/audio (`GAME-FEEL-01/02/02B`). Siguiente decisión abierta en H5/H6: prueba jugable humana de `Mission05` y campaña completa, validación cooperativa en `2+` clientes sobre Photon Cloud, priorización de `VISUAL-PARITY-01` y generación de build Windows final. Las casillas de aceptación humana completa y red en `2+` clientes permanecen abiertas hasta su validación real. Ver [STATE](STATE.md) y [MVP_RESUME](MVP_RESUME.md). Referencia: [GDD.md](GDD.md) v0.3 y [BRIEFING.md](BRIEFING.md).

## Cómo usar las tareas

La lista actual agrupa hitos y aún no constituye el orden completo de ejecución. Antes de repartir implementaciones, descomponerlas con dependencias explícitas hacia tareas anteriores según WORKFLOW.md. Cruces y borrador en PRE_MVP_REVIEW.md; alcance MVP pendiente de aprobar.

Antes de implementar elegir un ID, su alcance y aceptación. Estados: pendiente, en curso, bloqueada, implementada pendiente de prueba humana, validada. Registrar el estado concreto de la tarea activa en `STATE.md`. Una casilla se marca cuando se cumple su criterio; no marcar jugabilidad solo por compilar.

## H0 - Diseño y preparación

Entregas de apoyo revisadas 2026-11-03: MVP-02B aceptado documentalmente (756c20e); MVP-02C entregado como candidato Blender/FBX (155843f), revisión visual de Codex realizada; importación/Avatar/clips Unity pendientes en MVP-04. Evidencia MVP-DELIVERIES-01.md. Reparto actualizado y regla antiiteración en AGENTS 16/AGENT_EFFICIENCY; no marcar gameplay por estas entregas.

Inicio 2026-11-03: contrato inicial MVP-03 redactado y MVP-03S bloque espacial estático guardado/revisado, sin cerrar gameplay. Encargos listos MVP-02C (Antigravity, maniquíes Blender) y MVP-02B (OpenCode, casos de prueba). Detalles/pendientes en STATE y MVP_ASSIGNMENTS.

Preparación habilitada (2026-11-03): alcance inicial suficiente para MVP-02, MVP-02B y MVP-03. Encargos con rutas/aceptación en MVP_ASSIGNMENTS.md. MVP-PLAN-01 completo sigue abierto por reglas de fases posteriores; PLAN-DEP-01 completo espera contratos/subdivisiones, sin bloquear esos encargos iniciales.

Actualización del 2026-11-02: [MVP_PLAN.md](MVP_PLAN.md) contiene el alcance principal aceptado, IDs, dependencias, rutas, responsables y pruebas. Movilidad completa, equipo, armas recogibles y cinemáticas siguen dentro del MVP. Presentación individual en laptop; no valida red. MVP-PLAN-01 y PLAN-DEP-01 siguen abiertos por reglas concretas y subdivisión de bloques pendientes. Sin gameplay nuevo.

- [x] DOC-05: auditar pendientes, puentes y acceso Photon tras cambio de red; Tests/H0-MVP-REVIEW.md y PRE_MVP_REVIEW.md.
- [ ] MVP-PLAN-01: aprobar alcance y criterios de demostración para el MVP deseado del martes 3 de noviembre; aclarar rúbrica y separar funciones posteriores.
- [ ] PLAN-DEP-01: descomponer la checklist con dependencias hacia tareas anteriores, responsables, rutas/contratos, aceptación y coordinación; corregir cruces entre hitos sin cambiar requisitos por silencio.
- [x] OBS-01: Obsidian 1.14.5 instalado en laptop y abierto como vault conservando documentación única; configuración local `.obsidian/` excluida en `.gitignore`. Ver Tests/OBS-01.md.

- [x] DOC-01: redactar GDD inicial; actualizar a v0.3 con campaña de avance/aguante, perks y herramientas documentadas.
- [x] DOC-02: documentar reglas, continuidad y estructura del repositorio.
- [x] DOC-03: preparar guía de instalación por equipo y registro de herramientas.
- [ ] REV-01: autor revisa GDD, cámara y alcance de primera misión.
- [x] BRF-01: primera entrevista de cuatro rondas registrada; respuestas cerradas y pendientes diferenciadas en BRIEFING.md.
- [ ] REV-02: docente revisa concepto, rúbrica y definición de duración [REQ-03].
- [x] SET-01: crear proyecto Universal 3D en `Game/` y registrar `ProjectVersion.txt` (6000.5.6f1; URP 17.5.0).
- [x] SET-02: comprobar coincidencia de versión de Unity y módulos en ambos equipos. Evidencia en Tests/SET-02.md.
- [x] SET-03: Coplay 10.3.0 instalado y puente verificado por MCP en PC y laptop; lectura/escritura/Play Mode y autoarranque comprobados. Evidencia SET-03.md.
- [ ] SET-04: ejecutar prompt de lectura desde agentes Codex/Antigravity después de recargar; Antigravity verificado en PC y con ejecución nativa en laptop, Codex con lectura nativa en laptop comprobada en H0-LAPTOP-REVIEW; enumeración explícita del recurso de instancias pendiente; ver Tests/SET-04.md. Un controlador de editor a la vez.
- [x] SET-05: diez skills fijadas y validadas estáticamente en PC y laptop; catálogos de ambos clientes comprobados, arquitectura leída en Codex y las diez skills leídas en Antigravity. Ver SKILLS.md y Tests/SET-05.md.
- [x] SET-06: clonar/sincronizar en laptop y comprobar actualización de documentación, GDD/PDF y proyecto Game/. Evidencia en Tests/SET-06.md.
- [x] SET-07: primera build Windows Mono de SampleScene exitosa y ejecutable renderizado fuera del editor en PC y laptop; advertencias registradas en Tests/SET-07.md.

- [x] SET-08: cuatro guías comunitarias adicionales adaptadas y validadas estáticamente; catálogos y lectura explícita de las catorce skills Unity confirmados en Codex y Antigravity. Ver Tests/SET-08.md.

- [ ] SET-09: Blender/MCP/Rigify y 14 skills adicionales instalados y probados en laptop; catálogo de 28 skills en Codex/Antigravity, autoarranque y llamadas MCP nativas en Antigravity verificados; pendiente llamada nativa con Blender abierto en Codex y preparación del otro equipo según BLENDER_SETUP.md. Ver Tests/SET-09.md.

- [x] SET-10: paquetes aceptados instalados y comprobados técnicamente en laptop. Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 en Tests/SET-10.md; Fusion 2.1.3 Build 2390, App ID local y conexión básica en Tests/NET-01A.md. Instalación no equivale a sistemas jugables implementados.

- [x] SET-11: DOTween 1.3.045 y NaughtyAttributes 2.1.6 instalados desde Asset Store en laptop; setup, compilación, prueba DOFade en Play Mode y build Windows ejecutada. La integración en pantallas/inspectores propios y el otro equipo siguen pendientes. Fusion mantiene la prioridad de NET-01A. Ver Tests/SET-11.md.

## H1 - Base multiplayer [NET-01, NET-02, MOV-01]

Al 2026-11-13 H1 sigue activo. La comprobación de equipo con dos procesos en laptop fue parcial y se hizo desde el host. Quedan la aceptación humana y el recorrido cooperativo desde ambos clientes. [Estado](STATE.md) y [criterios por cambio](RECENT_WORK.md).

2026-11-15. Dos procesos de la misma revisión en laptop mostraron objetivos compartidos y el cliente pudo disparar con munición independiente. Falta comprobar teclado remoto, resultados y retorno de ambos, y ejecutar NET-01B en equipos separados. [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md).

Actualización 2026-11-05: correcciones de presentación/ciclo de vida y primera build Windows del gameplay comprobadas técnicamente. Dos procesos en laptop conectan con autoridades distintas; movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se cierra cooperación completa, red entre equipos ni aceptación humana. Ver Tests/MVP-FIX-01.md y MVP_RESUME.md. Pruebas habituales en Play Mode; sin build por cada ajuste.

Cierre por pausa del autor (2026-11-03): código Single/Host/Client y controlador/cámara presentes en Mission01; Single comprobado parcialmente, dos clientes con gameplay y prueba humana pendientes. No marcar casillas de multiplayer ni fluidez como verificadas. Primera misión, equipo, enemigo, HUD, checkpoint y Timeline implementados inicialmente; evidencia MVP-PLAY-01.md y pendientes MVP_RESUME.md.

- [x] NET-01A: Fusion 2.1.3 Build 2390 importado, compatibilidad empírica con 6000.5.6f1, App ID configurado localmente, build Windows y conexión Host/Client editor+ejecutable comprobadas en laptop. Sin gameplay; la prueba PC/laptop de NET-01B sigue pendiente. Ver Tests/NET-01A.md y PHOTON_SETUP.md.
- [x] NET-02A: crear/unirse a sala por código, mostrar participantes y errores. Comprobado con dos procesos locales. Quedan cuatro participantes simultáneos y PC/laptop en NET-01B. [NET-02A](Tests/NET-02A.md).
- [ ] MOV-01A: movimiento y cámara de dos jugadores sin controlar al compañero.
- [ ] CAM-01A: encuadre sobre el hombro y acercamiento suave al apuntar; comprobar paredes y obstrucción de disparo.
- [ ] MOV-01B: agacharse y levantarse con espacio válido; salto/aterrizaje y esquiva con colisiones.
- [ ] MOV-01C: probar desplazamiento corto y voltereta con el autor antes de cerrar la modalidad de esquiva.
- [ ] SOLO-01: permitir partida de una persona real; no depender de bots aliados ni interacciones simultáneas obligatorias.
- [ ] ANIM-01B: transiciones fluidas de locomoción/apuntado/acciones, sin cortes o deslizamientos notorios, en ambos clientes.
- [ ] NET-01B: verificar en PC y laptop, con dos procesos/clientes reales.
- [ ] NET-02B: probar salida de cliente y host; mensajes y retorno al menú.
- [ ] H1-QA: revisión humana de movimiento, cámara y claridad de sala.

## H2 - Primera misión de campaña [MIS-AV-01]

2026-11-15. Play Mode confirma por pruebas dirigidas el fracaso, el checkpoint normal, el reinicio difícil, el sellado, los resultados y la vuelta a MainMenu. Quedan la ruta jugada completa, la aceptación de los objetivos y las mediciones comparables. [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md).

2026-11-10. Se corrigió el corte de refuerzos antes de terminar la defensa de las bombas. [NIVEL1-04](Tests/NIVEL1-04.md).

ENV-02 extiende los refuerzos hasta el cierre, con grupos y pausas según etapa y salud del equipo. El cronometraje y balance de una partida completa siguen abiertos. [ENV-02](Tests/ENV-02.md).

- [ ] INT-01A: interacción con foco, progreso y cancelación.
- [ ] MIS-02A: estado de misión compartido y reinicio limpio.
- [ ] MIS-02B: objetivos encadenados de avance, defensa y salida; condiciones de cada etapa sincronizadas.
- [ ] CHECK-01: retorno a checkpoint en normal y reinicio de misión en difícil; decidir antes intentos y recursos restaurados.
- [ ] MIS-AV-01A: Abrir paso; inicio, avance al checkpoint, activación y aguante, nueva ruta y punto de enlace final.
- [ ] INT-02A: transporte para una variante secundaria futura; fuera de H2 y sin implementación hasta autorizar esa misión.
- [ ] AI-01A: un enemigo humanoide con navegación y ataque.
- [ ] COM-01A: arma, daño y recarga autoritativos.
- [ ] COM-02A: cuerpo a cuerpo inicial tras decidir su modalidad; ventana de impacto única, reacción y retorno al control.
- [ ] COOP-01A: incapacitación, ayuda y fracaso del equipo.
- [ ] EXT-01A: extracción ocasional para variante secundaria futura; fuera de H2 y pendiente de autorización.
- [ ] MIS-AV-01B: desvío opcional compatible con el recorrido, sin bloquear avance ni exigir extracción.
- [ ] H2-QA: misión viable solo y con dos jugadores desde build; avance/aguante/llegada, éxito, checkpoint normal y reinicio difícil con resultado correcto.

## H3 - Progresión [PROG-01, ECON-01, SAVE-01]

2026-11-24. CLASS-01A, PROG-01A, ECON-01A y SAVE-01A tienen integración jugable y pruebas dirigidas. UI-01A/B y UI-03A incluyen árbol y opciones. La [revisión gráfica](Tests/UI-CLASES-03.md) incluye insignias, retratos y navegación de Opciones. La prueba de dos clientes cubrió reanimación, premios por jugador y regreso al menú. Queda la aceptación jugada del autor. Ver [CLASS-PROGRESSION-02](Tests/CLASS-PROGRESSION-02.md).

2026-11-23. Los cuatro personajes jugables ya están integrados y unificados en `main` bajo PBR 2048 px + botas esculpidas + rig `+Z` (`Granadero` `ART-GR-03`, `Médico/Ugeer` `ART-UG-06`, `Fusilero` `ART-RF-02` y `Bombero` `ART-FF-03`). La progresión usa monedas por personaje y compra secuencial; `GR-ABILITY-01` implementa cuatro niveles de prueba de granadas de Granadero y pagos de 150 monedas en normal y 225 en difícil, y Médico conserva «Reserva de emergencia». Siguiente prioridad acordada con el autor: completar los árboles de habilidades de las cuatro clases, fijar precios definitivos y monedas por clase, y remodelar la UI de Clases/Mejoras y menús con nodos circulares con icono inspirados en World War Z ([REF-09](References/Visual/REF-09-wwz-clases.png), [REF-11](References/Visual/REF-11-wwz-compra-perks.png), [REF-08](References/Visual/REF-08-wwz-opciones.png)), validando después el balance en partida. [Diseño y borrador](Tasks/CLASS-PROGRESSION-01.md) · [GR-ABILITY-01](Tests/GR-ABILITY-01.md) · [Prototipo probado](Tests/UI-CLASS-01.md).

- [ ] ECON-01A: desglose de recompensas, elegibilidad y prevención de doble pago normal.
- [ ] PROG-01A: comprar niveles en secuencia con el saldo del personaje y comprobar el efecto desbloqueado.
- [ ] GEAR-01A: equipo inicial elegible y armas recogibles en el mapa; separar propiedad permanente y adquisición temporal.
- [ ] SAVE-01A: cerrar/abrir conserva compra y opciones; archivo inválido tiene recuperación clara.
- [ ] CLASS-01A: acordar con el autor las habilidades y mejoras pendientes de Médico, Fusilero y Bombero (Granadero ya tiene el primer incremento `GR-ABILITY-01`), integrarlas por incrementos y comprobar viabilidad individual y cooperativa.
- [ ] H3-QA: jugador entiende qué ganó, qué compró y qué cambia al repetir.

## H4 - Presentación de la primera misión [UI-01, ANIM-01, FEEL-01]

2026-12-02. **Cierre técnico de `CHAR-POLISH-01`, `CAMPAIGN-ENV-01` (Hitos B–E), `COOP-FEEDBACK-01/02`, `MISSION03-02/03` y `CAMERA-WALL-GUARD-01` (`067ce6f`):** elenco de 4 operadores congelado (`0.95°–1.44°` yaw en sprint), shader `EnvironmentWearLit.shader`, lluvia `PF_StormRain`, `VP_Industrial`/`VP_City`/`VP_Subway`, HUD `CanvasScaler.Expand` centrado en las 3 misiones, física estable de sprint en escaleras/rampas y blindaje global anti-pantalla negra en `ShoulderCamera.cs` (Opción A, `1.401/1.401` frames sin solapamiento en `Mission01/02/03`). Quedan abiertas la aceptación humana completa y la escucha/balance final de audio. [MISSION03-01](Tests/MISSION03-01.md) · [COOP-FEEDBACK-02](Tests/COOP-FEEDBACK-02.md).

2026-11-24. **Bloqueo previo a escenarios ([CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md)):** antes de integrar el upgrade de `Mission01` o producir nuevos mapas, corregir el vaivén de cabeza al correr con arma (`WeaponGrip.cs`, 4 operadores), aproximar Médico/Ugeer al retrato en juego (`operador-1.jpg`) y mejorar la cabeza/rostro de Granadero (`operador-0.jpg`). En paralelo quedó lista la Fase 2A aislada de [CAMPAIGN-ENV-01](Tasks/CAMPAIGN-ENV-01.md): `EnvironmentWearLit.shader`, `VP_Industrial.asset`, `Hero_InsertionHeli.fbx` y `IndustrialProps_Kit` (9 props) validados en Blender (`0` errores QA). Pendiente de importación/compilación y montaje en Unity tras `CHAR-POLISH-01`.

ART-UG-06 renueva integralmente desde cero a Médico / Ugeer (`OperatorClass.Medic = 1`, sustituyendo la malla heredada de `ART-UG-01`/`ART-UG-04`) con escultura femenina atlética (`1,760 m`, `72.336` triángulos en `Ugeer_Body` + `1.040` en `Ugeer_Visor`, `Tools/Art/ugeer_sculpt.py` y `ugeer_boot.py`), melena larga en capas suelta bajo el casco, cuello fino continuo, polera táctica ajustada con cuello redondo y mangas cortas cerradas sobre el hombro junto al abdomen descubierto, rostro asiático femenino refinado con `UG_RestMask`, visor balístico ámbar translúcido (`M_Ugeer_Visor`), vendas 3D en relieve, MultiCam definido, botas tácticas coyote con tacos y cordones, pesos 360° continuos en cintura (`Hips -> Spine -> Chest`), `6` mapas PBR `2048 × 2048` Cycles CPU (`qa_check.py`: `0` errores en cuerpo y visor), `Ugeer_MedicAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`), `Visual Ugeer` reconstruido desempaquetado en `Player.prefab` (`+Z`, `bindHeadYawCorrection = 0`, `macheteGuardLift = 45`) y agarre `0,86` de pistola preservado de `ART-UG-05`. Validado en Play Mode (`0` errores Console, todas las armas, `Dodge` en 6 tiempos, curación `H` y regresión de los 4 operadores). Queda aceptación artística y jugable del autor. [ART-UG-06](Tests/ART-UG-06.md) · [ART-UG-05](Tests/ART-UG-05.md) · [ART-UG-04](Tests/ART-UG-04.md).

ART-GR-03 renueva a Granadero (`OperatorClass.Combatant = 0`) con escultura militar atlética (`1,862 m`), botas de combate esculpidas con tacos y cordones, pesos 360° continuos en cintura/equipo, 6 mapas PBR `2048 × 2048`, migración de rig `-Z -> +Z`, `GrenadierAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`), `Visual Grenadier` desempaquetado en `Player.prefab` (`bindHeadYawCorrection = 0`, `macheteGuardLift = 45`), sockets calibrados en espacio de palma y `GR-ABILITY-01` preservada. Validado en Blender (`qa_check.py`: `0` errores) y Play Mode (`0` errores Console, todas las armas, granada `Q`, curación `H`, `Dodge` en 6 tiempos y regresión de los 4 operadores). Queda aceptación artística y jugable del autor. [ART-GR-03](Tests/ART-GR-03.md).

ART-RF-02 renueva a Fusilero (`OperatorClass.Technician = 2`) con escultura robusta (`1,862 m`), botas esculpidas con tacos y cordones, pesos 360° continuos en cintura, 6 mapas PBR `2048 × 2048`, rig `+Z`, `RiflemanAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`), `Visual Rifleman` desempaquetado en `Player.prefab` y guardia diagonal ascendente del machete (`macheteGuardLift = 45`). Validado en Blender (`qa_check.py`: `0` errores) y Play Mode (`0` errores Console, todas las armas, `Dodge` en 6 tiempos y regresión de los 4 operadores). Queda aceptación artística y jugable del autor. [ART-RF-02](Tests/ART-RF-02.md).

ART-UG-04 y ART-UG-05 renuevan a Ugeer/Médico (`OperatorClass.Medic = 1`) con escultura revisada (`1,767 m`), botas con tacos y cordones, gradiente continuo en cintura, 6 mapas PBR `2048 × 2048`, rig `+Z`, `Visual Ugeer` desempaquetado en `Player.prefab`, guardia diagonal ascendente del machete (`macheteGuardLift = 45`) y ajuste de agarre de pistola. Validado en Blender y Play Mode (`0` errores Console). Queda aceptación artística y jugable del autor. [ART-UG-04](Tests/ART-UG-04.md) · [ART-UG-05](Tests/ART-UG-05.md).

ART-FF-03 renueva e integra a Bombero (`OperatorClass.Scout = 3`) con escultura PBR `2048 × 2048`, botas reales, suavizado 360° de cintura, `Visual Firefighter` reconstruido en `Player.prefab` (`+Z`, `bindHeadYawCorrection = 0`), agachado táctico (`8°..16°`), carrera limpia, hachazo a dos manos con *axe-slide grip*, `FitOneHandMelee` y barrido limpio en `Roll`. Validado en Play Mode (`0` errores Console) y regresión de los 4 operadores. Queda aceptación artística y jugable del autor. [ART-FF-03](Tests/ART-FF-03.md).

ART-FF-01 añade a Bombero, especialista cuerpo a cuerpo en la plaza `Scout = 3`. Conserva avatar Humanoid, agarre y equipo inicial en la prueba independiente. Falta aceptar el arte, balancear el hacha y definir las mejoras comprables con el autor. [ART-FF-01](Tests/ART-FF-01.md).

ART-RF-01 produce e integra al tercer personaje jugable «Fusilero» (`OperatorClass.Technician = 2`), con fuente Blender 5.2.3 LTS, mapas PBR 2048 × 2048, Avatar Humanoid con hueso `Chest` asignado y `Visual Rifleman` en `Player.prefab`. Validado en Blender, Play Mode individual con combate y regresión de clases, y sala/`Mission01` cooperativa en dos procesos desde anfitrión. Quedan aceptación jugable del autor y vista desde ventana del cliente remoto. [ART-RF-01](Tests/ART-RF-01.md).

ART-GR-01 produce e integra al segundo personaje jugable «Granadero» (`OperatorClass.Combatant`), con fuente Blender 5.2.3 LTS, mapas PBR 2048 × 2048, Avatar Humanoid con hueso `Chest` asignado y `Visual Grenadier` en `Player.prefab`. Quedan la aceptación jugada y la comprobación cooperativa. [ART-GR-01](Tests/ART-GR-01.md) · [ART-GR-02](Tests/ART-GR-02.md).

ART-UG-03 compara las poses de Ugeer con el maniquí gris, ajusta fusil, golpes y agachado y unifica los botones de portada y acciones del menú. El autor aprobó esta revisión. Quedan el contacto de pies en movimiento y la comprobación cooperativa. [ART-UG-03](Tests/ART-UG-03.md).

ART-UG-02 corrige las armas montadas de Ugeer y revisa silueta inferior, cuello, nuca y visor. Prueba individual contra enemigos activos con recogida, disparos, recarga, impactos cuerpo a cuerpo y curación. [ART-UG-02](Tests/ART-UG-02.md).

ART-UG-01 integra a Ugeer como apariencia jugable de Médico y reusa los clips Humanoid de combate y locomoción. Validación dirigida en Unity y revisión multiángulo en Blender. ART-01A y ANIM-01A siguen abiertos para poses extremas, apoyos y el elenco restante. [ART-UG-01](Tests/ART-UG-01.md).

ENV-01 amplía el escenario de Mission01, con muestreo físico del límite, rutas NavMesh y capturas de cuatro sectores. Requiere aceptación visual, recorrido completo y prueba cooperativa. [ENV-01](Tests/ENV-01.md).

ENV-02 cierra los encuentros laterales, distingue materiales y utilería por sector y quita el foco inicial de resultados. [ENV-02](Tests/ENV-02.md).

ENV-03 corrige los patrones diagonales compartidos y revisa la señalización, los portones y el acceso a munición en Mission01. [ENV-03](Tests/ENV-03.md).

ENV-04 agrega vegetación junto a bordes y muros, fogonazo en boca del cañón y sellado de la salida de despacho. [ENV-04](Tests/ENV-04.md).

ENV-05 integra las marcas de entrada fúngica con el pavimento y revisa sus 29 puntos en Play Mode. [ENV-05](Tests/ENV-05.md).

POLISH-01 añade selección de nivel, pausa translúcida y reacción al daño del jugador. Validación dirigida individual en [POLISH-01](Tests/POLISH-01.md). Los acabados revisados y el rombo ya están integrados. Queda comprobar su lectura durante el recorrido completo. [POLISH-NEXT](Tasks/POLISH-NEXT.md).

UI-FLOW-02 actualiza botones, pausa, subtítulo inicial y tiers visibles. Prueba dirigida del recorrido individual realizada. La aprobación visual y las opciones siguen abiertas. [UI-FLOW-02](Tests/UI-FLOW-02.md).

2026-11-14. UI carmesí y audio integrados. Revisado el flujo individual y el Infectado Común PBR con prueba dirigida en la galería. GEAR-01A y COM-02 suman límite Tier 2 y ajuste del bate. Los criterios humanos y de partida completa siguen abiertos. [INFECTADO-02](Tests/INFECTADO-02.md) · [MVP-GEAR-03](Tests/MVP-GEAR-03.md).

2026-11-10. Ampliación autorizada de GEAR-01A, COM-01 y COM-02. Bate equipable, dos tiers, reposición y despliegue de munición, daño a cabeza y reacción cuerpo a cuerpo. [MVP-GEAR-02](Tests/MVP-GEAR-02.md).

2026-11-10. Pistola, fusil, machete, botiquín y bate propios, importados y revisados en Mission01. [ART-PROPS-01](Tests/ART-PROPS-01.md) registra la aceptación técnica del lote. La aprobación visual y el recorrido completo del autor siguen pendientes.

2026-11-09. Portada independiente de la ficha de contrato, carga a pantalla completa y HUD de Mission01 disponibles para revisión del autor. Flujo individual, retorno al menú y revisión visual de dos formatos en [UI-FLOW-01](Tests/UI-FLOW-01.md).

- [ ] ART-01A: elegir dirección visual y validar assets/animaciones/licencias.
- [ ] UI-03A: aprobar una muestra de preparación y HUD antes de ampliar pantallas.
- [x] UI-LOBBY-01: sala por menú con fichas de participantes, selección de clase exclusiva y estado listo. [NET-02A](Tests/NET-02A.md).
- [ ] UI-01A: menú, sala, preparación, HUD, opciones, resultados y mejoras.
- [ ] UI-01B: estados vacío, carga, error, deshabilitado y navegación atrás.
- [ ] ANIM-01A: locomoción, interacción, transporte, combate y estados de salud coherentes.
- [ ] AUDIO-01A: sonidos críticos y mezcla con volúmenes separados integrados. Pendientes escucha y balance del autor, y dos clientes en NET-01B. Ver [AUDIO-01A](Tests/AUDIO-01A.md).
- [ ] AUDIO-01C: revisar clics, voces de infectados, disparos y sincronía de pisadas del jugador. [Encargo y aceptación](Tasks/AUDIO-01C.md).
- [ ] ACC-01A: legibilidad a 720p/1080p, señales no basadas solo en color y reducción de sacudida.
- [ ] FEEL-01A: revisar movimiento, cámara, impacto e interacción con el autor.
- [ ] H4-QA: misión completa presentable, sin elementos temporales visibles no declarados.
- [ ] NAR-01A: historia breve con inicio/cierre y algunas escenas básicas; definir contenido sin campaña extensa.

## H5 - Contenido, condicionado a calendario [CONTENT-01]

2026-12-06. Capítulos `01 Abrir paso`, `02 Avenida cortada`, `03 Línea subterránea`, `04 Viaducto roto` y `05 Núcleo del laboratorio` (cierre de campaña con extracción aérea) implementados, encadenados en campaña individual/cooperativa con carryover y validados en Play Mode (`0` errores propios). [MISSION05-01](Tests/MISSION05-01.md) · [MISSION04-01](Tests/MISSION04-01.md).

- [ ] PLAN-01A: acordar alcance final después de medir esfuerzo y requisito de duración.
- [ ] CAMPAIGN-M02: `Mission02.unity` («Avenida cortada») — implementada y validada en Play Mode (`CAMPAIGN-ENV-01-D`, `MISSION02-COLLISION-FIX`); pendiente aceptación humana completa y coop en `2+` clientes.
- [ ] CAMPAIGN-M03: `Mission03.unity` («Línea subterránea») — implementada y validada en Play Mode (`MISSION03-01/02/03`, `CAMERA-WALL-GUARD-01`); pendiente aceptación humana completa y coop en `2+` clientes.
- [ ] CAMPAIGN-M04: `Mission04.unity` («Viaducto roto») — implementada y validada en Play Mode (`MISSION04-01`, puente basculante `26 m`, verticalidad 2 plantas, `Mission03 -> Mission04`); pendiente aceptación humana completa y coop en `2+` clientes.
- [ ] CAMPAIGN-M05: `Mission05.unity` («Núcleo del laboratorio») — implementada y validada en Play Mode (`MISSION05-01`, `LabInterior_Kit` 15 FBX, galería 2 plantas, azotea + extracción aérea `LabSequence.cs`, `Mission04 -> Mission05`); pendiente aceptación humana completa y coop en `2+` clientes.
- [ ] MIS-01A: cubrir recorridos por etapas y recuperación, con diferencias de decisiones comprobables; uno por vez.
- [ ] LVL-01A: añadir sectores compatibles con assets y presupuesto.
- [ ] AI-01B: introducir enemigos con función y lectura distintas.
- [ ] CLASS-01B: completar especialidades acotadas y alternativas de equipo.
- [ ] MIS-03A: alerta y modificadores con señal, límites y pruebas de combinaciones válidas.
- [ ] CONTENT-02A: registrar sesiones y evaluar repetición/progresión según criterio del docente.
- [ ] H5-QA: comprobar nuevos contenidos en multiplayer y revisar balance.

## H6 - Entrega [QA-01]

- [ ] QA-01A: ruta completa de inicio, partida, resultado, mejora y repetición en build.
- [ ] QA-01B: matriz de éxito, fracaso, desconexión, host saliente y nueva sala.
- [ ] PERF-01A: medir FPS, enemigos y carga de host en equipos registrados.
- [ ] QA-01C: cero errores propios reproducibles en la ruta acordada; revisar warnings relevantes.
- [ ] ASSET-01A: procedencia/licencias y créditos finales completos.
- [ ] DOC-04: actualizar GDD, limitaciones, instrucciones de ejecución y PDF.
- [ ] AI-DEV-01A: evidencia breve de trabajo con IA y validación humana.
- [ ] REL-01: build Windows identificada con commit y pasos de demostración.
- [ ] REL-02: aprobación humana y entrega al docente por el autor.

## Checklist de cada implementación

- [ ] Identificar tarea y criterios del GDD.
- [ ] Revisar cambios locales y confirmar quién controla Unity.
- [ ] Implementar sin scripts de setup desechables ni logs decorativos.
- [ ] Esperar compilación/importación y revisar errores.
- [ ] Ejecutar comprobación pertinente; dos clientes si cambia red.
- [ ] Revisar diff, `.meta`, referencias y archivos propios.
- [ ] Actualizar estado, decisiones y registro de prueba.
- [ ] Hacer commit; hacer push para transferir el trabajo.
- [ ] Dar al autor pasos de prueba y registrar después su resultado.

## Registro mínimo de prueba

Copiar por tarea en `Docs/Tests/` cuando comiencen las implementaciones: ID; fecha; agente; commit de implementación; editor/build; equipos y clientes; preparación; pasos; esperado; observado; resultado técnico; resultado humano; limitaciones. No crear registros vacíos ni declarar pruebas ejecutadas a partir de esta plantilla.

## Integraciones aceptadas para tareas futuras

- [ ] PKG-CAM: Cinemachine 3.1.7 instalado y base validada en SET-10; validar cámara real en CAM-01A.
- [ ] PKG-IK: Animation Rigging 1.4.1 instalado y base validada en SET-10; validar IK con personaje/arma.
- [ ] PKG-MEM: Memory Profiler 1.2.0 instalado y base validada en SET-10; medir una escena representativa.

Aceptadas por el autor el 2026-10-29; instalación UPM completada y pruebas específicas de uso aún pendientes. Fusion 2 mantiene su tarea NET-01A. PREDEVELOPMENT.md conserva condiciones y orden; estas casillas no autorizan adelantar la implementación del hito activo.

Actualización del 2026-11-08 para MIS-AV-01A y AI-01A. Nivel 1 ampliado con galería, patio y evacuación. La prueba controlada completó los estados y verificó navegación y reintento de patio. Pendientes cronometraje de 10–15 minutos, balance de una partida completa y cooperación. Ver Tests/NIVEL1-02.md.
