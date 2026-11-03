# Estado actual

Actualizado: 2026-11-03, America/La_Paz. Hito activo: H0, diseño y preparación.

## Prioridad actual: MVP

Última ronda (4, 2026-11-03): activar puerta una vez y sobrevivir hasta abrir; botiquines recogibles/manuales; muestra semirrealista. Balance, reglas de uso de botiquín y selección de assets pendientes. GDD/PDF sincronizados; sin gameplay nuevo. Próximo trabajo de preparación: MVP-03 contratos y encargo acotado MVP-02 a Antigravity; OpenCode revisará créditos/guion con entradas disponibles. No se despacharon agentes.

Último seguimiento (ronda 3, 2026-11-03): recogida sustituye arma equipada y deja anterior recuperable; stamina regenera tras pausa; machete agotado sigue con golpes lentos/débiles. Autor aplaza habilidades y árbol de perks por ahora: primero combate normal; mejoras dependerán de personaje y no hay primera compra elegida. No seguir bloqueando contratos/movimiento por elegir habilidad. Progresión del producto se conserva; su entrada al MVP completo queda pendiente. GDD/PDF se sincronizan con esta ronda.

Actualización más reciente, ronda 2 del 2026-11-03: dos espacios compartidos, inicio pistola/machete y fusil cercano; stamina para correr/esquivar/machete; reducción parcial de daño al esquivar. Misión industrial hacia punto seguro; cinemáticas inicio/cierre sin doblaje. Ambas rondas ya integradas en GDD y PDF; resuelto el pendiente de sincronización anotado más abajo. Sin gameplay nuevo. Siguiente: resolver recogida/agotamiento y primera habilidad/perk; contratos técnicos pueden prepararse con decisiones ya aceptadas.

2026-11-03: cuatro referencias visuales candidatas guardadas con copias verificadas en References/Visual. Autor acepta personaje principal prácticamente humano y probar esquiva de desplazamiento corto, sin cerrar reglas de balance. Entrevista de decisiones pendientes en [DESIGN_INTERVIEW.md](DESIGN_INTERVIEW.md), ronda 1 pendiente de respuesta. Sin gameplay nuevo; no repetir instalaciones. GDD/PDF conservan diseño vigente: esta sesión registra referencias y una prueba futura, no declara una modalidad final validada.

Actualización posterior del autor: misión corta de acceso industrial, puerta, aguante y llegada aceptada. Movilidad completa, selección de equipo, armas recogibles, cinemáticas y contenido dentro del MVP; no se aceptó el aplazamiento general. Presentación individual en laptop con internet el 3 de noviembre; red sigue en el proyecto. Preferencia por infectados, diseño pendiente. Plan y reparto en [MVP_PLAN.md](MVP_PLAN.md). MVP-PLAN-01 parcialmente cerrado y PLAN-DEP-01 redactado con reglas/bloques pendientes. Próximo paso: cerrar esquiva y personaje del primer incremento, después contratos y encargo MVP-02 a Antigravity. Sin gameplay nuevo ni encargos despachados.

Caveman incorporada como skill compartida número 29, con licencia y uso por defecto para todos los agentes en AGENTS regla 15. Comprobación estática realizada; descubrimiento dinámico verificado en OpenCode, pendiente en una sesión nueva de Codex y Antigravity. No se midió ahorro de tokens.

OpenCode de escritorio quedó configurado como apoyo: descubre las 29 skills sin colecciones adicionales y su entrada MCP `unityMCP` responde contra la instancia `Game@c9a511863acc5f62` del proyecto correcto. La comprobación fue de lectura; no se modificaron escenas, paquetes, gameplay ni Blender. CLI npm 1.19.5 sigue desinstalado. Su primer encargo acotado, el servidor Blender opcional y la preparación del otro equipo siguen pendientes. Caveman ya estaba global en Codex; RTK sigue como candidato sin instalar ni medir. Reparto y pruebas en [AGENT_EFFICIENCY.md](AGENT_EFFICIENCY.md); evidencia en [Tests/OPENCODE-01.md](Tests/OPENCODE-01.md).

Instalación Fusion cerrada técnicamente en laptop. El siguiente chat debe comenzar por alcance MVP, no por reinstalar SDK. El autor eligió Codex como principal para requisitos/planificación/red/integración y Antigravity para tareas acotadas; protocolo y prompts en CHAT_HANDOFF.md.

Obsidian: exclusiones del vault raíz configuradas por Codex en OBS-02 (Game/Library y patrón de temporales/builds/logs/UserSettings/LocalConfig/tmp). Reglas locales persistidas y documentación preservada; evidencia en Tests/OBS-02.md. Mantener el vault raíz es una elección válida del autor.

El autor desea presentar el MVP el martes 3 de noviembre de 2026. Aún no hay gameplay propio: falta cerrar alcance demostrable e implementar/probar el prototipo sobre la base Fusion ya preparada. Pendientes, decisiones y borrador de dependencias en [PRE_MVP_REVIEW.md](PRE_MVP_REVIEW.md). Rúbrica específica pendiente; no se prometió completar todo el GDD para esa fecha. Obsidian 1.14.5 ya quedó instalado y abierto como vault en laptop, con `.obsidian/` excluido en `.gitignore` (OBS-01 completado; ver Tests/OBS-01.md).

Coplay responde por SDK MCP en el proyecto correcto y versión fija; DOTween/NaughtyAttributes y paquetes principales cargados. En Antigravity (laptop) ya quedaron verificados el catálogo completo de 28 skills (SET-08 completado), `env_report.py`, el autoarranque de Blender 5.2.3 LTS en `127.0.0.1:9876` y las llamadas MCP nativas `get_addon_status` y `get_scene_info` (SET-09 actualizado; en H0-MVP-REVIEW no había conectado solo por estar Blender cerrado). Photon respondió HTTP 200 desde la laptop tras cambiar de red; no se reprodujo el bloqueo anterior de su página. Fusion 2.1.3 Build 2390 ya fue importado y probado después de esa auditoría: App ID local, build y dos procesos conectados en laptop; Tests/NET-01A.md. Queda la prueba entre equipos y el gameplay. Evidencia: Tests/H0-MVP-REVIEW.md, SET-08.md, SET-09.md y OBS-01.md. Las comprobaciones de octubre conservadas abajo son históricas.

## Qué existe

GDD v0.3, briefing de cuatro rondas, calendario de revisiones, checklists, reglas de agentes, setup, registro de herramientas, banco de ideas y exportador mantenido a PDF. Repositorio privado: https://github.com/Rom05-univalle/ProyectoFinal_GameDev.

El autor creó la plantilla Unity URP en Game/; base publicada en ba885b4 y GDD v0.2 en 7cba2ab. No hay gameplay propio implementado. Coplay MCP 10.3.0 está instalado y configurado en PC y laptop, con autoarranque desde Unity, prueba de protocolo y llamadas nativas de Antigravity verificadas; Codex queda registrado y habilitado en ambos equipos. La base inicial de diez skills compartidas en .agents/skills está validada estáticamente en ambos equipos, descubiertas en los catálogos de Codex y Antigravity, y leídas explícitamente por ambos agentes (SET-05 completado). Primera build Windows Mono generada y ejecutada fuera del editor tanto en PC como en laptop (SET-02, SET-06 y SET-07 completados). Photon Fusion 2.1.3 Build 2390 instalado y probado técnicamente en laptop; implementación jugable de H1 pendiente. Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 ya resueltos; ver SET-10. La primera entrevista está cerrada; sus pendientes no son decisiones.

## Confirmado por el autor

- Windows y Unity 6 en versión fija ya instalada en ambos equipos.
- Photon Fusion 2 confirmado como solución multiplayer; Host Mode y versión exacta del SDK se revisan en H1.
- 3D multiplayer; producto completo con animación, UI cuidada y game feel.
- Sin infinite runner; contenido para al menos un día, criterio académico pendiente.
- Un desarrollador humano con Codex y Antigravity, entre laptop y PC.
- Priorizar humanoides, campaña de avance y aguante con checkpoints y perks persistentes; extracción ocasional.
- Título provisional actual: Línea de Ruptura, propuesto al sustituir el enfoque de recuperación el 2026-10-29; pendiente de valoración del autor.
- Memoria compartida en documentos/Git para continuar entre agentes y equipos.
- Reglas: sin scripts desechables de setup, comentarios puntuales, sin logs rutinarios ni colores decorativos; validar antes de commit y después prueba humana.
- Solicitud actual: GDD para docente y agentes, checklists, setup y repositorio GitHub con el nombre de la carpeta.
- Cámara sobre el hombro con acercamiento al apuntar, inspirada en las capturas de World War Z.
- Agacharse, salto, esquiva y cuerpo a cuerpo incluidos en el diseño inicial; animaciones fluidas.
- La campaña prioriza avance/defensa por etapas; recuperación y extracción quedan como variantes secundarias ocasionales.
- Sala inicial con personajes visibles; refugio jugable/práctica como ampliación.
- Progresión/perks y equipo permanente no se pierden por fracasar; pago de fracaso y armas encontradas aún por definir.
- Sin emojis en chat, documentación, código o logs propios.
- Entrega: martes 1 de diciembre de 2026; revisiones martes y jueves; dedicación humana orientativa de diez horas semanales. Historia breve con inicio/cierre y algunas escenas básicas.
- Jugar solo es requisito; bots aliados por evaluar. Equipo inicial elegible más armas del mapa; desbloqueos con moneda jugando y sin microtransacciones.
- Personajes con especialidad y habilidades propias. Recorridos: checkpoints en normal y reinicio completo en difícil.

## Diseño propuesto, no aprobado detalle por detalle

Siguen propuestos hasta cuatro jugadores, suspense industrial, Host Mode y sectores delimitados. Jugar solo y personajes con especialidad propia están confirmados; ya no se intercambian especialidades libremente. Cámara sobre el hombro y misiones mixtas confirmadas. Probar desplazamiento/voltereta antes de elegir esquiva; cuerpo a cuerpo, perks y balance siguen abiertos.

Entrevista: cuatro rondas respondidas y registradas en BRIEFING.md. No volver a preguntar decisiones cerradas. Pendientes: perks concretos, modalidad de esquiva/cuerpo a cuerpo, bots, restricciones de armas, pago al fracasar y detalle de checkpoints. Conservar como pendientes, sin elegir por ausencia de respuesta.

## Evidencia técnica

- Git disponible y verificado en PC (2.53.0.windows.2) y laptop (2.53.0.windows.1); Git LFS 3.7.1 inicializado en ambos equipos.
- Unity del proyecto: 6000.5.6f1 (0e0577a1a2ac), URP 17.5.0, Input System 1.20.0 y módulo windowsstandalonesupport Mono comprobados en PC y laptop (SET-02, SET-06).
- GitHub: cuenta Rom05-univalle; repositorio privado creado y sincronizado con origin/main en ambos equipos.
- Plantilla revisada en el editor en ambos equipos: compilación finalizada, entrada/salida de Play Mode y Console con cero errores C# y cero advertencias de compilación. Mensajes informativos NoSubscription de Unity AI presentes; no se ocultaron ni se retiraron paquetes. Evidencia inicial en Docs/Tests/SET-01.md y build Windows validada en PC y laptop en SET-07.md.
- GDD v0.2 tuvo revisión PDF histórica en Tests/DOC-002.md y SET-06.md. La revisión de diseño v0.3 y su PDF actual Línea de Ruptura se registran en Tests/DOC-003.md.
- MCP: paquete/servidor 10.3.0, HTTP local 127.0.0.1:8080/mcp, operativo en PC (uv 0.13.6, Python 3.14.3) y laptop (uv 0.13.1, Python 3.12.10). Unity arranca el servidor en segundo plano al cargar el proyecto y mantiene la sesión Game@c9a511863acc5f62 en ambos equipos. En laptop, el agente de Antigravity 2.28.1 ejecutó directamente recursos y herramientas nativas de unityMCP (selección de instancia, información de proyecto, escena activa y jerarquía, lectura de Console, creación/movimiento/eliminación reversible de objeto, guardado, Play Mode y build Windows). Codex queda registrado y enabled en ambos equipos; Codex ya ejecutó lectura nativa en laptop, registrada en Tests/H0-LAPTOP-REVIEW.md; queda la enumeración explícita del recurso de instancias para completar el prompt SET-04. Leer MCP_SETUP.md, Tests/SET-03.md y Tests/SET-04.md.
- Skills: diez skills en .agents/skills validadas con quick_validate en PC y laptop, descubiertas automáticamente en los catálogos de Codex y Antigravity, con lectura explícita verificada en ambos clientes (SET-05.md).

## Siguiente paso

Plugins Asset Store instalados en laptop: DOTween 1.3.045 y NaughtyAttributes 2.1.6, tras autenticación y aceptación explícita de términos por el autor. Setup DOTween aplicado; compilación terminada, DOFade comprobado en Play Mode y build Windows ejecutada (0 errores, 485 advertencias). SET-11 cerrado como instalación técnica; pantallas e inspectores propios y la otra PC no se validaron. Inventario y criterios en UNITY_PLUGINS.md. Fusion instalado posteriormente desde el SDK oficial descargado por el autor; conexión básica comprobada en NET-01A.

1. Autor revisa GDD v0.3 y BRIEFING.md; la primera entrevista está cerrada (REV-01). Retomar solo pendientes que afecten la tarea siguiente.
2. Confirmar resultados de revisión docente y rúbrica/duración (REV-02). El 29 de octubre era objetivo de calendario, no evidencia de presentación. MVP deseado para el 3 de noviembre; entrega final fijada para el 1 de diciembre.
3. Completar la enumeración explícita de instancias en Codex (SET-04) y la llamada nativa a Blender con `blender.exe` abierto desde Codex (SET-09) cuando corresponda; las 28 skills y Blender MCP nativo ya quedaron confirmados en Antigravity (SET-08 completado).
4. Fusion instalado con conexión editor+build comprobada: revisar Tests/NET-01A.md y PHOTON_SETUP.md. Abrir un chat nuevo con CHAT_HANDOFF.md para cerrar el MVP y ordenar implementación; después sala/controlador/cámara y prueba PC/laptop según H1.

## Al retomar

Revisión posterior de Codex en laptop: [H0-LAPTOP-REVIEW](Tests/H0-LAPTOP-REVIEW.md). Confirma llamada MCP nativa, proyecto y versión correctos, escena guardada e informe de build exitoso; registra discrepancias documentales y distingue las pruebas de Antigravity de las repetidas por Codex.

Leer AGENTS y la checklist del hito activo; comprobar rama, cambios locales y remoto antes de editar. Consultar GDD como fuente de diseño. Cerrar cada tarea con evidencias técnicas, prueba humana pendiente y siguiente paso. No asumir sincronización con laptop por haber creado un repositorio o un commit local.

## Preparación actual de herramientas y contenido

- 29 skills compartidas: 14 Unity, 14 Blender y Caveman; catálogos de Codex y Antigravity enumeran las 28 iniciales (SET-08) y OpenCode verificó las 29 con `unityMCP` de lectura en Tests/OPENCODE-01.md. En laptop, Antigravity ya verificó autoarranque de Blender 5.2.3 LTS y llamadas MCP nativas (`get_addon_status`, `get_scene_info`); queda pendiente la llamada nativa desde Codex con Blender abierto y la preparación en la otra PC.
- Blender 5.2.3 LTS existente, MCP for Blender 2.2.6 y Rigify preparados en laptop; prueba de protocolo, generación de rig, deformación simple, FBX/reimportación y renders en SET-09. No se validó un humanoide final ni importación de ese asset en Unity. El otro PC requiere preparación local.
- Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 resueltos por UPM y confirmados en Unity 6000.5.6f1; importación/compilación terminada y Play Mode comprobado. Build Windows completada: Succeeded, cero errores y 485 advertencias; evidencia SET-10. No hay cámara Cinemachine, rig de gameplay o informe de memoria implementados por instalar paquetes.
- Fusion 2.1.3 Stable Build 2390: importado en Game/Assets/Photon, App ID local ignorado por Git, configuración compartida y escena/prefab técnicos persistentes. Build Windows Succeeded (0 errores, 485 advertencias), Host en editor y Client en ejecutable con dos jugadores; cierre de cliente comprobado. Sin gameplay ni prueba PC/laptop; ver NET-01A.
- AGENTS regla 13: elección autónoma de skills. Regla 14: Blender siempre con blender-core y guías específicas, incluido MCP/bpy/background.
- Producción asistida con Tripo, Meshy y Hunyuan3D confirmada por el autor; flujo en GENERATIVE_ASSETS.md. Servicios/credenciales no conectados ni probados, sin gastos ni generaciones. Revisar licencia/créditos/hardware y validar cada asset en Blender y Unity.

Los documentos Tests conservan resultados históricos. PREDEVELOPMENT.md y BLENDER_SETUP.md describen preparación; GDD sigue siendo la fuente de diseño. No se implementó gameplay en esta tarea.

## Seguimiento entrevista 2026-11-03

Ronda 1 respondida y registrada en DECISIONS, BRIEFING y DESIGN_INTERVIEW. Varios humanos/clases; combatiente probable para MVP; infectado lento/resistente; esquiva con stamina y cancelación de recarga; protección aún propuesta; arma cuerpo a cuerpo equipable; checkpoint solo normal restaura salud/munición inicial y etapa; pareja pistola/fusil. Ranuras y reglas finas pendientes. GDD y PDF requieren actualización conjunta posterior, no realizada en esta ronda. Sin gameplay nuevo.
