# Preparación antes del desarrollo

Revisión: 2026-10-29. Hito H0. Plan de paquetes aceptado por el autor para instalación futura, sin orden de instalarlos en esta sesión ni funcionalidades existentes. Contraste estático de manifest/packages-lock, catálogo de skills, documentación del proyecto y fuentes primarias. No se abrió/controló Unity en esta revisión.

## Paquetes y orden recomendado

| Componente | Estado en el proyecto | Recomendación y momento |
| --- | --- | --- |
| Photon Fusion 2 | Confirmado, no instalado | Prioridad H1. Revisar SDK compatible con 6000.5.6f1, App ID y topología antes de importar; probar dos clientes antes de construir gameplay sobre red |
| Cinemachine | No está en manifest/lock | Aceptado para instalación futura: cámara sobre el hombro, apuntado y blends. Evaluar rama 3.x en CAM-01A, comprobar versión compatible en Package Manager y prueba de cámara local; no instalar solo por tener la skill |
| Animation Rigging | No está en manifest/lock | Aceptado para instalación futura; diferir hasta tener rig/animaciones y una necesidad de IK: manos sobre arma o apuntado. Comprobar orden de evaluación y autoridad; no resuelve por sí solo retargeting o malos clips |
| Memory Profiler | No está en manifest/lock | Aceptado para instalación futura; añadir cuando haya assets y una pregunta de memoria medible; usar primero Unity Profiler/Frame Debugger ya incluidos en el editor |
| Input System 1.20.0 | Ya fijado | Conservar; no instalar otro sistema de entrada |
| URP y Shader Graph 17.5.0 | Ya resueltos | Conservar; no cambiar pipeline para comenzar |
| Timeline 1.8.12 | Ya fijado | Suficiente para evaluar escenas narrativas breves cuando corresponda NAR-01A; no añadir otro secuenciador |
| AI Navigation 2.0.14 | Ya fijado | Usar para navegación al implementar el primer enemigo; no instalar otro paquete por adelantado |
| uGUI 2.5.0 | Ya fijado | Base UI propuesta del GDD; elegir el framework por tarea usando ui, sin mezclar con UITK por tener ambas guías |
| Test Framework 1.7.0 | Ya fijado | Usar para lógica y regresiones útiles; no agregar otra suite de pruebas por rutina |
| Coplay MCP 10.3.0 | Ya fijado | Mantener como puente; no instalar otro MCP/CLI para cumplir ejemplos |

No se recomienda añadir ahora Addressables, DOTS/ECS, un contenedor DI, inventarios/quests genéricos, otro networking o frameworks completos de terceros. La base ya permite empezar un prototipo acotado cuando se resuelvan los requisitos de H1. Es una decisión de alcance para este proyecto, no una prohibición universal.

### Compatibilidad de Photon pendiente

La página SDK & Download consultada ofrece Fusion 2.1.3 estable y 2.0.13 estable; enumera Unity 2021.3.45, 2022.3.45, 6.0.x y 6.3.x. No enumera nuestra rama 6000.5.6f1. No se concluye incompatibilidad ni se cambia el editor por inferencia. En NET-01A se debe contrastar la versión elegida con notas/soporte del proveedor, y verificar importación, compilación, build y sesión con dos clientes en esta versión exacta. Registrar si la prueba es empírica o si hay confirmación oficial. La cuenta/App ID Fusion requiere intervención del autor si no existe.

Las versiones de Cinemachine, Rigging y Memory Profiler en las páginas consultadas son referencias de ramas, no pins aprobados para este checkout. Fijar versión solo al resolver la tarea en Unity y registrar manifest/lock tras validación.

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

Codex ya descubre las catorce skills en este chat y puede leer sus instrucciones. Antigravity tiene comprobada la base histórica de diez; falta confirmar las cuatro nuevas tras recargar. AGENTS regla 13 exige selección autónoma por criterio y tarea. El uso de una guía no demuestra una animación o cámara implementada.

La lectura nativa MCP previa de Codex en laptop está registrada en Tests/H0-LAPTOP-REVIEW.md. SET-04 conserva pendiente la enumeración explícita del recurso de instancias. El turno actual no expone Unity MCP: no se ejecutó una nueva prueba de conexión, ni se debe asumir que el editor esté cerrado o el servidor averiado por esa ausencia.

## Fuentes consultadas

- [Photon Fusion: SDK, requisitos y versiones](https://doc.photonengine.com/fusion/v2/getting-started/sdk-download).
- [Cinemachine 3.1](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/index.html).
- [Animation Rigging 1.4](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.4/manual/index.html).
- [Memory Profiler 1.1](https://docs.unity3d.com/Packages/com.unity.memoryprofiler@1.1/manual/index.html).

Fuentes locales de inventario: Game/Packages/manifest.json, Game/Packages/packages-lock.json. Pruebas históricas: Docs/Tests/SET-01 a SET-08, H0-LAPTOP-REVIEW. Conservar esas evidencias como historia; las correcciones posteriores no convierten una prueba pasada en una prueba nueva.

## Decisión del autor: paquetes para instalar después (2026-10-29)

El autor aceptó Photon Fusion 2, Cinemachine, Animation Rigging y Memory Profiler para instalación futura. No volver a tratarlos como propuestas sin aceptar ni olvidarlos al cambiar de agente/equipo. Mantener el orden y los criterios anteriores: compatibilidad/versiones y prueba pertinente antes de dar cada integración por validada. Esta instrucción guarda el plan; no pide instalar ahora. Los cuatro siguen sin instalarse en esta sesión.

## Plugins y conexiones: revisión del 2026-10-29

No confundir paquete Unity (código del proyecto), skill (instrucciones del agente) y plugin/conector (integración con una herramienta o servicio).

- GitHub: el catálogo consultado lo devuelve instalado. Útil para repositorio, revisión de cambios, incidencias y CI. Git local y push ya tienen evidencia; no se hizo una nueva prueba del conector GitHub ni de sus permisos.
- Sites: el catálogo lo devuelve instalado por defecto. No hace falta para el gameplay; podría utilizarse para una web de presentación si se pide. No se creó ni publicó una web.
- Coplay MCP 10.3.0: integración Unity elegida y versionada, con evidencia histórica de funcionamiento. No aparece en las herramientas del turno actual; eso no prueba que se haya desinstalado ni que el servidor esté averiado. No se instala otro puente.
- El catálogo de capacidades de esta sesión también ofrece herramientas de documentos, hojas/presentaciones, imágenes, navegación y control de aplicaciones. Su disponibilidad no implica que todas sean plugins instalados manualmente ni conexiones externas autenticadas. Esta revisión no es un inventario exhaustivo de la configuración global de ambos agentes.

No hace falta añadir plugins para comenzar H1. Figma fue encontrado en el catálogo como no instalado: opción futura si se decide diseñar pantallas y revisar composiciones allí. No se recomienda contratarlo ni conectarlo ahora para suplir la UI nativa de Unity. Un plugin de búsqueda documental tampoco sustituye documentación oficial y APIs de la versión instalada. No añadir Superpowers u otra colección completa solo por ampliar catálogo: ya hay guías y flujo de validación.

Se usó la guía plugin-management para buscar integraciones; no se instalaron plugins ni se cambiaron permisos, conexiones o credenciales. No se inspeccionó el inventario global de Antigravity.

Investigación adicional, todavía propuesta: [Blender para agentes](BLENDER_RESEARCH.md), con herramientas de modelado, rigging, animación y exportación Unity. No se instaló ninguna integración Blender.

Actualización Blender: instalación autorizada y prueba técnica en laptop completadas; [configuración actual](BLENDER_SETUP.md), evidencia SET-09. La investigación enlazada arriba conserva su fecha anterior; ya no describe el estado actual. No se instalaron los cuatro paquetes Unity aceptados.
