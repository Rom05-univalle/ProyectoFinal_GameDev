# SET-10 - Paquetes Unity e integración del plan IA 3D

Fecha: 2026-10-29. Laptop. Codex. Alcance: instalación solicitada por el autor, reglas de skills Blender y plan de generación 3D. Estado: tres paquetes UPM instalados y comprobados; Fusion pendiente de descarga autenticada. No se implementó gameplay.

## Instalación y validación ejecutadas

- Checkout limpio al iniciar. Consultados manifest/lock, versión fija 6000.5.6f1 y registro oficial packages.unity.com. Añadidos pins Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0. Unity resolvió packages-lock y dependencias transitivas, incluidas Splines 2.9.0, Burst 1.8.29, Profiling Core y Editor Coroutines. Las versiones resueltas se conservan en lock; no se reemplazó pipeline ni editor.
- El comando de apertura Unity fue rechazado por revisión automática con blocked by policy. Se pidió abrir Game/ al autor; posteriormente se observó el editor correcto abierto y funcionando. No se eludió el bloqueo ni se declaró que el comando rechazado funcionó.
- Prueba Coplay vía cliente MCP Python/HTTP: enumeración de instancias encontró Game@c9a511863acc5f62, selección explícita y consulta live confirmaron ruta Game de este repositorio, Unity 6000.5.6f1 y los tres paquetes/versiones registrados. No había compilación/importación pendientes al consultar.
- SampleScene mantiene tres objetos raíz. Entrada Play Mode ejecutada y playing true observado; salida ejecutada y playing false observado en la consulta final. No se añadieron componentes/objetos de gameplay ni se guardaron cambios de escena.
- Console consultada: cinco excepciones NoSubscription del servicio generativo Unity AI y mensajes de conexión/StartupConfigRewrite de Coplay. No se observaron errores C# en la consulta; no se presenta como Console vacía ni como prueba de funcionalidad de cámara/IK.
- Build ejecutada mediante manage_build, job build-1e7b5afbe8, StandaloneWindows64, SampleScene. Resultado final MCP: succeeded, cero errores, 485 advertencias, 126.79 MB, 61.5877733 segundos. No se lanzó el player en esta tarea. Las advertencias Hidden/Sentis ya tenían evidencia histórica; no se retiraron dependencias para silenciarlas.
- Unity modificó de forma transitoria preloadedAssets/InputSystem y activó UnityConnectSettings durante las pruebas. Diff revisado y restaurados ambos ajustes a su estado inicial; no se habilitaron servicios cloud como decisión del proyecto. Archivos de recomendaciones IDE .vscode se excluyen de Git. PerformanceTestRunInfo/Settings fueron generados temporalmente por el paquete de pruebas de rendimiento durante build y ya no aparecían al revisar el estado final.
- Un intento de limpieza por execute_code fue rechazado por el filtro AssetDatabase.DeleteAsset del MCP; no se desactivó el filtro ni se ejecutó esa eliminación. No hubo archivos de Resources nuevos pendientes al revisar el diff final.

## Fusion: comprobación y bloqueo concreto

La descarga oficial Fusion SDK 2.1.3 Stable Build 2390 devolvió 403 / Sign in to download. Se pidió al autor autenticarse, descargar el .unitypackage y comunicar su ruta local. No se usaron mirrors ni se instalaron SDK alternativos. No hay Fusion importado ni App ID configurado ni prueba de dos clientes. La página de requisitos enumera Unity 6.0/6.3, no la rama exacta 6000.5: compatibilidad por confirmar sin cambiar editor por suposición.

## Documentación y producción

AGENTS regla 14 obliga a usar skills en toda operación Blender. GENERATIVE_ASSETS.md registra Tripo, Meshy e Hunyuan3D como flujo confirmado, diferenciando APIs/cuentas/créditos/licencias y requisitos locales; no hubo conexión, gasto, descarga de pesos ni generación. GDD y documentos activos se actualizan sin convertir propuestas de diseño abiertas en decisiones. Las pruebas históricas se conservan como tales.

La validación de esta instalación no demuestra cámara implementada, deformación de personaje, rendimiento ni medición de memoria. Eso se comprueba al ejecutar CAM-01A/ANIM y tareas de profiling. No se comprobó instalación en el otro PC.

## Revisión documental final

GDD/PDF actualizado, 22 páginas; reapertura con pypdf y presencia de proveedores/versiones comprobadas. Páginas renderizadas e inspeccionadas en cuatro hojas de contacto; sin recortes visibles, con avisos de configuración de fuentes Poppler ya registrados en DOC-003. Se comprobaron 36 documentos Markdown de AGENTS/README/Docs sin enlaces locales faltantes. Pins manifest/lock coinciden.

## Fuentes y continuación

Fuentes: registro oficial packages.unity.com, página Photon SDK y manuales/licencias de los proveedores enlazados en PREDEVELOPMENT y GENERATIVE_ASSETS. Paso necesario del autor: descarga autenticada Fusion; después importar y validar. Para IA: seleccionar proveedor/cuenta y coste por tarea sin compartir claves en chat/Git.

Seguimiento del autor (2026-10-29): la red de la universidad bloquea el sitio Photon. Fusion queda pendiente de ALTA PRIORIDAD; descargar desde una red permitida cuando sea posible, sin eludir el bloqueo. No hay SDK descargado/importado. Consulta adicional por Coplay confirmó Game en Unity 6000.5.6f1, sin compilación/importación ni Play Mode activos, SampleScene con tres raíces y los tres paquetes UPM registrados. No se repitió la build.
