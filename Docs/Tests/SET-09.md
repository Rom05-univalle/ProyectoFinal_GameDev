# SET-09 - Blender, MCP y skills de assets

Fecha: 2026-10-29. Equipo: laptop. Codex. Estado: instalación y pruebas técnicas locales completadas; llamada nativa/descubrimiento tras recarga en ambos agentes y round-trip Unity pendientes.

## Pruebas ejecutadas

- Git limpio al iniciar. Blender 5.2.3 LTS (e13b728c6880) detectado en proceso existente y confirmado por --version. Había escena sin guardar con Camera, Cube y Light; no se guardó sobre ella ni se sustituyeron sus objetos.
- uv tool install --python python mcp-for-blender==2.2.6 ejecutado. Addon instalado mediante la CLI de esa distribución. Activación Blender MCP y Rigify comprobada en la sesión viva y preferencias guardadas.
- Respaldos locales previos de archivos de configuración/preferencias en LocalConfig/blender-setup, ignorados. Entrada blender añadida a Codex y Antigravity; comparación semántica confirmó que las demás entradas de servidores no cambiaron. Codex mcp get blender confirmó enabled true, STDIO y versión fijada. No se imprimieron secretos.
- Listener observado en 127.0.0.1:9876, propiedad del proceso Blender. Consulta socket de escena respondió tres objetos. Prueba real MCP por cliente Python STDIO: initialize, list_tools, get_addon_status y execute_blender_code respondieron. Protocolo 15 coincidente, addon 1.8, Blender 5.2.3; Rigify activo, bibliotecas/generadores externos off y telemetry_consent false. Es una prueba de protocolo, no una llamada nativa desde el catálogo de herramientas de este chat.
- Catorce skills descargadas con skill-installer desde el commit fijado, adaptadas y leídas por ámbitos pertinentes. Las 28 skills totales pasan quick_validate con Python del entorno MCP Unity existente. Los 36 scripts Blender pasan ast.parse; esto no equivale a auditar exhaustivamente ni ejecutar todos. Enlaces Markdown locales de las guías Blender comprobados sin destinos faltantes.
- Proceso Blender background separado, factory-startup: rigify_build generó basic_human, rig de 222 huesos (35 deformantes) y esqueleto de juego de 36 huesos. No se ajustó un personaje humanoide ni se probó skinning humano con ese rig.
- Prueba adicional de deformación: malla de 12 vértices/20 triángulos, un material, UV y rig de dos huesos, acción con keyframes 1/12/24. Cambio de vértices evaluados comprobado entre 1 y 12. qa_check y rig_check devolvieron pass true, sin errores/advertencias para ese objeto. No demuestra calidad de una animación humana.
- Guardado de fuente probe.blend (139880 bytes), FBX (45692 bytes) y renders locales. Reimportación FBX en otro proceso factory-startup: una malla, un armature, dos huesos, una acción ProbeRig|Scene, escala de armature 1/1/1 y tamaño aproximado 0.4/0.4/2.0. No se importó en Unity.
- Renderizadas e inspeccionadas dos hojas con vistas frontal/lateral/tres cuartos; se aprecia cambio de pose. Copias de evidencia abajo. Archivos de prueba .blend/FBX y scripts diagnósticos permanecen locales ignorados; no son assets del juego ni scripts de setup Unity.
- GDD actualizado con las catorce guías Blender (28 totales); PDF reabierto, 21 páginas, renderizado e inspeccionado en cuatro hojas de contacto sin recortes visibles. Los avisos de configuración de fuentes Poppler siguen presentes como en DOC-003. Se verificaron 55 Markdown de documentación/guías Blender sin enlaces locales faltantes.
- El editor Blender volvió a Vista 3D. Consulta final conserva Camera/Cube/Light, MCP y Rigify activos. No hubo cambios en Game/ ni instalación de paquetes Unity.

## Incidencias corregidas

El instalador copió el addon pero falló al imprimir una flecha en cp1252; repetición con -X utf8 completada. La primera activación no importó el addon por ruta de scripts de una sesión iniciada antes de instalarlo; se actualizó la ruta y caché de importación, y se activó. quick_validate rechazó compatibility en frontmatter de blender-core; se retiró ese campo, manteniendo requisito en el cuerpo. No se cambiaron versiones para ocultar fallos.

## Evidencia visual técnica

![Pose inicial](Evidence/SET-09/rig-frame-01.png)

![Pose intermedia](Evidence/SET-09/rig-frame-12.png)

## Pendiente

Recargar agentes y comprobar servidor/skills en un chat nuevo de Codex y Antigravity. Probar autoarranque tras guardar/reabrir Blender normalmente; no se reinició la escena sin guardar. El PC requiere su preparación local: no se afirma instalación remota. Validación del primer modelo real, deformación humanoide, importación/Avatar/clips y aspecto URP siguen pendientes de una tarea de contenido. No se prometen calidad artística o rigs finales por esta prueba técnica.

Corrección de empaquetado: la excepción amplia de .gitignore para skills permitió incluir 6 cachés .pyc en el primer commit. Se retiraron del seguimiento y se añadieron exclusiones posteriores específicas; permanecen locales. La corrección no cambia scripts ni resultados de prueba.
