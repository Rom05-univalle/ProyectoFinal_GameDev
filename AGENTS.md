# Instrucciones compartidas del proyecto

## Contexto

Proyecto académico para Windows en Unity 6. Un desarrollador humano dirige el trabajo y prueba el juego; Codex y Antigravity asisten en su desarrollo. Proyecto creado en Game/ con Unity 6000.5.6f1, confirmado por ProjectVersion.txt y comprobado en PC y laptop (Docs/Tests/SET-02.md). No elegir otra versión ni instalar paquetes por suposición.

Al iniciar una sesión, leer `Docs/STATE.md` y el hito activo de `Docs/CHECKLISTS.md`. La fuente de diseño es `Docs/GDD.md`; `Docs/DESIGN.md` es solo su mapa de entrada. Consultar `Docs/WORKFLOW.md` antes de implementar y `Docs/SETUP.md` para preparar otro equipo. Las instrucciones actuales del usuario tienen prioridad; registrar las decisiones nuevas para la próxima sesión.

## Reglas

1. Implementar cambios pequeños y coherentes con el objetivo solicitado. Separar propuestas de decisiones aceptadas. No introducir sistemas adicionales por iniciativa propia.
2. Mantener escenas y prefabs como assets persistentes. No crear scripts desechables de setup, componentes de un solo uso, inicializadores ocultos ni reconstrucciones en runtime para sustituir la edición de escenas. Las herramientas permanentes de editor deben ser reutilizables, explícitas y mantenidas. Esto no prohíbe el spawning que realmente forme parte del juego.
3. Un solo agente puede modificar una instancia de Unity a la vez. No editar simultáneamente las mismas escenas, prefabs, ajustes de proyecto o archivos. El trabajo paralelo requiere tareas separadas y coordinación; estas instrucciones no autorizan por sí mismas lanzar agentes adicionales.
4. Para cambios Unity: esperar importación y compilación, revisar los errores y ejecutar una comprobación breve pertinente. Comprobar dos clientes cuando se cambie un comportamiento de red. No declarar una comprobación aprobada si no se ejecutó.
5. Después de validar una implementación o corrección, revisar el diff y hacer un commit con los archivos de esa tarea. Después viene la prueba jugable del usuario. No incluir cambios ajenos ni afirmar que compilar demuestra que la función funciona. Si no es posible verificar o hacer commit, registrar la causa y el trabajo pendiente.
6. Actualizar la documentación afectada antes del commit: estado, decisiones y pruebas. Indicar cómo comprobar la función, qué se verificó y qué queda para el usuario. Los cambios solo documentales requieren revisión documental, no compilación de Unity.
7. Escribir comentarios puntuales que expliquen motivos, restricciones o decisiones que el código no haga evidentes. Evitar comentarios que repitan cada instrucción, encabezados decorativos y código comentado obsoleto.
8. No añadir logs rutinarios de éxito, creación de escenas u objetos, arranque de sistemas, ni logs por frame. No usar colores, etiquetas rich text, emojis o banners decorativos en mensajes de diagnóstico propios, en Unity o terminal. Mantener errores y advertencias accionables. El diagnóstico temporal debe ser mínimo y retirarse antes de entregar el cambio.
9. Mantener código, reglas y documentación portables entre equipos. No versionar credenciales, rutas absolutas personales, cachés ni configuración secreta del MCP. Preservar los `.meta` de Unity y mover assets mediante el editor cuando corresponda.
10. Un solo repositorio Git en la raíz; proyecto Unity dentro de `Game/`. Los agentes abren preferentemente la raíz y Unity abre `Game/`. No crear un repositorio anidado. Registros de herramientas pueden describir una ruta local detectada, pero las instrucciones ejecutables deben ser portables.
11. Elegir tareas por ID de checklist y consultar los requisitos relacionados del GDD. Sus cifras de base son propuestas por validar, no funcionalidades existentes. No implementar ampliaciones del banco de ideas sin una tarea autorizada. Mantener el GDD y su PDF coherentes al modificar el diseño.
12. No usar emojis en mensajes de chat, documentación propia, código, comentarios, nombres ni logs. Comunicar estados mediante texto claro. Las posibles animaciones de gesto de los personajes se evalúan como contenido de juego; no implican permiso para usar emojis en el trabajo del agente.

13. Seleccionar y usar las skills pertinentes por iniciativa propia según la tarea, sin esperar que el usuario las invoque con barra o por nombre. Consultar Docs/SKILLS.md, leer el SKILL.md elegido antes de aplicarlo y usar solo las guías que aporten al trabajo concreto. Priorizar la copia compartida del repositorio si existe otra global con el mismo nombre. Comunicar brevemente la selección; no cargar todo el catálogo por rutina. Para código Unity usar unity-developer y las guías específicas necesarias; para animación unity-animator, para cinemáticas unity-timeline, para cámaras con el paquete disponible unity-cinemachine, y para UI consultar ui y gamedev-visual-review. Las guías de arquitectura y game feel se aplican cuando afecten la tarea. Si falta una skill o una dependencia, informar la limitación sin simular su uso. Una skill no autoriza instalar paquetes, ampliar alcance ni sustituir AGENTS/GDD o la validación real.

14. Blender se usa obligatoriamente con skills: antes de cualquier operación, leer y aplicar blender-core y las guías específicas pertinentes (modelado, rigging, animación, exportación y QA). Esto incluye MCP y bpy/background. No sustituirlas por comandos improvisados ni esperar invocación manual. Si no están disponibles, resolver su acceso antes de modificar assets. Mantener fuentes editables y verificar el resultado en Blender y Unity según la tarea.

15. Usar Caveman por defecto en la comunicación de todos los agentes: leer `.agents/skills/caveman/SKILL.md` al comenzar y aplicar respuestas breves, directas y en el idioma del usuario, sin invocación manual. Conservar claridad, decisiones, errores, pruebas y pendientes. No abreviar código ni documentación técnica para imitar el estilo. El usuario puede pedir más detalle o desactivarlo. Reducir también lecturas repetidas y salidas de herramientas según Docs/AGENT_EFFICIENCY.md; no omitir validación ni prometer porcentajes de ahorro.

Las skills compartidas están en .agents/skills; consultar Docs/SKILLS.md cuando corresponda a la tarea. Usar Coplay MCP como puente del editor. No instalar Unity CLI/Pipeline ni otro puente para satisfacer ejemplos de una skill. Photon Fusion 2 está confirmado para H1.

## Assets Blender

Para crear/adaptar modelos o animaciones cuando no haya recursos adecuados, consultar Docs/BLENDER_SETUP.md y usar blender-core con las guías específicas por criterio. Blender tiene su propio MCP; Coplay sigue siendo el puente Unity. Un solo agente modifica cada instancia/.blend a la vez. Conservar trabajo abierto y fuentes editables, verificar licencia, geometría, rig/pesos, animación y exportación/importación en Unity; no declarar calidad por un QA numérico. El flujo de producción incluye IA 3D como Tripo, Meshy o Hunyuan3D cuando aporte al asset solicitado, seguida de limpieza, rigging/animación y QA con skills Blender. Revisar cuenta, modalidad/API, coste y licencia antes de generar; no prometer gratuidad ni guardar claves en Git. No consumir créditos de pago sin autorización concreta.

## Diseño y calidad

Priorizar humanoides para personajes y enemigos animados. Mantener una dirección visual coherente, UI legible y feedback de acciones. Una skill técnica no sustituye la revisión visual y jugable. No adoptar una arquitectura, colección de skills ni sistema de red sin revisar compatibilidad con el proyecto real.
