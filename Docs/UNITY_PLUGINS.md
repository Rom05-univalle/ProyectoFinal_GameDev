# Plugins y paquetes de Unity

Selección para Línea de Ruptura, Unity 6000.5.6f1 y Windows. Revisión: 2026-10-29. Instalar una herramienta no implementa una mecánica ni sustituye su prueba humana. Las versiones instaladas y las pruebas por equipo se registran en TOOLS.md y Tests/SET-10.md / SET-11.md.

| Herramienta | Distribución y versión | Uso previsto y skills |
| --- | --- | --- |
| DOTween gratuito | Asset Store, Demigiant, 1.3.045 | Transiciones de paneles, alfa, barras y feedback de UI; ui, ui-ugui y gamedev-visual-review. No sustituye las animaciones esqueléticas ni la simulación Fusion |
| NaughtyAttributes | Asset Store, Denis Rizov, 2.1.6 | Atributos para organizar/validar campos del Inspector; unity-developer y gamedev-architecture. No es UI para el jugador ni un sistema de validación de red |
| Cinemachine | Unity Registry, 3.1.7 | Cámara sobre el hombro, apuntado y blends; unity-cinemachine y gamedev-game-feel |
| Animation Rigging | Unity Registry, 1.4.1 | IK y ajustes de manos/apuntado al disponer de rig; unity-animator y unity-developer |
| Animator / Mecanim | Integrado en Unity | Estados, capas y blend trees de personajes; unity-animator |
| Timeline | Unity Registry, 1.8.12 | Cinemáticas breves; unity-timeline y unity-cinemachine |
| uGUI / TextMesh Pro | uGUI 2.5.0 | Menús y HUD; ui, ui-ugui y gamedev-visual-review. Importar recursos TMP cuando la primera pantalla los necesite |
| Memory Profiler | Unity Registry, 1.2.0 | Diagnóstico de memoria junto a Profiler/Frame Debugger; unity-developer |
| AI Navigation | Unity Registry, 2.0.14 | Navegación de enemigos al llegar a su tarea autorizada |
| Photon Fusion 2 | Proveedor oficial, 2.1.3 Stable Build 2390; importado en laptop | Base técnica de H1; unity-developer y gamedev-architecture. App ID local, build y conexión Host/Client en dos procesos comprobados. Gameplay y prueba entre equipos pendientes; ver Tests/NET-01A.md |

## Fuentes y configuración de los nuevos plugins

- [DOTween en Asset Store](https://assetstore.unity.com/packages/tools/animation/dotween-hotween-v2-27676), [documentación del proveedor](https://dotween.demigiant.com/documentation.php). Adquirido e importado desde My Assets; fuentes del paquete en Game/Assets/Plugins/Demigiant/DOTween. Setup aplicado con Audio, Physics, Physics2D, Sprites y UI activados; UITK y complementos externos desactivados. Settings compartidos en Game/Assets/Resources/DOTweenSettings.asset, Safe Mode activo y diagnóstico ErrorsOnly. No se adquirió Pro ni DOTween Timeline.
- [NaughtyAttributes en Asset Store](https://assetstore.unity.com/packages/tools/utilities/naughtyattributes-129996), [documentación y código del autor](https://github.com/dbrizov/NaughtyAttributes). Importado en Game/Assets/NaughtyAttributes; sin Samples ni Scripts/Test del proveedor. Core disponible para player y ensamblado Editor limitado al editor. La presentación de un Inspector propio se comprobará cuando exista el componente que lo necesite.
- Ambas fichas de Asset Store indican Standard Unity Asset Store EULA y Extension Asset. El autor confirmó aceptar los términos para cada adquisición. Conservar avisos del proveedor y el acceso restringido del repositorio; no publicar los paquetes como descargas independientes. Los equipos adicionales deben usar una cuenta con los derechos correspondientes.

## Criterio de selección

El autor autorizó evaluar e instalar herramientas útiles de animación, UI y desarrollo. Se eligieron DOTween y NaughtyAttributes para complementar la base existente. No hay compras ni costes de suscripción autorizados.

Se revisó Animancer Lite v8: aporta un flujo alternativo basado en Playables y limita funciones respecto a Pro. No se incorpora al flujo Animator acordado. No se añaden ahora otro secuenciador, otro controlador de personaje, frameworks de inventario/quests ni colecciones completas de UI. Revisar una extensión concreta al existir un control o tarea que la justifique. Tampoco se incorporaron packs de clips: la selección de humanoide, licencia y estilo sigue pendiente.

Las skills originales/adaptadas son instrucciones para agentes; estos plugins aportan código o herramientas a Unity. Coplay MCP conecta el agente con el editor. Ninguno instala ni valida automáticamente los demás.

## Continuación

En otro equipo, actualizar el repositorio y abrir Game/ con la versión fijada; conservar GUID/.meta y esperar importación. No reinstalar otra versión encima de los archivos compartidos por rutina. Usar las skills pertinentes por iniciativa propia según AGENTS regla 13. Comprobar estas instalaciones allí antes de afirmar que funcionan en ese equipo.
