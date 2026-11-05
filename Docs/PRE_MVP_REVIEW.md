# Pendientes antes del MVP

Actualización 2026-11-05: implementación autorizada, prototipo y correcciones presentes. Este documento conserva revisión previa; el estado de ejecución está en STATE/MVP_RESUME y Tests/MVP-FIX-01. No volver a instalar ni preguntar decisiones ya aceptadas por los pendientes históricos de abajo.


Actualización posterior del 2026-11-02: misión industrial de puerta/aguante aceptada; el autor confirma movilidad completa, equipo, armas recogibles, cinemáticas y contenido dentro del MVP. No aceptó aplazarlos. Presentación individual en laptop con internet; enemigo tipo infectado por concretar. Plan vigente en [MVP_PLAN.md](MVP_PLAN.md); esta actualización prevalece sobre propuestas anteriores conservadas abajo.

Revisión: 2026-11-02, America/La_Paz. Fuente de diseño: GDD.md v0.3. Objetivo comunicado por el autor: MVP para la revisión del martes 3 de noviembre de 2026. Es una fecha deseada, sin rúbrica concreta confirmada ni garantía de terminar todas las funciones del GDD. No se implementó gameplay en esta revisión.

## Prioridades

Esta lista expresa prioridad de atención, no dependencias de ejecución. Obsidian y las decisiones de diseño pueden avanzar sin esperar a Fusion.

| Prioridad / ID | Pendiente | Criterio para cerrarlo |
| --- | --- | --- |
| 1 / NET-01A | Instalación técnica completada en laptop | SDK 2.1.3 Build 2390, App ID local, build Windows y conexión Host/Client en dos procesos comprobados. Prueba entre equipos pendiente de NET-01B; ver Tests/NET-01A.md |
| 2 / MVP-PLAN-01 | Cerrar alcance demostrable y fecha del MVP | Lista explícita de incluido/excluido, ruta de demostración y aceptación del autor; confirmar expectativas del docente |
| 3 / REV-01 | Concretar primera misión, personajes y reglas necesarias | Ficha de primera misión, personaje inicial, enemigo inicial y reglas de fracaso/checkpoint suficientes para implementar sin inventar decisiones |
| 4 / ART-01A | Aprobar dirección visual y un humanoide/animaciones de muestra | Referencias coherentes, licencia, rig/Avatar y clips importados, revisión visual en Unity. La selección final de todo el catálogo no bloquea un primer personaje provisional |
| 5 / OBS-01 | Obsidian instalado y abierto como vault (completado en laptop) | Obsidian 1.14.5 verificado abriendo los documentos existentes sin duplicarlos y `.obsidian/` excluido en `.gitignore` (ver Tests/OBS-01.md) |
| 6 / PLAN-DEP-01 | Convertir los hitos en tareas ejecutables ordenadas | Dependencias explícitas hacia tareas anteriores, sin ciclos, con aceptación, archivos y responsables definidos según WORKFLOW.md |
| 7 / SET-04, SET-09 | Completar comprobaciones restantes en Codex y otro equipo | SET-08 ya quedó cerrado y Antigravity verificó las 28 skills y Blender MCP nativo con autoarranque en laptop; queda llamada nativa Blender con `blender.exe` abierto en Codex y enumeración SET-04 |
| 8 / PKG-CAM, PKG-IK, UI-03A | Integrar herramientas en contenido real | Cámara, animación y primera UI probadas sobre una tarea autorizada; instalar paquetes no las implementó |
| 9 / REL-01, QA-01A | Preparar demostración del MVP | Build identificada, ruta de juego repetible, éxito/fracaso/reinicio y prueba humana; dos clientes para la parte de red |

La prioridad de instalación Fusion está resuelta técnicamente en laptop; ahora corresponde cerrar alcance y elegir las referencias necesarias para el MVP. Obsidian es una tarea aceptada independiente y no una dependencia del ejecutable.

## Decisiones de diseño abiertas

| Área | Ya confirmado | Falta concretar |
| --- | --- | --- |
| Campaña | Avance entre lugares, aguante, checkpoints; extracción secundaria | Premisa, misión del equipo, principio y final de historia, relación entre capítulos, desbloqueo/selección y primera ruta. Cantidad/duración final después de medir una misión y aclarar rúbrica |
| Personajes | Humanoides; cada personaje con especialidad/habilidades propias | Quiénes son, por qué cooperan, personaje inicial, habilidad/perk inicial y diferenciación. Técnica/exploración/apoyo siguen propuestas; no están aprobadas como elenco final |
| Enemigos | Humanoides y un primer arquetipo para prototipo | Facción/amenaza, aspecto y ataque inicial; zombis, humanos o robots no decididos |
| Gráficos | Unity URP, cámara sobre el hombro | Referencias de personajes/entorno/UI, estilización, paleta, iluminación y nivel de detalle. El 3D estilizado y suspense industrial del GDD son propuestas, no decisiones artísticas cerradas |
| Movimiento y combate | Agachado, salto, esquiva, apuntado y cuerpo a cuerpo incluidos en el diseño inicial | Forma de esquiva, stamina, interrupciones, cuerpo a cuerpo rápido/equipable y restricciones de armas |
| Derrota/checkpoints | Checkpoint normal y reinicio completo en difícil | Qué se restaura, intentos, caída en solitario, compañeros incapacitados, abandono y hallazgos temporales |
| Progreso | Perks/equipo permanente y moneda jugando, sin microtransacciones | Primera mejora con efecto concreto, recompensas, pago al fracasar y guardado |
| Evaluación | Entrega final 1 de diciembre; revisiones martes/jueves | Rúbrica específica del MVP, duración exigida, red/equipos de demostración y significado de contenido para un día |

Cerrar primero lo que afecta al MVP. No es necesario diseñar todo el elenco, todos los perks ni toda la campaña antes de probar la primera misión. Tampoco sustituir preguntas abiertas por decisiones silenciosas.

## Propuesta de MVP, pendiente de aprobación

Una misión corta basada en Abrir paso: iniciar partida -> desplazarse hasta un objetivo -> activar mecanismo y aguantar -> avanzar al destino -> resultado -> reiniciar. Un humanoide inicial, un enemigo y un arma como muestra, con presentación provisional coherente y objetivo legible. Conservar la comprobación individual y cooperativa de dos clientes, sin prometer cuatro jugadores ni una campaña completa para esta revisión.

Esta propuesta no aprueba por sí sola recortar movilidad, cuerpo a cuerpo, cooperación, checkpoints o progresión confirmados. El autor debe decidir cuáles se demuestran ya y cuáles quedan explícitamente pendientes en la entrega MVP. Un recorrido sin amenaza, estados de misión ni resultado sería una prueba técnica, insuficiente para demostrar la idea de avance y aguante.

Separar el MVP de la entrega final: una misión demostrable no satisface automáticamente todo el GDD ni el requisito todavía ambiguo de duración. Si no llega la red, informar que se presenta una prueba local parcial; no llamarla MVP multiplayer validado.

## Preparación de la checklist por dependencias

CHECKLISTS.md conserva tareas agrupadas por hitos y aún no es una lista completa en orden de ejecución. Cruces detectados: ANIM-01B en H1 necesita assets/animaciones cuya selección ART-01A está en H4; H2-QA necesita presentar objetivos aunque la UI general figure en H4; el personaje de H1 requiere decisiones/contratos de datos antes de la expansión CLASS-01A en H3. Resolverlos adelantando muestras/contratos mínimos y separándolos de la presentación/contenido final, sin duplicar implementación.

Orden de bloques propuesto para descomponer después de aprobar el MVP:

| Orden | Bloque | Predecesores |
| --- | --- | --- |
| 01 | Alcance, aceptación y ruta de demostración | Ninguno |
| 02 | Referencia visual y selección del humanoide/rig/clips iniciales | 01 |
| 03 | Importación/configuración técnica Fusion | Ninguno; prioridad de atención 1 |
| 04 | Contratos de datos, autoridad y fronteras entre módulos | 01, 03 |
| 05 | Sala técnica, unión y spawn de dos jugadores | 03, 04 |
| 06 | Movimiento y cámara local; animación base cuando estén los clips | 02, 04, 05 |
| 07 | Combate, daño y enemigo inicial | 02, 04, 06 |
| 08 | Interacción y estados de avance/aguante/destino | 04, 06, 07 |
| 09 | HUD mínimo, fracaso/checkpoint/resultado/reinicio del recorrido | 04, 08 |
| 10 | Contenido adicional del MVP que se haya aceptado expresamente | 01, 09 |
| 11 | Integración y pruebas de ruta completa, solo y dos clientes | 05, 06, 07, 08, 09, 10 |
| 12 | Build, prueba humana y correcciones de demostración | 11 |

Es un borrador de bloques, no la checklist granular ni una autorización para implementar. Las ramas independientes pueden trabajarse a la vez con checkout/archivos separados; Unity sigue teniendo un solo controlador por instancia. La implementación de UI mínima puede dividirse en presentación y enlace a estado una vez definidos los contratos del bloque 04. Cada subtarea tendrá dependencias concretas y aceptación propias antes de asignarse.

## Herramientas y plugins

DOTween y NaughtyAttributes están instalados, además de Cinemachine, Animation Rigging, Timeline, uGUI y AI Navigation. Inventario en UNITY_PLUGINS.md. No se requieren plugins adicionales para definir este MVP. Un paquete de animaciones/modelos se elige después de dirección visual/licencia; no confundir un sistema de animación con clips listos.

Photon Fusion es un SDK de red y también está distribuido oficialmente como plugin en Asset Store: https://assetstore.unity.com/packages/tools/network/photon-fusion-multiplayer-sdk-267958 . La ficha consultada ofrece 2.1.3 gratuita con EULA no estándar. Instalar una sola copia del SDK, por una distribución oficial; no sumar Asset Store y descarga directa como si fueran dos plugins distintos. Cuenta, condiciones del servicio y App ID se resuelven antes de probar conexiones; no suponer que descargar gratis implica cualquier capacidad de servicio gratuita.

## Verificación de esta revisión

Evidencia actual y límites en Tests/H0-MVP-REVIEW.md. Esa auditoría fue documental. Después se completó instalación Fusion con escena técnica, build y conexión en NET-01A; no hay gameplay propio. GDD/PDF actualizan su estado técnico sin aprobar nuevas decisiones de alcance.
