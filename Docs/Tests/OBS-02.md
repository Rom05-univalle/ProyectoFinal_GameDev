# OBS-02 - Exclusiones de Obsidian con vault en la raíz

Fecha: 2026-11-02. Equipo: laptop. Agente: Codex. Estado: configuración aplicada y comprobada.

El autor confirmó que instaló Obsidian (no Node.js) y pidió configurar las exclusiones conservando todo el repositorio como vault. La instalación y apertura ya están registradas por Antigravity en OBS-01.md; esta tarea solo añade las preferencias siguientes.

## Cambios realizados

Desde la ventana Settings de ProyectoFinal_GameDev en Obsidian 1.14.5, Files and links > Advanced > Excluded files, se añadieron:

- Ruta: `Game/Library`.
- Expresión regular: `/^(Game/(Temp|Logs|Builds|obj|UserSettings)|LocalConfig|tmp)(/|$)/`.

Se excluyen así cachés, temporales, logs, builds, configuración de usuario y archivos locales de herramientas de la búsqueda/grafo y otras vistas cubiertas por la opción nativa. Las carpetas siguen existiendo y pueden seguir visibles en el explorador; no se borraron ni se trasladaron. No se promete que la opción impida toda indexación inicial o reduzca el tiempo de arranque. Docs/, README.md y AGENTS.md permanecen disponibles. No se instaló ningún plugin comunitario de Obsidian.

## Comprobaciones

1. Ventana de vault identificada como README - ProyectoFinal_GameDev - Obsidian 1.14.5; ventana Settings correspondiente seleccionada mediante control de aplicaciones.
2. Antes de configurar: Excluded files mostraba No exclusions added.
3. Después de guardar: ambas reglas aparecen en Settings y la segunda está reconocida como REGEX. [Captura de configuración](Evidence/OBS-02/excluded-folders.png).
4. Tras cerrar Settings se consultó únicamente userIgnoreFilters del app.json local: ambas reglas persistidas. Ese archivo permanece ignorado por Git; no se versionaron preferencias personales.
5. Prueba del patrón con siete rutas representativas: todas coinciden; cuatro rutas documentales (GDD, checklist, AGENTS y README) no coinciden. Es validación del patrón, no una prueba de cada vista interna de Obsidian. No se hicieron búsquedas de contenido privado.
6. Se preservaron las actualizaciones concurrentes de Antigravity, publicadas en 5bdb856, sin sobrescribir sus pruebas ni la regla .gitignore existente.

Para ajustar o deshacer: abrir Settings > Files and links > Excluded files y quitar la regla deseada. Para otro equipo, repetir las reglas sobre el vault raíz; no copiar el workspace personal. Con Docs/ como vault, estas rutas no serían aplicables porque el contenido Unity queda fuera de ese vault.

Actualización 2026-11-22: en el vault local (`.obsidian/app.json`, excluido de Git) se amplió el filtro regex a `/^(Game|LocalConfig|tmp|ArtSource|Tools|\.agents|output)(/|$)/` y se limpiaron los archivos recientes obsoletos de `.obsidian/workspace.json` para evitar ruido en el grafo y la búsqueda por archivos `.md` de skills, paquetes Unity y recursos binarios.

Auditoría documental del 2026-11-22. Se confirmó que el vault registrado y abierto es la raíz del repositorio. Las diez rutas recientes existen. El filtro local excluye los siete directorios técnicos esperados y conserva README, AGENTS, GDD, STATE y las pruebas. La documentación de instalación y flujo apunta al mismo vault. La comprobación leyó la configuración local y no cambió las preferencias.

La configuración inicial de Obsidian solo afectó las preferencias del vault. Referencia del comportamiento nativo: https://obsidian.md/help/settings .
