---
name: unity-cinemachine
description: Configura y revisa cámaras Cinemachine, seguimiento, encuadres, blends e integración cinematográfica con Timeline. Usar solo cuando el paquete esté disponible o se esté evaluando.
---

## Integración del proyecto

Adaptación local de Besty0728/Unity-Skills, MIT, commit af92763137c5c85674e97474ca32e2a70bcf7a14. Véase LICENSE en esta carpeta y Docs/SKILLS.md. Se conserva el ámbito del módulo original, sustituyendo su API REST por el puente Coplay elegido; no es una skill oficial de Unity ni una copia sin cambios.

Leer AGENTS.md, el ID autorizado y los requisitos del GDD. Unity abre Game/; verificar Game/ProjectSettings/ProjectVersion.txt y Game/Packages/packages-lock.json. No instalar servidores, paquetes ni otra colección por una receta. Usar las herramientas unityMCP disponibles tras leer su esquema, o execute_code con API verificada y persistencia explícita de assets. No llamar unity_skills.call_skill ni endpoints /skills del proveedor. Si falta el puente, informar el bloqueo y continuar solo con revisión estática. No crear scripts desechables ni reconstrucciones runtime para suplir edición de assets.

## Cámara y cinematografía

1. Revisar packages-lock antes de usar APIs: Cinemachine 2 y 3 no comparten todos los nombres/componentes. No instalar el paquete sin tarea que lo requiera. Cinemachine 3.1.7 está instalado desde SET-10; confirmar que manifest/lock sigan coincidiendo antes de aplicar una API.
2. Inspeccionar cámara de salida, Brain, cámaras de seguimiento, prioridades, targets, cuerpos/aim y extensiones. No añadir otra cámara o AudioListener cuando ya existe la salida adecuada.
3. Para tercera persona configurar objetivo, encuadre, distancia, damping y límites; para el proyecto conservar hombro y acercamiento al apuntar. No trasladar valores de ejemplos como balance aprobado.
4. Verificar body/aim y obstáculos en la versión real: no asumir CinemachineFreeLook o FramingTransposer en Cinemachine 3. Usar manage_camera de Coplay tras consultar su esquema o APIs verificadas; cinemachine_* del proveedor original no son herramientas de este proyecto.
5. Configurar transiciones mediante prioridades/blends y, para secuencias, pistas/planos de Timeline según la versión instalada. Revisar corte inicial/final y devolución del control. Crear assets y referencias persistentes.
6. Impulse, shake, dolly, target groups y managers se usan solo para una necesidad concreta. Mantener reducción de sacudida y no añadir efectos por rutina.
7. La cámara sigue al jugador local; los clientes no deben controlar cámaras ajenas. Revisar colisiones, apuntado próximo a paredes, agachado, salto, esquiva y transporte cuando existan.

## Validación

Comparar Game View antes/después, con resolución objetivo y obstáculos. Probar cambios de objetivo y blends; comprobar que no queda un plano activo tras terminar/interrumpir una secuencia. Medir si aparece vibración; no confundir suavizado con retraso aceptable. Registrar lo probado y dejar aprobación visual/jugable al autor.

Referencia primaria: [Cinemachine 3.1](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/index.html), solo si coincide con el paquete instalado; para otra versión consultar su documentación específica.
