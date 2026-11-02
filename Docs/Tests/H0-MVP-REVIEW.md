# Revisión previa al MVP

Fecha de referencia: 2026-11-02, America/La_Paz. Agente: Codex. Alcance: auditoría y planificación, sin gameplay ni instalaciones.

- Git: árbol limpio al iniciar, main. Tras git fetch origin: HEAD...origin/main = 0/0. Base ffc3eb2.
- Se leyeron estado, checklist, GDD, briefing, workflow, roadmap y registros de herramientas pertinentes. Hay infraestructura y SampleScene; no se encontró contenido propio en Assets/_Project. El MVP no existe por tener paquetes instalados.
- Coplay: lectura mediante SDK Python del protocolo MCP en el endpoint local; recurso mcpforunity://instances enumeró una instancia Game@c9a511863acc5f62 y Unity 6000.5.6f1. No se presentó como herramienta Unity nativa expuesta por el catálogo de este chat.
- execute_code seleccionó la instancia y confirmó Application.dataPath del Game/ de este repositorio, versión 6000.5.6f1, compiling=false, updating=false, playing=false. Escena Assets/Scenes/SampleScene.unity, dirty=false, tres raíces.
- Paquetes consultados desde Unity: Coplay 10.3.0, Timeline 1.8.12, uGUI 2.5.0, Cinemachine 3.1.7, Animation Rigging 1.4.1. Tipos de DOTween y NaughtyAttributes encontrados. No se repitieron sus pruebas de funcionamiento ni la build de SET-11.
- Console: diez entradas devueltas; cinco Exception NoSubscription de Unity AI y el resto mensajes de arranque/conexión de herramientas. No se declaró Console vacía.
- Blender: herramienta nativa get_addon_status disponible e invocada; respondió que no podía conectar a Blender. No se diagnosticó si la causa es aplicación cerrada o addon/servidor; no se hicieron modificaciones ni se consideró prueba aprobada.
- Skills: 28 SKILL.md encontrados en .agents/skills y catálogo de este chat muestra las 28. No se repitió validación estática completa ni descubrimiento en Antigravity.
- Photon: Invoke-WebRequest ejecutado desde esta laptop a https://doc.photonengine.com/fusion/v2/getting-started/sdk-download devolvió HTTP 200. El bloqueo previo de esa página ya no se reprodujo. No demuestra autenticación, descarga del SDK ni acceso al servicio Photon desde clientes Unity.
- Se consultó la ficha oficial de Asset Store: Photon Fusion - Multiplayer SDK, 2.1.3, gratuito, EULA no estándar. Compatibilidad exacta/importación en nuestra versión sigue pendiente. No se adquirió ni aceptó su licencia en esta revisión.
- Obsidian: no encontrado en dos rutas habituales de instalación por usuario ni en las claves Uninstall habituales consultadas. Instalación pendiente, sin descartar una copia portable en otra ubicación. El autor confirmó que se refería a Obsidian y quiere incluir su preparación.
- El autor indicó martes como fecha deseada del MVP: se registra 3 de noviembre de 2026. No facilitó una rúbrica específica adicional. El calendario previo no es evidencia de hitos cumplidos.

Revisión documental: distinguir propuestas de MVP frente a requisitos confirmados y no alterar GDD/PDF por recomendaciones aún abiertas. No se repitió compilación/build para cambios documentales.

Se comprobó el borrador de dependencias de PRE_MVP_REVIEW.md: 12 bloques y 25 referencias, todas a bloques anteriores existentes. No valida todavía una checklist granular de implementación. Enlaces locales de los nuevos documentos y STATE comprobados; git diff --check sin errores. Revisión propia, sin agentes adicionales ni revisión independiente.
