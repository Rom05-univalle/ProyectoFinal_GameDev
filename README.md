# ProyectoFinal_GameDev

Proyecto académico de acción cooperativa 3D para Windows en Unity 6. Título provisional: **Línea de Ruptura**. Campaña centrada en avanzar por mapas, checkpoints y puntos de aguante, con perks persistentes y extracciones ocasionales. La referencia principal de cámara y jugabilidad es World War Z. La campaña encadena los capítulos jugables **01 Abrir paso** (complejo industrial), **02 Avenida cortada** (ciudad), **03 Línea subterránea** (metro y tren de evacuación) y **04 Viaducto roto** (viaducto colapsado, torre de 2 plantas y puente basculante hacia la esclusa del Laboratorio).

Estado al 2026-12-02. Los cuatro primeros niveles (`Mission01`, `Mission02`, `Mission03` y `Mission04`) son jugables en campaña individual y cooperativa (1–4 jugadores con continuación directa entre capítulos sin salir de sala). Los cuatro operadores (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) cuentan con escultura/botas PBR `2048 × 2048`, rig `+Z` y árboles completos de 4 niveles. Se integraron mejoras cooperativas (`COOP-FEEDBACK-01/02`: placas compactas, desangrado `60 s` + espectador, curación a aliados `F`/`H`, respiro post-aguante `14 s`, recarga automática), estabilización física en escaleras/pendientes (`MISSION03-03`) y blindaje global anti-pantalla negra en cámara Opción A (`CAMERA-WALL-GUARD-01`). Siguen abiertas las pruebas humanas completas, validación cooperativa en `2+` clientes sobre Photon Cloud, la decisión sobre `Mission05` (interior del Laboratorio) y la build Windows actualizada. [Prueba Nivel 4](Docs/Tests/MISSION04-01.md) · [Cómo probar](Docs/MVP_RESUME.md) · [Cómo continuar](Docs/CHAT_HANDOFF.md). Repositorio privado [Rom05-univalle/ProyectoFinal_GameDev](https://github.com/Rom05-univalle/ProyectoFinal_GameDev).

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

Para retomar el diseño de clases desde otra IA, copiar el [mensaje para un chat nuevo](Docs/CHAT_HANDOFF.md#mensaje-para-un-chat-nuevo).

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
| [CAMPAIGN-ENV-01](Docs/Tasks/CAMPAIGN-ENV-01.md) | Plan maestro de entornos y capítulos 1–3 |
| [MISSION04-PLAN](Docs/Tasks/MISSION04-PLAN.md) | Borrador de arranque y decisiones para Nivel 4 |
| [CLASS-PROGRESSION-01](Docs/Tasks/CLASS-PROGRESSION-01.md) | Estado del elenco, monedas y habilidades |
| [CHARACTER_PIPELINE](Docs/CHARACTER_PIPELINE.md) | Estándar de escultura, botas, PBR, rig `+Z`, sockets y Play Mode |
| [PRODUCTION_REVIEW](Docs/PRODUCTION_REVIEW.md) | Lecciones de producción, agarres, entorno, cámara y audio |
| [CINEMATICS](Docs/CINEMATICS.md) | Guía y registro de cinemáticas de campaña |
| [SETUP](Docs/SETUP.md) | Instalación, Unity y nuevos chats |
| [TOOLS](Docs/TOOLS.md) | Versiones y comprobaciones por equipo |
| [MCP_SETUP](Docs/MCP_SETUP.md) | Configuración comprobada de Coplay para Codex/Antigravity |
| [WORKFLOW](Docs/WORKFLOW.md) | Validación, commits y transferencia |
| [DECISIONS](Docs/DECISIONS.md) | Decisiones aceptadas y motivos |
| [IDEAS](Docs/IDEAS.md) | Alternativas fuera del alcance activo |
| [ASSETS](Docs/ASSETS.md) | Procedencia y licencias de recursos |

En Obsidian, abrir la raíz del repositorio como vault y empezar por este índice o por [estado actual](Docs/STATE.md). Las notas compartidas son los mismos Markdown de Git. [Configuración del vault](Docs/WORKFLOW.md).

## Exportar el GDD

Herramienta permanente, ajena al runtime Unity:

```powershell
python -m pip install -r Tools/requirements-docs.txt
python Tools/export_gdd.py
```

La fuente es `Docs/GDD.md`. Tras un cambio de diseño, regenerar y revisar el PDF antes de publicar la documentación.

Preparación de agentes: [skills compartidas](Docs/SKILLS.md) y [continuación en laptop](Docs/LAPTOP_HANDOFF.md).

La [preparación anterior a H1](Docs/PREDEVELOPMENT.md) queda como referencia histórica. Los agentes seleccionan las skills por tarea sin invocación manual (AGENTS, regla 13).

Producción/adaptación de modelos y animaciones cuando hagan falta: [Blender y rigs](Docs/BLENDER_SETUP.md), con MCP, Rigify y skills compartidas.

Flujo de modelos asistido por IA: [Tripo, Meshy y Hunyuan3D](Docs/GENERATIVE_ASSETS.md). Blender se utiliza siempre con sus skills y el puente configurado o el modo background revisado.
