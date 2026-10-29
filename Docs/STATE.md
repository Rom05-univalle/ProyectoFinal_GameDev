# Estado actual

Actualizado: 2026-10-29, America/La_Paz. Hito activo: H0, diseño y preparación.

## Qué existe

GDD v0.3, briefing de cuatro rondas, calendario de revisiones, checklists, reglas de agentes, setup, registro de herramientas, banco de ideas y exportador mantenido a PDF. Repositorio privado: https://github.com/Rom05-univalle/ProyectoFinal_GameDev.

El autor creó la plantilla Unity URP en Game/; base publicada en ba885b4 y GDD v0.2 en 7cba2ab. No hay gameplay propio implementado. Coplay MCP 10.3.0 está instalado y configurado en PC y laptop, con autoarranque desde Unity, prueba de protocolo y llamadas nativas de Antigravity verificadas; Codex queda registrado y habilitado en ambos equipos. La base inicial de diez skills compartidas en .agents/skills está validada estáticamente en ambos equipos, descubiertas en los catálogos de Codex y Antigravity, y leídas explícitamente por ambos agentes (SET-05 completado). Primera build Windows Mono generada y ejecutada fuera del editor tanto en PC como en laptop (SET-02, SET-06 y SET-07 completados). Photon Fusion 2 confirmado para H1, todavía no instalado. La primera entrevista está cerrada; sus pendientes no son decisiones.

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

1. Autor revisa GDD v0.3 y BRIEFING.md; la primera entrevista está cerrada (REV-01). Retomar solo pendientes que afecten la tarea siguiente.
2. Presentar GDD al docente el jueves 29 de octubre; precisar rúbrica y definición de duración (REV-02). Entrega final fijada para el 1 de diciembre.
3. Completar la enumeración pendiente de SET-04 cuando el puente esté disponible, y confirmar las cuatro nuevas skills en Antigravity (SET-08); Codex ya muestra las catorce.
4. Con PC y laptop preparadas y verificadas (SET-01, SET-02, SET-03, SET-05, SET-06, SET-07), iniciar H1 importando Photon Fusion 2 y probando conexión entre dos clientes y controlador/cámara según ROADMAP.md.

## Al retomar

Revisión posterior de Codex en laptop: [H0-LAPTOP-REVIEW](Tests/H0-LAPTOP-REVIEW.md). Confirma llamada MCP nativa, proyecto y versión correctos, escena guardada e informe de build exitoso; registra discrepancias documentales y distingue las pruebas de Antigravity de las repetidas por Codex.

Leer AGENTS y la checklist del hito activo; comprobar rama, cambios locales y remoto antes de editar. Consultar GDD como fuente de diseño. Cerrar cada tarea con evidencias técnicas, prueba humana pendiente y siguiente paso. No asumir sincronización con laptop por haber creado un repositorio o un commit local.

## Ampliación de guías de desarrollo (2026-10-29)

Catorce skills compartidas: se añaden unity-developer, unity-animator, unity-timeline y unity-cinemachine comunitarias adaptadas; las diez anteriores se conservan. Fuente, licencia y límites en SKILLS.md; prueba estática local en Tests/SET-08.md. Descubrimiento de las cuatro nuevas confirmado en el catálogo de Codex de esta sesión; pendiente Antigravity. No se instaló Cinemachine, otro puente ni paquetes Unity. GDD/PDF actualizados sin cambiar el diseño v0.3.

## Preparación antes de H1

AGENTS regla 13: selección autónoma de skills según la tarea, sin barra manual. Revisión de paquetes y pendientes priorizados en PREDEVELOPMENT.md; Photon Fusion 2, Cinemachine, Animation Rigging y Memory Profiler ya fueron aceptados por el autor para instalación futura; aún no instalados. Fusion 2 sigue confirmado, pero la compatibilidad de su SDK con Unity 6000.5.6f1 requiere comprobarse: la página del proveedor enumera 6.0/6.3, sin esta rama exacta. Evidencia documental en Tests/DOC-004.md. El puente Unity no está expuesto en las herramientas de este turno; no se repitieron pruebas de editor.

Plan aceptado y conservado: instalar Fusion 2 y evaluar integración de Cinemachine en H1; Animation Rigging cuando exista el rig/necesidad de IK y Memory Profiler al medir memoria. No instalar por anticipado ni olvidar este acuerdo. Inventario limitado de plugins y opciones en PREDEVELOPMENT.md; no se añadieron conexiones.

## Investigación Blender (2026-10-29)

Por petición del autor se buscaron puentes y skills para modelado/rigging/animación. Opciones y prueba piloto en BLENDER_RESEARCH.md: MCP for Blender de ahujasid y subconjunto de EL4CTEO como candidatos; RobLe3 como alternativa. No instalados ni probados. Confirmar Blender local/versiones y revisar scripts antes de adoptar; un solo agente por instancia/archivo. No se altera la decisión de paquetes Unity aceptados.

## Blender preparado en laptop (2026-10-29)

El autor autorizó instalar el flujo para producir/adaptar assets cuando no se encuentre un recurso adecuado. Blender 5.2.3 LTS existente, MCP for Blender 2.2.6 y Rigify activos; entradas Codex/Antigravity preservando otras conexiones. Catorce skills Blender añadidas, total 28. Prueba de protocolo, rig Rigify, deformación simple, FBX/reimportación y renders realizados fuera de la escena abierta. SET-09 y BLENDER_SETUP.md detallan evidencia. Pendientes: recarga/catálogo y llamada nativa de cada agente, autoarranque tras reinicio, primer asset real y validación Unity. No se instaló en la otra PC ni se modificó Game/. La investigación anterior queda como registro histórico, no estado de instalación actual.
