# Skills del proyecto

Preparadas el 28 de octubre de 2026 para Unity 6000.5.6f1, URP/Shader Graph 17.5.0, Windows y Coplay MCP 10.3.0. Las guías se versionan en `.agents/skills/`; no añaden paquetes Unity ni código de gameplay. Al clonar llegan a ambos equipos sin instalar una colección global distinta.

## Selección actual: 29 skills (2026-11-02)

Caveman se añade a las 28 guías Unity/Blender. Copia compartida en `.agents/skills/caveman/SKILL.md`, procedente de la versión local revisada de https://github.com/JuliusBrussee/caveman; licencia Apache-2.0 conservada en LICENSE.upstream. Uso obligatorio por defecto en comunicación según AGENTS regla 15, sin sacrificar claridad ni pruebas. La presencia de archivos no demuestra descubrimiento dinámico en cada cliente; OpenCode ya enumeró las 29 y cargó Caveman el 2026-11-02 (Tests/OPENCODE-01.md); comprobar lo mismo al iniciar una sesión nueva en Codex y Antigravity.

| Skill | Uso |
| --- | --- |
| unity-developer | Base general C#, ciclo de vida, assets, rendimiento y buenas prácticas; comunitaria adaptada |
| unity-animator | Controllers, parámetros, estados, capas, clips y validación de animaciones; comunitaria adaptada |
| unity-timeline | Cinemáticas breves, pistas, bindings y retorno al gameplay; comunitaria adaptada |
| unity-cinemachine | Encuadre, seguimiento, blends y cámaras de secuencias; comunitaria adaptada; paquete 3.1.7 instalado, cámara propia pendiente |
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

- Besty0728/Unity-Skills, commit `086b1b28624bf4d553d5cd89bbb814c2b37ab4ce`: MIT; incluye servidor REST, herramientas y otro paquete de editor. No se instala su servidor porque duplicaría Coplay; la revisión del 29 de octubre incorpora solo tres guías adaptadas, según el apartado de ampliación.
- nlelouche/Unity-SkillForge, commit `1a70cd43ffc49cf0255ca8a1dffba66c3e72900a`: MIT; colección amplia. Sus recetas de C#12/CoreCLR y TDD obligatorio no se adoptan como base sin verificar el compilador y las necesidades de este proyecto. No instalada.
- Plugin oficial completo: incluye monetización, servicios multiplayer de Unity, herramientas 2D y CLI. Se eligió el subconjunto pertinente; la elección de networking del autor es Photon Fusion 2.

## Carga y comprobación

[Codex](https://learn.chatgpt.com/docs/customization/overview) y [Antigravity App](https://antigravity.google/docs/skills) documentan skills de workspace en `.agents/skills/<nombre>/SKILL.md`. No confundir la App 2.28 con rutas antiguas de otras superficies del producto. No duplicar el conjunto en directorios globales por defecto.

En un chat nuevo, con la raíz del repositorio abierta, comprobar que el catálogo enumera las catorce skills. Pedir una revisión sin cambios usando gamedev-architecture o gamedev-visual-review y confirmar qué archivo leyó. Si solo puede abrir el archivo por ruta, registrar lectura manual y dejar pendiente descubrimiento automático. En Codex las nuevas skills estarán disponibles para una siguiente sesión/turno que recargue su catálogo; este chat previo no demuestra esa recarga.

El autocompletado del chat de proyecto de Antigravity en PC mostró las diez por nombre y descripción. Tras recargar en PC, Codex también expuso las diez y leyó gamedev-architecture. En la preparación de laptop, el agente de Antigravity descubrió automáticamente las diez skills de workspace en su catálogo de sesión, leyó explícitamente los diez archivos `.agents/skills/*/SKILL.md` y ejecutó `quick_validate.py` sobre las diez con resultado válido. Esto valida formato, descubrimiento e integración estática en ambos equipos y clientes (SET-05 completado), no la calidad de una implementación futura. Ver evidencia en Tests/SET-05.md.

## Actualizar

Revisar el diff del proveedor contra el commit fijado, aplicar solo cambios pertinentes, conservar licencia y adaptaciones, repetir validación y registrar el nuevo pin. No ejecutar un instalador global ni git pull sobre las copias versionadas: no son repositorios anidados.

## Ampliación revisada el 2026-10-29

Por solicitud del autor se añaden cuatro guías externas, conservando las diez anteriores como complemento. Total actual: siete oficiales Unity adaptadas, cuatro comunitarias adaptadas y tres propias. Las propias mantienen límites específicos del proyecto; su presencia no reemplaza la especialización general.

- `unity-developer`: [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills/tree/753c5f7bb64650b7d3ac0ab84d9b24892d7aed8b/skills/unity-developer), commit `753c5f7bb64650b7d3ac0ab84d9b24892d7aed8b`, MIT. Instalada con skill-installer y adaptada con preámbulo del proyecto; metadatos no estándar trasladados a metadata. Catálogo general conservado como referencia subordinada, no como permiso para instalar sistemas. Licencia dentro de la carpeta.
- `unity-animator`, `unity-timeline` y `unity-cinemachine`: derivadas de los módulos animator, timeline y cinemachine de [Besty0728/Unity-Skills](https://github.com/Besty0728/Unity-Skills/tree/af92763137c5c85674e97474ca32e2a70bcf7a14/SkillsForUnity/unity-skills~/skills), commit `af92763137c5c85674e97474ca32e2a70bcf7a14`, MIT, licencia en cada carpeta. Se descargaron los tres módulos para revisión mediante skill-installer a un directorio local ignorado. Los SKILL.md versionados son adaptaciones sustanciales: se retiraron el contrato REST, las herramientas unity_skills, sus tablas de parámetros y modos de autorización ajenos. Se conservan sus ámbitos Animator/Timeline/Cinemachine y se añaden instrucciones de persistencia, versiones, validación y uso por Coplay. No son copias idénticas ni guías oficiales.

No se instaló el servidor de Besty ni ningún paquete de Unity. Timeline 1.8.12 ya figura en manifest; Cinemachine no figura en manifest/packages-lock. La skill de cámara queda disponible para evaluación, pero no demuestra instalación ni cámara implementada. La guía de SkillForge fue descartada para este uso: ejemplos de Cinemachine antiguos y boilerplate TDD pendiente requerirían corrección adicional. Las guías web de animación no se confundieron con animación de personajes Unity.

Para desarrollo: unity-developer aporta la base, gamedev-architecture aplica las fronteras del proyecto. Para personajes: unity-animator más gamedev-game-feel. Para escenas narrativas: unity-timeline y, si se autoriza e instala el paquete, unity-cinemachine. gamedev-visual-review mantiene la revisión del resultado visible. No se añadió una colección completa ni se sustituyó una guía útil solo por ser propia.

Las cuatro nuevas guías tienen lectura, validación estática local y descubrimiento confirmado en los catálogos de Codex y Antigravity (SET-08 completado). Las comprobaciones anteriores de diez skills siguen siendo históricas. En ambos clientes `unity-developer` resuelve a `.agents/skills/unity-developer/SKILL.md`, que es la referencia del proyecto frente a cualquier copia global.

## Selección automática por tarea

AGENTS, regla 13, exige que los agentes elijan y lean las skills útiles sin esperar una invocación manual. La barra es una opción del usuario, no un requisito. Tanto Codex como Antigravity ya enumeran en sus catálogos de sesión las 28 skills compartidas del repositorio y leyeron las cuatro guías Unity nuevas desde `.agents/skills/` (SET-08 completado). No se confunde selección por criterio con cargar todas las guías.

## Blender incorporado (SET-09)

Catorce guías comunitarias Blender adicionales están versionadas, con recursos y licencia MIT, desde EL4CTEO/blender-skills commit 71d031dab8bc6729504d11a78cbe91945401045f. Inventario completo, adaptación, configuración y criterios en [BLENDER_SETUP.md](BLENDER_SETUP.md). La tabla anterior describe las catorce Unity; el total actual es 28. Todas pasan validación estática local y su descubrimiento automático está confirmado en los catálogos de Codex y Antigravity (2026-11-02). No se instalaron todas las 22 upstream ni otro puente Unity. Para tareas Blender elegir blender-core y guía específica por criterio.

## Obligatoriedad en Blender

AGENTS regla 14: usar siempre blender-core y las skills específicas antes de cualquier operación Blender, incluido MCP/bpy/background. El flujo con IA 3D requiere limpieza, rig/animación, QA y exportación con esas guías; ver GENERATIVE_ASSETS.md.
