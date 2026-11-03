# Preparación antes del desarrollo

Revisión: 2026-10-29. Hito H0. El autor solicitó ejecutar la instalación el 2026-10-29. Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 están fijados en manifest y resueltos en lock; compilación/importación, entrada/salida de Play Mode y build Windows verificadas en laptop. Actualización 2026-11-02: Fusion 2.1.3 Build 2390 instalado, App ID local y conexión editor+build comprobados en Tests/NET-01A.md. No se presenta la instalación como funcionalidad jugable. La revisión inicial fue estática; SET-10 añade comprobaciones reales del editor y build.

## Paquetes y orden recomendado

La selección actual de plugins Asset Store, funciones y skills relacionadas está en [UNITY_PLUGINS.md](UNITY_PLUGINS.md). DOTween 1.3.045 y NaughtyAttributes 2.1.6 se incorporan en SET-11; consultar su evidencia antes de afirmar validación. Las herramientas de personajes/cinemáticas ya disponibles se conservan.

| Componente | Estado en el proyecto | Recomendación y momento |
| --- | --- | --- |
| Photon Fusion 2.1.3 Build 2390 | Instalado en laptop; App ID local, build y conexión básica comprobados | Continuar H1 sobre la instalación fijada. Prueba entre equipos, sala/controlador y gameplay pendientes. Compatibilidad empírica, no certificación del proveedor; Tests/NET-01A.md |
| Cinemachine 3.1.7 | Instalado; importación, Play Mode y build comprobados | Paquete instalado; implementar y probar cámara sobre el hombro, apuntado y blends. Usar la versión fijada en CAM-01A y probar cámara local; su instalación no implementa el comportamiento |
| Animation Rigging 1.4.1 | Instalado; importación, Play Mode y build comprobados | Paquete instalado; aplicar al tener rig/animaciones y una necesidad de IK: manos sobre arma o apuntado. Comprobar orden de evaluación y autoridad; no resuelve por sí solo retargeting o malos clips |
| Memory Profiler 1.2.0 | Instalado; importación, Play Mode y build comprobados | Paquete instalado; usar cuando haya assets y una pregunta de memoria medible; usar primero Unity Profiler/Frame Debugger ya incluidos en el editor |
| Input System 1.20.0 | Ya fijado | Conservar; no instalar otro sistema de entrada |
| URP y Shader Graph 17.5.0 | Ya resueltos | Conservar; no cambiar pipeline para comenzar |
| Timeline 1.8.12 | Ya fijado | Suficiente para evaluar escenas narrativas breves cuando corresponda NAR-01A; no añadir otro secuenciador |
| AI Navigation 2.0.14 | Ya fijado | Usar para navegación al implementar el primer enemigo; no instalar otro paquete por adelantado |
| uGUI 2.5.0 | Ya fijado | Base UI propuesta del GDD; elegir el framework por tarea usando ui, sin mezclar con UITK por tener ambas guías |
| Test Framework 1.7.0 | Ya fijado | Usar para lógica y regresiones útiles; no agregar otra suite de pruebas por rutina |
| Coplay MCP 10.3.0 | Ya fijado | Mantener como puente; no instalar otro MCP/CLI para cumplir ejemplos |

No se recomienda añadir ahora Addressables, DOTS/ECS, un contenedor DI, inventarios/quests genéricos, otro networking o frameworks completos de terceros. La base ya permite empezar un prototipo acotado cuando se resuelvan los requisitos de H1. Es una decisión de alcance para este proyecto, no una prohibición universal.

### Compatibilidad de Photon: prueba empírica disponible

La página oficial enumera Unity 2021.3.45, 2022.3.45, 6.0.x y 6.3.x; no nuestra rama exacta 6000.5.6f1. El 2 de noviembre se importó Fusion 2.1.3 Build 2390 y se comprobaron compilación, build y conexión básica Host/Client en laptop: compatibilidad empírica, no certificación del proveedor. El autor creó aplicación/App ID local. Mantener SDK/editor fijados; prueba entre equipos y sistemas jugables pendientes. Versiones posteriores publicadas no autorizan actualizar por rutina.

Pins actuales instalados: Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0. Manifest/lock y pruebas SET-10 registran la resolución efectiva.

### Paquetes de plantilla a revisar, sin retirarlos ahora

Unity AI Assistant/Inference produce NoSubscription y advertencias Hidden/Sentis registradas. Evaluar su utilidad antes de la build final, con dependencias y comparación antes/después. Visual Scripting, Multiplayer Center, Collaborate y Pipeline también están presentes en la plantilla: que no se usen todavía no autoriza borrarlos a ciegas. Pipeline venía del commit original; no se añadió para las skills. No se retiró ningún paquete en esta revisión.

## Qué conviene concretar antes o durante H1

1. REV-01/REV-02: revisar la propuesta y acordar con el docente rúbrica y definición medible de contenido para un día. Sigue pendiente; no se registró una aprobación inexistente.
2. NET-01A: escoger SDK Fusion, comprobar compatibilidad exacta y resolver App ID/topología. Host Mode continúa como propuesta.
3. Elegir un humanoide provisional con licencia y un conjunto mínimo de clips compatibles. Probar Avatar, locomoción y criterio de root motion frente a controlador antes de comprar/importar lotes grandes. Documentar en ASSETS.
4. Acotar una ruta de Abrir paso: inicio, checkpoint, aguante y llegada. No hace falta diseñar toda la campaña antes del primer prototipo; medir el esfuerzo de esta misión.
5. Resolver decisiones que bloqueen cada tarea: modalidad de esquiva/cuerpo a cuerpo para su implementación; intentos y recursos restaurados antes del checkpoint; primer perk y pago al fracasar antes de progresión. No cerrar todo por defecto ahora.
6. Acordar la primera muestra visual, preferiblemente después de comprobar personaje/animaciones. Mantener ambientación como pendiente hasta aprobación.
7. Definir prueba mínima de dos clientes, hardware/resolución de referencia y cómo registrar fallos/reproducción. No prometer rendimiento por compilar.

No hace falta otra colección de skills ni sistemas de producción adicionales para empezar. Las reglas, checklist, GDD, calendario y evidencia existentes ya cubren continuidad. Se mantiene H0 activo hasta que el autor indique iniciar una tarea de H1.

## Estado real de agentes

Codex y Antigravity ya descubren las 28 skills compartidas (14 Unity y 14 Blender) y pueden leer sus instrucciones (SET-08 completado). AGENTS reglas 13 y 14 exigen selección autónoma por criterio y tarea. El uso de una guía no demuestra una animación o cámara implementada.

La lectura nativa MCP previa de Codex en laptop está registrada en Tests/H0-LAPTOP-REVIEW.md. SET-04 conserva pendiente la enumeración explícita del recurso de instancias. El turno actual no expone Unity MCP: no se ejecutó una nueva prueba de conexión, ni se debe asumir que el editor esté cerrado o el servidor averiado por esa ausencia.

## Fuentes consultadas

- [Photon Fusion: SDK, requisitos y versiones](https://doc.photonengine.com/fusion/v2/getting-started/sdk-download).
- [Cinemachine 3.1](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/index.html).
- [Animation Rigging 1.4](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.4/manual/index.html).
- [Memory Profiler 1.1](https://docs.unity3d.com/Packages/com.unity.memoryprofiler@1.1/manual/index.html).

Fuentes locales de inventario: Game/Packages/manifest.json, Game/Packages/packages-lock.json. Pruebas históricas: Docs/Tests/SET-01 a SET-08, H0-LAPTOP-REVIEW. Conservar esas evidencias como historia; las correcciones posteriores no convierten una prueba pasada en una prueba nueva.

## Decisión del autor: paquetes para instalar después (2026-10-29)

El autor aceptó Photon Fusion 2, Cinemachine, Animation Rigging y Memory Profiler para instalación futura. No volver a tratarlos como propuestas sin aceptar ni olvidarlos al cambiar de agente/equipo. Mantener el orden y los criterios anteriores: compatibilidad/versiones y prueba pertinente antes de dar cada integración por validada. La solicitud posterior ordenó instalarlos: los tres UPM ya se instalaron y Fusion continúa pendiente de descarga autenticada.

## Plugins y conexiones: revisión del 2026-10-29

No confundir paquete Unity (código del proyecto), skill (instrucciones del agente) y plugin/conector (integración con una herramienta o servicio).

- GitHub: el catálogo consultado lo devuelve instalado. Útil para repositorio, revisión de cambios, incidencias y CI. Git local y push ya tienen evidencia; no se hizo una nueva prueba del conector GitHub ni de sus permisos.
- Sites: el catálogo lo devuelve instalado por defecto. No hace falta para el gameplay; podría utilizarse para una web de presentación si se pide. No se creó ni publicó una web.
- Coplay MCP 10.3.0: integración Unity elegida y versionada, con evidencia histórica de funcionamiento. No aparece en las herramientas del turno actual; eso no prueba que se haya desinstalado ni que el servidor esté averiado. No se instala otro puente.
- El catálogo de capacidades de esta sesión también ofrece herramientas de documentos, hojas/presentaciones, imágenes, navegación y control de aplicaciones. Su disponibilidad no implica que todas sean plugins instalados manualmente ni conexiones externas autenticadas. Esta revisión no es un inventario exhaustivo de la configuración global de ambos agentes.

No hace falta añadir plugins para comenzar H1. Figma fue encontrado en el catálogo como no instalado: opción futura si se decide diseñar pantallas y revisar composiciones allí. No se recomienda contratarlo ni conectarlo ahora para suplir la UI nativa de Unity. Un plugin de búsqueda documental tampoco sustituye documentación oficial y APIs de la versión instalada. No añadir Superpowers u otra colección completa solo por ampliar catálogo: ya hay guías y flujo de validación.

Se usó la guía plugin-management para buscar integraciones; no se instalaron plugins ni se cambiaron permisos, conexiones o credenciales. No se inspeccionó el inventario global de Antigravity.

Investigación adicional, todavía propuesta: [Blender para agentes](BLENDER_RESEARCH.md), con herramientas de modelado, rigging, animación y exportación Unity. No se instaló ninguna integración Blender.

Actualización Blender: instalación autorizada y prueba técnica en laptop completadas; [configuración actual](BLENDER_SETUP.md), evidencia SET-09. La investigación enlazada arriba conserva su fecha anterior; ya no describe el estado actual. El estado actual de los paquetes Unity se detalla al inicio de este documento y en SET-10.

## Actualización: instalación solicitada e IA 3D

La instrucción anterior de diferir instalaciones queda sustituida por la solicitud actual de instalarlas. Se mantienen las pruebas de integración por tarea; instalar no significa que haya cámara/IK/medición implementados. Blender se usa siempre con skills (AGENTS regla 14). Tripo/Meshy/Hunyuan3D forman parte del flujo autorizado descrito en GENERATIVE_ASSETS.md; las claves, cuentas y posibles costes se resuelven antes de cada servicio.

## Prioridades de preparación restantes

Estado posterior a las notas históricas siguientes: Fusion 2.1.3 Build 2390 instalado y conexión básica comprobada el 2 de noviembre; Obsidian también instalado/configurado (OBS-01/OBS-02). Preparación por equipo en PHOTON_SETUP.md y continuación en CHAT_HANDOFF.md. Los bloqueos anteriores de descarga se conservan como historia, ya superados.

Actualización 2026-11-02: Photon respondió HTTP 200 desde la nueva red; retomar instalación como prioridad técnica 1, sin confundir acceso web con clientes conectados. Obsidian 1.14.5 instalado y abierto como vault en laptop, con `.obsidian/` excluido en `.gitignore` (OBS-01 completado; ver Tests/OBS-01.md). Objetivo actual: MVP para el 3 de noviembre; pendientes, decisiones y orden propuesto en PRE_MVP_REVIEW.md. Coplay respondió por protocolo; en Antigravity se verificaron las 28 skills, el autoarranque de Blender 5.2.3 LTS y llamadas MCP nativas (`get_addon_status`, `get_scene_info`). Evidencia Tests/H0-MVP-REVIEW.md, SET-08.md, SET-09.md y OBS-01.md.

1. Instalación Fusion y conexión básica completadas en laptop (NET-01A). Continuar con alcance MVP y H1; comprobar PC/laptop en NET-01B, sin atribuir gameplay a la escena técnica.
2. Configurar acceso local a un proveedor IA elegido cuando haya una tarea de asset, sin activar los tres por rutina ni gastar créditos sin acuerdo. Para HY3D, comprobar GPU/VRAM y licencia antes de instalar dependencias/pesos.
3. Elegir un humanoide/licencia y un set mínimo de animaciones; verificar importación en Unity y estilo, no producir un catálogo completo antes de esa muestra.
4. Confirmar rúbrica/duración con docente, primer tramo de Abrir paso y una primera ventaja/perk al llegar a progresión.
5. En laptop ya se comprobaron en Antigravity las 28 skills, autoarranque de Blender y llamadas MCP nativas; queda comprobar llamada nativa a Blender desde Codex con `blender.exe` abierto y preparar el otro equipo mediante Git y herramientas locales, sin copiar configuración secreta.

No hacen falta más colecciones de skills o sistemas genéricos para empezar. Los paquetes instalados son infraestructura: la primera cámara, rig jugable y captura de memoria se validarán en sus tareas.

Seguimiento del autor (2026-10-29): la red de la universidad bloquea el sitio Photon. Fusion queda pendiente de ALTA PRIORIDAD; descargar desde una red permitida cuando sea posible, sin eludir el bloqueo. No hay SDK descargado/importado. Consulta adicional por Coplay confirmó Game en Unity 6000.5.6f1, sin compilación/importación ni Play Mode activos, SampleScene con tres raíces y los tres paquetes UPM registrados. No se repitió la build.
