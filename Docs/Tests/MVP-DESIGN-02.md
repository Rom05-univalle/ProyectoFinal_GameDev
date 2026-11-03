# MVP-DESIGN-02 - Sincronización de entrevista y GDD

Fecha: 2026-11-03. Agente: Codex. Tipo: revisión documental, sin Unity.

Ambas rondas de entrevista se integraron en GDD.md, decisiones, briefing y continuidad. Se mantuvieron abiertos costes/regeneración de stamina, porcentaje de reducción, habilidades, progreso, cooperación y reglas de sustitución de armas. Dos espacios compartidos y carga inicial pistola/machete no implican un tercer espacio ni selección libre ya implementada.

Se regeneró output/pdf/GDD_Linea_de_Ruptura.pdf mediante Tools/export_gdd.py con el runtime Python disponible. PDF reabierto con pypdf: 23 páginas; extracción comprobó dos espacios, machete, reducción parcial, ausencia de doblaje y enemigo lento/resistente. Se renderizaron todas las páginas con Poppler y revisaron en tres hojas de contacto: sin recortes ni superposiciones visibles. Después de corregir REQ-12 se regeneró y revisó de nuevo la página 4 afectada. Los avisos de fuentes del render quedaron en el log local ignorado; no impidieron revisar las imágenes.

Revisión del diff y git diff --check sin errores de whitespace; Git avisa normalización CRLF/LF. No se ejecutaron compilación, build ni pruebas jugables: esta tarea solo cambia documentos y PDF. Los valores y sensaciones requieren implementación/prueba posterior del autor.

Seguimiento ronda 3: GDD/PDF regenerados con recogida, agotamiento y aplazamiento de habilidades/perks. PDF reabierto, 23 páginas; contenido verificado normalizando espacios de extracción (la primera comparación literal falló por saltos de línea). Render completo generado; revisión visual dirigida a páginas 7, 10, 11 y 13 afectadas, sin recortes visibles. Sin pruebas Unity.

Seguimiento ronda 4: puerta de activación única, botiquines manuales y muestra semirrealista integrados en GDD/plan. PDF regenerado y reabierto: ahora 24 páginas por redistribución de contenido. Render completo producido; páginas con nuevas decisiones 10, 12, 15 y 24 revisadas visualmente sin recortes visibles. No se revisaron nuevamente todas las páginas a tamaño completo ni se ejecutó Unity. Estado y briefing actualizados; valores y reglas de botiquín siguen pendientes.
