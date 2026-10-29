---
name: unity-timeline
description: Crea y revisa cinemáticas y secuencias Unity Timeline con pistas, clips, bindings y PlayableDirector. Usar para escenas narrativas breves y retorno al gameplay.
---

## Integración del proyecto

Adaptación local de Besty0728/Unity-Skills, MIT, commit af92763137c5c85674e97474ca32e2a70bcf7a14. Véase LICENSE en esta carpeta y Docs/SKILLS.md. Se conserva el ámbito del módulo original, sustituyendo su API REST por el puente Coplay elegido; no es una skill oficial de Unity ni una copia sin cambios.

Leer AGENTS.md, el ID autorizado y los requisitos del GDD. Unity abre Game/; verificar Game/ProjectSettings/ProjectVersion.txt y Game/Packages/packages-lock.json. No instalar servidores, paquetes ni otra colección por una receta. Usar las herramientas unityMCP disponibles tras leer su esquema, o execute_code con API verificada y persistencia explícita de assets. No llamar unity_skills.call_skill ni endpoints /skills del proveedor. Si falta el puente, informar el bloqueo y continuar solo con revisión estática. No crear scripts desechables ni reconstrucciones runtime para suplir edición de assets.

## Trabajo con secuencias

1. Definir propósito narrativo, inicio, final, duración orientativa y si requiere salto. No ampliar una escena breve a un sistema cinematográfico completo.
2. Confirmar Timeline instalado y versión real. Inspeccionar TimelineAsset, PlayableDirector, bindings y objetos existentes. Timeline 1.8.12 está registrado en la base; comprobar que siga siendo cierto.
3. Persistir TimelineAsset y director con referencias de escena/prefab. Elegir pistas de animación, audio, activación, control o señales según el contenido. No usar un script de setup runtime para recrear la secuencia.
4. Ajustar inicio/duración de cada clip, offsets y mezcla. Asignar explícitamente bindings y referencias expuestas del director; no suponer que una pista referencia al actor correcto por nombre.
5. Si se necesitan cámaras Cinemachine, comprobar su paquete y versión antes de integrar pistas y planos. La skill no instala Cinemachine. Para Animator y locomoción usar unity-animator.
6. Definir qué controla entrada, cámara y tiempo durante la escena y restaurarlo al terminar, saltar o interrumpir. Las señales que producen consecuencias deben ser idempotentes; no duplicar recompensas al reevaluar o saltar.
7. En cooperativo definir quién inicia y qué tiempo/estado se replica antes de implementar. La cámara es presentación local; no pausar globalmente la simulación de red por una cinemática local.

## Validación

Las herramientas timeline_* y /skills/schema del proveedor original no se instalan. Consultar herramientas actuales de Coplay; si falta operación de Timeline, usar API UnityEditor/Timeline verificada por reflexión o edición explícita en editor. Probar bindings, primer/último fotograma, audio, transición desde gameplay y retorno, repetición y salto si existe. Distinguir previsualización de prueba en Play Mode/build. Guardar assets y registrar solo pruebas ejecutadas.

Referencia primaria: [Timeline 1.8](https://docs.unity3d.com/Packages/com.unity.timeline@1.8/manual/index.html).
