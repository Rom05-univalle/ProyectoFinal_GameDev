# ProyectoFinal_GameDev

Proyecto académico de acción cooperativa 3D para Windows en Unity 6. Título provisional: **Línea de Ruptura**. Campaña centrada en avanzar por mapas, checkpoints y puntos de aguante, con perks persistentes y extracciones ocasionales; referencia principal de cámara y jugabilidad: World War Z, sin fijar ambientación.

Estado al 2026-11-13. «Abrir paso» es el primer nivel jugable, con menú, preparación, carga, tres tramos, equipo y checkpoints. La validación completa sigue abierta. Consulta [cómo probarlo](Docs/MVP_RESUME.md) y [cómo continuar](Docs/CHAT_HANDOFF.md). Repositorio privado: [Rom05-univalle/ProyectoFinal_GameDev](https://github.com/Rom05-univalle/ProyectoFinal_GameDev).

## Para el docente

- [GDD editable v0.3](Docs/GDD.md): diseño, requisitos y propuestas abiertas.
- [GDD en PDF](output/pdf/GDD_Linea_de_Ruptura.pdf): copia para lectura y presentación.
- [Checklists](Docs/CHECKLISTS.md): hitos y aceptación sin Trello/Miro.

Las cifras de base son propuestas para revisar, no funciones ya implementadas. Entrega confirmada: **1 de diciembre de 2026**; revisiones martes y jueves. Faltan rúbrica y significado de contenido para un día. La entrevista sigue en [BRIEFING](Docs/BRIEFING.md).

## Para empezar o retomar con un agente

1. Abrir esta raíz en Codex o Antigravity.
2. Leer [AGENTS.md](AGENTS.md), [estado actual](Docs/STATE.md) y checklist del hito activo.
3. Consultar las secciones pertinentes del GDD y elegir una tarea concreta.
4. Seguir [el flujo de desarrollo](Docs/WORKFLOW.md): validar, documentar, commit y prueba humana.

Prompt recomendado:

> Lee AGENTS.md y Docs/STATE.md; revisa el hito activo en Docs/CHECKLISTS.md. Comprueba rama y cambios locales. Usa Docs/GDD.md como diseño vigente y distingue propuestas de requisitos confirmados. Continúa únicamente con la tarea que te indique; valida y documenta antes del commit, y deja pasos de prueba humana.

## Abrir Unity y preparar ambos equipos

Seguir [SETUP.md](Docs/SETUP.md). Abrir el proyecto **Universal 3D (URP)** existente en `Game/`. Abrir `Game/` en Unity y la raíz en los agentes. No crear otro Git dentro del proyecto Unity.

Proyecto confirmado: Unity 6000.5.6f1 con URP 17.5.0. Versión comprobada también en laptop. No crear otro proyecto: abrir el existente en `Game/`.

## Mapa documental

| Documento | Uso |
| --- | --- |
| [STATE](Docs/STATE.md) | Continuación y estado real |
| [GDD](Docs/GDD.md) | Diseño canónico |
| [BRIEFING](Docs/BRIEFING.md) | Respuestas y preguntas pendientes |
| [ROADMAP](Docs/ROADMAP.md) | Calendario y objetivos de revisión |
| [CHECKLISTS](Docs/CHECKLISTS.md) | Tareas por hitos |
| [SETUP](Docs/SETUP.md) | Instalación, Unity y nuevos chats |
| [TOOLS](Docs/TOOLS.md) | Versiones y comprobaciones por equipo |
| [MCP_SETUP](Docs/MCP_SETUP.md) | Configuración comprobada de Coplay para Codex/Antigravity |
| [WORKFLOW](Docs/WORKFLOW.md) | Validación, commits y transferencia |
| [DECISIONS](Docs/DECISIONS.md) | Decisiones aceptadas y motivos |
| [IDEAS](Docs/IDEAS.md) | Alternativas fuera del alcance activo |
| [ASSETS](Docs/ASSETS.md) | Procedencia y licencias de recursos |

Obsidian puede abrir `Docs/` como vault. Los Markdown viajan por Git junto con el código; los chats completos son referencias complementarias.

## Exportar el GDD

Herramienta permanente, ajena al runtime Unity:

```powershell
python -m pip install -r Tools/requirements-docs.txt
python Tools/export_gdd.py
```

La fuente es `Docs/GDD.md`. Tras un cambio de diseño, regenerar y revisar el PDF antes de publicar la documentación.

Preparación de agentes: [skills compartidas](Docs/SKILLS.md) y [continuación en laptop](Docs/LAPTOP_HANDOFF.md).

Antes de H1: [paquetes y pendientes priorizados](Docs/PREDEVELOPMENT.md). Los agentes seleccionan las skills por tarea sin invocación manual (AGENTS, regla 13).

Producción/adaptación de modelos y animaciones cuando hagan falta: [Blender y rigs](Docs/BLENDER_SETUP.md), con MCP, Rigify y skills compartidas.

Flujo de modelos asistido por IA: [Tripo, Meshy y Hunyuan3D](Docs/GENERATIVE_ASSETS.md). Blender se utiliza siempre con sus skills y el puente configurado o el modo background revisado.
