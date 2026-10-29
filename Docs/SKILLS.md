# Skills del proyecto

Preparadas el 28 de octubre de 2026 para Unity 6000.5.6f1, URP/Shader Graph 17.5.0, Windows y Coplay MCP 10.3.0. Las guías se versionan en `.agents/skills/`; no añaden paquetes Unity ni código de gameplay. Al clonar llegan a ambos equipos sin instalar una colección global distinta.

## Selección

| Skill | Uso |
| --- | --- |
| gamedev-architecture | Carpetas por funcionalidad, C#, responsabilidades y preparación de autoridad con Fusion 2 |
| gamedev-game-feel | Cámara, movimiento, animación y feedback audiovisual |
| gamedev-visual-review | Dirección visual, HUD, estados y revisión del resultado renderizado |
| ui | Seleccionar la guía del framework existente |
| ui-ugui | Canvas, RectTransform y prefabs UI |
| ui-uitk | UXML, USS y UI Toolkit |
| ui-imgui | Mantener herramientas de editor IMGUI existentes |
| urp-postprocessing | Volumes, cámara y postprocesado URP |
| shader-graph-create-custom-node | Nodos HLSL reflejados; requiere Shader Graph >=17.5.0 |
| validate-urp-render-graph-renderer-feature | Revisar features de render y Render Graph en Unity 6 |

La presencia de guías alternativas de UI no decide usar dos frameworks. No se introduce renderizado personalizado hasta necesitarlo. Audio perceptivo se cubre en game feel; mezcladores, optimización específica, assets y networking se amplían al existir una tarea y SDK concretos. No hay una garantía de calidad por tener skills instaladas.

## Procedencia y adaptación

Siete skills proceden de [Unity Technologies, unity-agent-plugin](https://github.com/Unity-Technologies/unity-agent-plugin/tree/3831ddbf8d2f4b7c58d2f53474cfe99b812c77c6/skills), commit `3831ddbf8d2f4b7c58d2f53474cfe99b812c77c6`. Se instalaron mediante el helper de skill-installer a nivel de repositorio. Licencia del proveedor conservada en [.agents/UNITY_LICENSE.md](../.agents/UNITY_LICENSE.md), Unity Companion License para proyectos dependientes de Unity.

Modificaciones locales: encabezado de integración con AGENTS y Coplay; prerrequisitos de paquetes trasladados del campo no estándar required_packages al cuerpo; preámbulo y notas de ejecución de postprocesado adaptados de Unity CLI a execute_code, sin atribuirle aislamiento; símbolos decorativos retirados de una referencia UITK. Los recursos técnicos de cada skill permanecen junto a su SKILL.md. Las tres skills gamedev son propias, versión inicial 1, creadas con skill-creator. Las instrucciones actuales del autor y AGENTS tienen prioridad.

No instalar unity-cli ni com.unity.pipeline para satisfacer un ejemplo de estas guías. El puente de editor elegido sigue siendo Coplay. Las recetas no autorizan scripts de setup desechables, reconstrucción de UI en runtime, instalaciones adicionales o cambios fuera de la tarea.

## Alternativas revisadas

- Besty0728/Unity-Skills, commit `086b1b28624bf4d553d5cd89bbb814c2b37ab4ce`: MIT; incluye servidor REST, herramientas y otro paquete de editor. No se instala porque duplicaría el control ya cubierto por Coplay.
- nlelouche/Unity-SkillForge, commit `1a70cd43ffc49cf0255ca8a1dffba66c3e72900a`: MIT; colección amplia. Sus recetas de C#12/CoreCLR y TDD obligatorio no se adoptan como base sin verificar el compilador y las necesidades de este proyecto. No instalada.
- Plugin oficial completo: incluye monetización, servicios multiplayer de Unity, herramientas 2D y CLI. Se eligió el subconjunto pertinente; la elección de networking del autor es Photon Fusion 2.

## Carga y comprobación

[Codex](https://learn.chatgpt.com/docs/customization/overview) y [Antigravity App](https://antigravity.google/docs/skills) documentan skills de workspace en `.agents/skills/<nombre>/SKILL.md`. No confundir la App 2.28 con rutas antiguas de otras superficies del producto. No duplicar el conjunto en directorios globales por defecto.

En un chat nuevo, con la raíz del repositorio abierta, comprobar que el catálogo enumera las diez skills. Pedir una revisión sin cambios usando gamedev-architecture o gamedev-visual-review y confirmar qué archivo leyó. Si solo puede abrir el archivo por ruta, registrar lectura manual y dejar pendiente descubrimiento automático. En Codex las nuevas skills estarán disponibles para una siguiente sesión/turno que recargue su catálogo; este chat previo no demuestra esa recarga.

El autocompletado del chat de proyecto de Antigravity en PC mostró las diez por nombre y descripción. Tras recargar en PC, Codex también expuso las diez y leyó gamedev-architecture. En la preparación de laptop, el agente de Antigravity descubrió automáticamente las diez skills de workspace en su catálogo de sesión, leyó explícitamente los diez archivos `.agents/skills/*/SKILL.md` y ejecutó `quick_validate.py` sobre las diez con resultado válido. Esto valida formato, descubrimiento e integración estática en ambos equipos y clientes (SET-05 completado), no la calidad de una implementación futura. Ver evidencia en Tests/SET-05.md.

## Actualizar

Revisar el diff del proveedor contra el commit fijado, aplicar solo cambios pertinentes, conservar licencia y adaptaciones, repetir validación y registrar el nuevo pin. No ejecutar un instalador global ni git pull sobre las copias versionadas: no son repositorios anidados.
