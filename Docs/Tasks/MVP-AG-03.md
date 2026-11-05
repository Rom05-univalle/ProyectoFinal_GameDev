# MVP-AG-03 - Continuación delegada

Modelo recomendado: Antigravity Gemini 3.8 Flash High. No cambiar modelo sin indicación del autor. Codex entrega Unity fuera de Play; tomar control solo cuando no haya otro agente operándolo. El ejecutable antiguo puede estar abierto para la prueba humana: no cerrarlo ni confundirlo con el editor.

Lee AGENTS.md, Caveman, Docs/STATE.md, Docs/MVP_RESUME.md, H1 de CHECKLISTS, Docs/Contracts/MVP.md y Docs/Tests/MVP-FIX-01.md. Consulta GDD solo en apartados relacionados. Revisión anterior: Docs/Tests/MVP-REVIEW-02.md. No releas todas las pruebas ni reinstales herramientas.

Contexto: Unity 6000.5.6f1, Fusion 2.1.3, Coplay. Mission01 es persistente. Single/Host/Client comparten simulación; daño y objetivos autoritativos, cámara/UI locales. Dos espacios pistola/machete con fusil intercambiable; botiquines manuales, checkpoint por instantánea, puerta/aguante/salida. Valores actuales provisionales. Perks/progreso aplazados, no eliminados.

Codex corrigió ciclo de vida de pickups y offsets Timeline, conservó fuentes propias y derivó modelos facetados con Tools/Art/export_lowpoly_mannequins.py. Clips externos CC0 Quaternius convertidos con Tools/Art/export_animation_library.py; procedencia en Docs/Assets/QUATERNIUS_ANIMATIONS.md. Controllers persistentes MannequinGameplay/InfectedGameplay; capa WeaponPose y WeaponGrip para mano izquierda. Desplazamiento del controlador Fusion, sin root motion. No rehacer Blender, clips ni arquitectura.

Última corrección: EnemyPresentation conserva Walk entre ticks de red para impedir que Idle/Walk reinicien constantemente la mezcla. WeaponGrip conserva orientación de muñeca del clip, sin forzar rotación de IK. El ejecutable existente es anterior a estas dos correcciones: probarlas en editor, sin build.

Encargo acotado: revisar visualmente estos dos arreglos y corregir únicamente defectos confirmados de locomoción enemiga o agarre de fusil. Rutas permitidas: EnemyPresentation.cs, WeaponGrip.cs, Player.prefab (solo LeftHandForegrip y sus referencias), InfectedGameplay.controller y sus .meta; Docs/Tests/MVP-AG-03.md. No tocar simulación, red, misión, paquetes, modelos ni otras escenas. Antes de editar prefab/controller leer unity-developer, unity-animator y gamedev-game-feel. Usar Coplay; nada de scripts Python/setup para sustituir edición de Unity.

Aceptación: enemigo mantiene ciclo de pasos al perseguir y vuelve a Idle al detenerse; ataque/muerte conservados. Muñeca del fusil sin torsión artificial en reposo/apuntado y al cambiar de arma. No añadir carrera enemiga: el infectado actual es lento por diseño. Una comprobación breve en Play, Console y diff; sin pruebas exhaustivas ni builds. Registrar lo observado y lo no comprobado. Si hace falta cambiar rig/pesos, devolver diagnóstico a Codex, no remodelar.

Punto de devolución: commit de sus archivos con evidencia breve, modelo efectivo y pendientes. No marcar calidad aprobada por compilar. Dos intentos sin evidencia nueva: cambiar enfoque e informar; a veinte minutos, entregar avance revisable. Tras este encargo, proponer el siguiente incremento de opciones/UI desde los pendientes de MVP_RESUME, sin implementarlo todavía ni ampliar alcance.
