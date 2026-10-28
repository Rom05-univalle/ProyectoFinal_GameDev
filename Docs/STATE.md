# Estado actual

Actualizado: 2026-10-28, America/La_Paz. Hito activo: H0, diseño y preparación.

## Qué existe

GDD v0.2, briefing de cuatro rondas, calendario de revisiones, checklists, reglas de agentes, setup, registro de herramientas, banco de ideas y exportador mantenido a PDF. Repositorio privado: https://github.com/Rom05-univalle/ProyectoFinal_GameDev.

El autor creó la plantilla Unity URP en Game/; base publicada en ba885b4 y GDD v0.2 en 7cba2ab. No hay gameplay propio implementado. Coplay MCP 10.3.0 ya está instalado/configurado en PC, con prueba de protocolo y Antigravity Ready; Codex registrado para recarga. Diez skills compartidas preparadas en .agents/skills y visibles en el autocompletado de Antigravity; catálogo Codex confirmado tras recarga y skill de arquitectura leída; lectura de skills por Antigravity pendiente. Primera build Windows ejecutada; Photon Fusion 2 confirmado para H1, todavía no instalado. Laptop disponible físicamente según el autor, sin verificar por este agente. La primera entrevista está cerrada; sus pendientes no son decisiones.

## Confirmado por el autor

- Windows y Unity 6 en versión fija ya instalada en ambos equipos.
- Photon Fusion 2 confirmado como solución multiplayer; Host Mode y versión exacta del SDK se revisan en H1.
- 3D multiplayer; producto completo con animación, UI cuidada y game feel.
- Sin infinite runner; contenido para al menos un día, criterio académico pendiente.
- Un desarrollador humano con Codex y Antigravity, entre laptop y PC.
- Priorizar humanoides y ciclo de objetivo, riesgo opcional, extracción y mejoras.
- Preferencia por Zona de Recuperación y Último Turno; aceptación de la dirección combinada como propuesta inicial.
- Memoria compartida en documentos/Git para continuar entre agentes y equipos.
- Reglas: sin scripts desechables de setup, comentarios puntuales, sin logs rutinarios ni colores decorativos; validar antes de commit y después prueba humana.
- Solicitud actual: GDD para docente y agentes, checklists, setup y repositorio GitHub con el nombre de la carpeta.
- Cámara sobre el hombro con acercamiento al apuntar, inspirada en las capturas de World War Z.
- Agacharse, salto, esquiva y cuerpo a cuerpo incluidos en el diseño inicial; animaciones fluidas.
- Misiones mixtas: avance/defensa por etapas y expediciones de recuperación.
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

- Git 2.53.0.windows.2 y LFS 3.7.1 disponibles en PC.
- Unity del proyecto: 6000.5.6f1, URP 17.5.0, Input System 1.20.0. Falta comprobar laptop.
- GitHub: cuenta Rom05-univalle; repositorio privado creado usando autenticación existente de Git.
- Plantilla revisada en el editor: compilación finalizada, entrada/salida de Play Mode y Console con cero errores/cero advertencias. Mensajes informativos NoSubscription de Unity AI presentes; no se ocultaron ni se retiraron paquetes. Evidencia histórica en Docs/Tests/SET-01.md. Build Windows posterior validada en SET-07.md.
- GDD v0.2 exportado a PDF de 19 páginas, renderizado y revisado; enlaces, versión y requisitos comprobados. Evidencia en Docs/Tests/DOC-002.md. La prueba histórica de v0.1 se conserva en DOC-001.md.
- MCP: paquete/servidor 10.3.0, uv 0.13.6, HTTP local 127.0.0.1:8080/mcp. Unity arranca servidor en segundo plano y mantiene sesión Game. Consulta/escritura reversible y Play Mode verificados. Antigravity 2.28.0 muestra Ready con 49 herramientas; el autor compartió además su prueba de lectura desde el agente, satisfactoria (SET-04.md). Codex confirma entrada enabled; prueba nativa en chat nuevo pendiente. Autoarranque tras cerrar/reabrir Unity comprobado en esta sesión; nueva instancia y lectura de SampleScene guardada correctas. Leer MCP_SETUP.md y Tests/SET-03.md.

## Siguiente paso

1. Autor revisa GDD v0.2 y BRIEFING.md; la primera entrevista está cerrada. Retomar solo pendientes que afecten la tarea siguiente.
2. Presentar GDD al docente el jueves 29 de octubre; precisar rúbrica y definición de duración. Entrega final ya fijada para el 1 de diciembre.
3. Completar SET-04 desde un chat recargado de Codex; Antigravity ya tiene evidencia de lectura. Catálogo de diez skills confirmado en ambos clientes y arquitectura leída en Codex; falta lectura por Antigravity (SET-05). En la última comprobación /health no respondió y el chat no expuso unityMCP; no bloquear por ello la preparación independiente de laptop. Ver SKILLS.md.
4. SET-07 validado en PC: build Mono Windows exitosa y ventana renderizada; 487 advertencias documentadas en Tests/SET-07.md. Replicar en laptop con LAPTOP_HANDOFF.md (SET-02/SET-06); incluye prompt y GDD/PDF para presentación. No existe acceso remoto a laptop desde esta sesión. Obsidian opcional.
5. Comenzar H1 con dos clientes y controlador/cámara; calendario propuesto en ROADMAP.md.

## Al retomar

Leer AGENTS y la checklist del hito activo; comprobar rama, cambios locales y remoto antes de editar. Consultar GDD como fuente de diseño. Cerrar cada tarea con evidencias técnicas, prueba humana pendiente y siguiente paso. No asumir sincronización con laptop por haber creado un repositorio o un commit local.
