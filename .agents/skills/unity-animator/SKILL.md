---
name: unity-animator
description: Edita y revisa Animator Controllers, parámetros, estados, transiciones, capas y clips de personajes Unity. Usar para locomoción y acciones animadas; no para secuencias Timeline.
---

## Integración del proyecto

Adaptación local de Besty0728/Unity-Skills, MIT, commit af92763137c5c85674e97474ca32e2a70bcf7a14. Véase LICENSE en esta carpeta y Docs/SKILLS.md. Se conserva el ámbito del módulo original, sustituyendo su API REST por el puente Coplay elegido; no es una skill oficial de Unity ni una copia sin cambios.

Leer AGENTS.md, el ID autorizado y los requisitos del GDD. Unity abre Game/; verificar Game/ProjectSettings/ProjectVersion.txt y Game/Packages/packages-lock.json. No instalar servidores, paquetes ni otra colección por una receta. Usar las herramientas unityMCP disponibles tras leer su esquema, o execute_code con API verificada y persistencia explícita de assets. No llamar unity_skills.call_skill ni endpoints /skills del proveedor. Si falta el puente, informar el bloqueo y continuar solo con revisión estática. No crear scripts desechables ni reconstrucciones runtime para suplir edición de assets.

## Trabajo con Animator

1. Inspeccionar rig, Avatar humanoide, clips/importación, controller asignado y Animator del prefab antes de modificar. Comprobar que los clips existen y que el Avatar es válido.
2. Identificar parámetros float/int/bool/trigger, capas y estados existentes. Reutilizar convenciones y referencias; no duplicar un controller ya asignado.
3. Crear o modificar controllers persistentes, estados, parámetros y transiciones mediante herramientas compatibles. Los comandos animator_* del proveedor original no existen por ese nombre en Coplay: consultar manage_animation y sus acciones reales, sin trasladar argumentos por suposición.
4. Asignar clips a estados y el controller al Animator. Usar capas y máscaras cuando una acción de torso deba convivir con locomoción. Verificar duración, exit time, condiciones y transiciones interrumpibles, evitando bucles o saltos involuntarios.
5. Conducir parámetros desde el estado de movimiento/acción. Elegir una sola fuente de desplazamiento: root motion o controlador autoritativo. En Fusion, no tratar Animator como autoridad de daño o de movimiento por defecto.
6. Probar idle, inicio/freno, giros, caminar/correr, apuntado y acciones afectadas; comprobar retorno al control, deslizamiento de pies y reinicio de triggers. La previsualización en editor no prueba comportamiento runtime.

## Entrega

Guardar controller/prefab/clips realmente modificados, preservar GUID y .meta, esperar compilación y leer Console. Registrar pruebas Play Mode realizadas; probar dos clientes si cambia comportamiento de red. No declarar fluidez solo por crear estados. La creación de clips y el retargeting requieren su flujo de importación/edición, no una herramienta inventada animator_create_clip.

Referencias primarias: [Animator Controllers](https://docs.unity3d.com/6000.0/Documentation/Manual/AnimatorControllers.html), [humanoides](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html). Verificar las APIs contra la versión instalada.
