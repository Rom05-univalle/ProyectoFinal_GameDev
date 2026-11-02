# OBS-01 - Instalación de Obsidian y configuración de exclusión local

Fecha: 2026-11-02. Equipo: laptop. Agente: Antigravity (con instalación y apertura ejecutadas por el autor). Estado: validado en laptop.

## Evidencia comprobada

- Instalación verificada en laptop: `C:\Program Files\Obsidian\Obsidian.exe`, `ProductVersion: 1.14.5.0` (`FileVersion: 1.14.5`), proceso en ejecución comprobado.
- El autor abrió la carpeta del repositorio como vault (`Open folder as vault`), conservando la documentación única en `Docs/`, `README.md` y `AGENTS.md` sin duplicar archivos Markdown.
- Obsidian generó localmente `.obsidian/` con `app.json`, `appearance.json`, `core-plugins.json` y `workspace.json`. Al abrir `AGENTS.md` desde Obsidian se detectó únicamente una diferencia de caché `stat`/finales de línea sin cambio de contenido, normalizada con `git checkout -- AGENTS.md`.
- Se actualizó `.gitignore` de reglas parciales (`workspace.json`, `workspaces.json`, `cache/`) a `**/.obsidian/` completo para excluir preferencias personales de interfaz, plugins locales y estado de sesión en cualquier equipo o carpeta abierta (`raíz` o `Docs/`), manteniendo `git status` limpio para el trabajo entre agentes.

## Nota operativa para el autor

- Al abrir la raíz completa del repositorio como vault se ven juntos `AGENTS.md`, `README.md` y `Docs/`, pero Obsidian también puede indexar archivos Markdown de paquetes terceros dentro de `Game/`. Para evitar ruido en el grafo o buscador de Obsidian, conviene añadir `Game/` en `Settings > Files and links > Excluded files` dentro de Obsidian, o abrir directamente `Docs/` como vault si solo se desea navegar la carpeta documental.
