# MVP-02C - Maniquíes humanoides grises propios

Responsable: Antigravity / Argon solicitado por el autor. Estado: listo para entregar al agente, no ejecutado. Dependencias: alcance inicial y Docs/Contracts/MVP.md, definidos antes de esta tarea. Sustituye la búsqueda general MVP-02 como prioridad inmediata; investigar packs finales no es el encargo actual.

## Encargo para copiar o leer directamente

Lee AGENTS.md, Caveman compartida, STATE, H0 de CHECKLISTS y este archivo. Comprueba Git. Lee Docs/Contracts/MVP.md (contrato de arte), Docs/BLENDER_SETUP.md y GDD secciones 6/7/10. Usa obligatoriamente blender-core y las skills de modelado orgánico, rigging, materiales, exportación y QA pertinentes antes de operar Blender. No ejecutar Unity ni tomar control de Coplay.

Crea dos maniquíes humanoides grises propios para probar jugador/enemigo: proporciones humanas decentes, anatomía simplificada, sin ropa/texturas detalladas. Enemigo lento/resistente distinguible por silueta o postura, sin cerrar apariencia final de infectado. Se permite compartir una base propia y adaptar proporciones; documentarlo. Sigue el contrato de arte; malla, rig/pesos y deformación reales, no piezas flotantes o cápsulas atravesadas. No usar modelos comerciales ni servicios/créditos externos para esta tarea. No instalar paquetes. Conserva trabajo Blender ajeno, guarda fuentes editables y muestra revisión visual multiángulo y poses de deformación.

Puedes crear/modificar exclusivamente:
- ArtSource/Characters/MVP_Player_Mannequin.blend
- ArtSource/Characters/MVP_Enemy_Mannequin.blend
- ArtSource/Exports/MVP_Player_Mannequin.fbx
- ArtSource/Exports/MVP_Enemy_Mannequin.fbx
- Docs/Assets/MVP_MANNEQUINS.md
- Docs/Tests/Evidence/MVP-02C/ (imágenes y reporte de QA)

No modificar Game/, STATE, GDD, contratos, ajustes ni otros archivos. Exportaciones fuera de Game las importa Codex mediante Unity conservando .meta. Si el Blender abierto no está disponible, informar bloqueo y conservar avances documentales; no sustituir prueba por afirmación. Un solo agente opera Blender.

Aceptación: dos fuentes y dos FBX no vacíos, escala y huesos documentados, pesos/deformaciones revisados, normales/geometría/solapamientos evaluados con blender-asset-qa, imágenes frente/lado/espalda y poses de prueba revisadas visualmente. Reporta triángulos, materiales, dimensiones, errores corregidos y limitaciones. Sin clips nuevos ni creación de ataque/locomoción en este encargo; enumera los clips pendientes. Si QA falla, corrige o entrega explícitamente WIP, no listo.

Revisa diff y tamaños antes de commit; si requiere LFS por tamaño, coordina con Codex antes de añadir archivos pesados. Haz commit solo de tus archivos validados. Devuelve commit, rutas y qué falta verificar en Unity. No actualices documentos centrales. En la misma carpeta, espera transferencia de control de checkout antes de escribir; en paralelo usa checkout propio. No crear otras tareas por tu cuenta.
