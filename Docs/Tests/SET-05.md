# SET-05 - Skills compartidas

Fecha: 2026-10-28. Alcance: preparación en PC, versionado en repositorio y verificación en PC y laptop. Estado: validado.

Se revisaron el plugin de Unity Technologies y las alternativas Besty0728/Unity-Skills y nlelouche/Unity-SkillForge. Selección, commits de origen, licencia y adaptaciones en SKILLS.md. Se instalaron siete skills oficiales adaptadas y se escribieron tres del proyecto. No se instalaron otros puentes, servicios multiplayer ni paquetes de gameplay.

Diez skills pasan `quick_validate` de `skill-creator` tanto en PC como en laptop usando el runtime Python del servidor MCP (`mcpforunityserver`), que incluye PyYAML. Enlaces Markdown locales comprobados, sin destinos faltantes; sin TODO de scaffolding ni emojis en las copias finales. Los prerrequisitos de Shader Graph 17.5 y URP se verificaron contra `packages-lock.json`.

En PC:
- Antigravity: en el chat del proyecto, el menú de autocompletado `/` mostró las diez skills por nombre y descripción (`gamedev-architecture`, `gamedev-game-feel`, `gamedev-visual-review`, `shader-graph-create-custom-node`, `ui`, `ui-imgui`, `ui-ugui`, `ui-uitk`, `urp-postprocessing` y `validate-urp-render-graph-renderer-feature`).
- Codex: tras recargar, su catálogo de sesión expuso las diez skills de proyecto y leyó explícitamente `gamedev-architecture/SKILL.md`.

En laptop (Antigravity 2.28.1, 2026-10-28):
- El catálogo del sistema de Antigravity descubrió automáticamente las diez skills del workspace en `.agents/skills/<nombre>/SKILL.md` sin descargar otra colección ni duplicarlas en directorios globales.
- El agente de Antigravity leyó explícitamente los diez archivos `SKILL.md` (`gamedev-architecture`, `gamedev-game-feel`, `gamedev-visual-review`, `ui`, `ui-ugui`, `ui-uitk`, `ui-imgui`, `urp-postprocessing`, `shader-graph-create-custom-node`, `validate-urp-render-graph-renderer-feature`) y verificó su coherencia con `AGENTS.md` y `Docs/SKILLS.md`.
- Se ejecutó `quick_validate.py` sobre las diez carpetas en `.agents/skills` desde la laptop: las diez devolvieron `Skill is valid!`.

La comprobación estática, el descubrimiento en catálogo y la lectura explícita en ambos clientes y equipos completan `SET-05`; la calidad visual y jugable de futuras tareas seguirá requiriendo validación humana. No hay scripts auxiliares ejecutables dentro del conjunto instalado; los ejemplos HLSL y referencias son recursos técnicos que se usan solo al necesitar la tarea correspondiente.
