# ProyectoFinal_GameDev

Proyecto académico de un juego cooperativo 3D para Windows en Unity 6. Concepto provisional: **Zona de Recuperación**, expediciones con recuperación de recursos, reparación bajo presión, extracción y progresión.

Estado: preproducción. Hay GDD, documentación y una plantilla Unity URP en `Game/`, creada por el autor. Todavía no hay gameplay propio implementado. Repositorio privado: [Rom05-univalle/ProyectoFinal_GameDev](https://github.com/Rom05-univalle/ProyectoFinal_GameDev).

## Para el docente

- [GDD editable v0.1](Docs/GDD.md): propuesta completa, requisitos, sistemas, alcance y criterios de revisión.
- [GDD en PDF](output/pdf/GDD_Zona_de_Recuperacion.pdf): copia para lectura y presentación.
- [Checklists](Docs/CHECKLISTS.md): hitos y aceptación sin Trello/Miro.

Las cifras y decisiones de base del GDD son propuestas para revisar, no promesas de funciones ya implementadas. Falta precisar la rúbrica, fecha de entrega y significado de contenido para un día.

## Para empezar o retomar con un agente

1. Abrir esta raíz en Codex o Antigravity.
2. Leer [AGENTS.md](AGENTS.md), [estado actual](Docs/STATE.md) y checklist del hito activo.
3. Consultar las secciones pertinentes del GDD y elegir una tarea concreta.
4. Seguir [el flujo de desarrollo](Docs/WORKFLOW.md): validar, documentar, commit y prueba humana.

Prompt recomendado:

> Lee AGENTS.md y Docs/STATE.md; revisa el hito activo en Docs/CHECKLISTS.md. Comprueba rama y cambios locales. Usa Docs/GDD.md como diseño vigente y distingue propuestas de requisitos confirmados. Continúa únicamente con la tarea que te indique; valida y documenta antes del commit, y deja pasos de prueba humana.

## Crear Unity y preparar ambos equipos

Seguir [SETUP.md](Docs/SETUP.md). Crear con Unity Hub un proyecto **Universal 3D (URP)** dentro de `Game/`. Abrir `Game/` en Unity y la raíz en los agentes. No crear otro Git dentro del proyecto Unity.

Proyecto confirmado: Unity 6000.5.6f1 con URP 17.5.0. Confirmar que la laptop use esa misma versión. No crear otro proyecto: abrir el existente en `Game/`.

## Mapa documental

| Documento | Uso |
| --- | --- |
| [STATE](Docs/STATE.md) | Continuación y estado real |
| [GDD](Docs/GDD.md) | Diseño canónico |
| [CHECKLISTS](Docs/CHECKLISTS.md) | Tareas por hitos |
| [SETUP](Docs/SETUP.md) | Instalación, Unity y nuevos chats |
| [TOOLS](Docs/TOOLS.md) | Versiones y comprobaciones por equipo |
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
