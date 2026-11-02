# SET-08 - Especialización Unity compartida

Fecha: 2026-10-29 (actualizado 2026-11-02). Codex y Antigravity. Estado: validado en ambos agentes.

## Alcance ejecutado

Se revisaron repositorios oficiales Unity, sickn33/antigravity-awesome-skills, Besty0728/Unity-Skills y nlelouche/Unity-SkillForge. El conjunto oficial fijado no ofreció módulos especializados equivalentes de Animator/Timeline/Cinemachine. Se incorporaron unity-developer y tres adaptaciones comunitarias; total: catorce skills, sin retirar las diez anteriores. Commits, licencias y decisiones en SKILLS.md.

- skill-installer descargó unity-developer al repositorio y los tres módulos Besty a LocalConfig/skill-review (ignorado), para revisión. Solo instrucciones y licencias MIT se incorporaron; no se ejecutó código del proveedor ni se instaló su servidor.
- unity-developer conserva su catálogo general, subordinado a un preámbulo de proyecto y metadatos válidos. Las otras tres guías se reescribieron para Coplay: no contienen contratos REST ni comandos ejecutables unity_skills. Son adaptaciones sustanciales, no originales oficiales ni copias íntegras.
- Las catorce carpetas pasaron quick_validate.py de skill-creator con el Python ya instalado del entorno mcpforunityserver (PyYAML disponible): catorce resultados Skill is valid. Los Python general y de artefactos no tenían PyYAML; no se instaló otra dependencia.
- Lectura de los cuatro SKILL.md y sus licencias. Los módulos Besty descargados contienen únicamente SKILL.md; no se omitieron recursos auxiliares necesarios de esos módulos.
- Manifest confirma Timeline 1.8.12 y ausencia de Cinemachine; sin cambios en Game/. No hubo compilación Unity, prueba de animación, secuencia ni rendimiento: esta tarea es documental.
- GDD/PDF actualizado con catorce skills. PDF reabierto con pypdf: veinte páginas y los cuatro nombres nuevos presentes. Veinte páginas renderizadas con Poppler y revisadas en cuatro hojas de contacto; tabla legible y sin recortes visibles. Persisten avisos de configuración de fuentes Poppler ya documentados en DOC-003, sin defecto visible en las fuentes Vera incrustadas.
- Revisión de diff y comprobación de whitespace antes del commit.

## Pendientes

En el próximo turno o chat que recargue catálogo, comprobar las catorce skills en Codex y Antigravity. Confirmar ruta compartida de unity-developer para distinguirla de la copia global de Codex. La carga automática de las cuatro nuevas no está probada en esta sesión ni en Antigravity. En otro equipo, actualizar por Git; no copiar configuraciones secretas. Probar las guías sobre tareas autorizadas futuras antes de atribuir calidad a sus resultados. No se instaló Cinemachine ni Photon.

## Seguimiento de catálogo (2026-10-29)

El catálogo del siguiente turno Codex expuso las catorce skills compartidas y se leyeron `unity-developer`, `unity-animator`, `unity-timeline` y `unity-cinemachine` desde `.agents/skills`, distinguiendo la ruta compartida de la copia global. El 2026-11-02, tras recargar Antigravity en laptop, su catálogo nativo descubrió automáticamente las cuatro nuevas skills compartidas (junto con las diez previas y las catorce de Blender) y el agente leyó explícitamente los cuatro archivos `SKILL.md`. Con ambos clientes confirmados, `SET-08` queda validado.
