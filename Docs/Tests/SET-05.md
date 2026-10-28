# SET-05 - Skills compartidas

Fecha: 2026-10-28. Alcance: preparación en PC y versionado para ambos equipos.

Se revisaron el plugin de Unity Technologies y las alternativas Besty0728/Unity-Skills y nlelouche/Unity-SkillForge. Selección, commits de origen, licencia y adaptaciones en SKILLS.md. Se instalaron siete skills oficiales adaptadas y se escribieron tres del proyecto. No se instalaron otros puentes, servicios multiplayer ni paquetes de gameplay.

Diez skills pasan quick_validate de skill-creator usando el runtime Python del MCP, que ya incluye PyYAML. El Python de usuario no tenía PyYAML; no se instaló solo para esta validación. Enlaces Markdown locales comprobados, sin destinos faltantes; sin TODO de scaffolding ni emojis en las copias finales. Los prerrequisitos de Shader Graph 17.5 y URP se verificaron contra packages-lock.

Antigravity: en el chat existente del proyecto, el menú de autocompletado / mostró las diez skills nuevas por nombre y descripción. Se comprobaron las tres gamedev, shader-graph-create-custom-node, ui, ui-imgui, ui-ugui, ui-uitk, urp-postprocessing y validate-urp-render-graph-renderer-feature. No se envió un mensaje al agente ni se modificó su modelo.

La comprobación estática y el catálogo no prueban activación por el modelo ni calidad visual/jugable. Tras recargar Codex, su catálogo de sesión expuso las diez skills de proyecto y se leyó gamedev-architecture/SKILL.md. Falta comprobar lectura explícita por el agente de Antigravity y repetir en laptop. Por ello SET-05 permanece parcial.

No hay scripts auxiliares ejecutables dentro del conjunto instalado. Los ejemplos HLSL y referencias son recursos técnicos que se usan solo al necesitar la tarea correspondiente.
