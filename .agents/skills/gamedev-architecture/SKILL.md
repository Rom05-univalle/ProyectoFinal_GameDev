---
name: gamedev-architecture
description: Organiza C#, carpetas y responsabilidades en Game. Usar al crear módulos o revisar arquitectura y fronteras de simulación, presentación y red.
---

Consulta AGENTS.md, el ID de checklist y los requisitos del GDD antes de diseñar.

## Carpetas y responsabilidades

El proyecto Unity está en Game/. Inspecciona lo existente antes de crear carpetas. Para contenido propio nuevo usa Assets/_Project/<Funcionalidad>/, con Scripts, Prefabs, Scenes, UI, Art, Audio o Data solo si contienen assets reales. Core contiene únicamente elementos compartidos con consumidores reales. Conserva contenido externo en la carpeta de su proveedor. Mueve assets con el editor y preserva .meta.

Separa entrada, simulación y presentación. La UI expresa intención y refleja estado; no decide recompensas ni autoridad. Usa referencias serializadas persistentes, ScriptableObjects para configuración compartida y clases C# simples donde no haga falta ciclo de vida Unity. No impongas DI, service locator, ECS, repositorios genéricos ni máquinas de estados sin una necesidad concreta. Introduce asmdef al existir una frontera útil y evita ciclos. Aísla UnityEditor del player.

Comprueba el lenguaje admitido por el compilador real: Unity 6 no implica por sí solo CoreCLR ni cualquier versión moderna de C#.

## Preparación multiplayer

Photon Fusion 2 es la elección confirmada; SDK y topología se resuelven en H1. No sustituirlo por NGO ni instalar UGS por una receta externa. Antes de implementar identifica input, autoridad, estado replicado y efectos locales. Verifica APIs contra la versión instalada. No sincronices todos los Transform o efectos por defecto.

Entrega una tarea pequeña con validación de WORKFLOW.md. Escenas y prefabs deben quedar como assets, sin constructores runtime ni setup desechable para suplir su edición. Distingue propuesta de decisión aceptada.
