# Checklists de producción

Las casillas indican verificación completa, no intención. Hito activo: H0. Los elementos de gameplay están pendientes. Referencia de diseño: `GDD.md` v0.1. Fechas de entrega pendientes de acordar.

## Cómo usar las tareas

Antes de implementar elegir un ID, su alcance y aceptación. Estados: pendiente, en curso, bloqueada, implementada pendiente de prueba humana, validada. Registrar el estado concreto de la tarea activa en `STATE.md`. Una casilla se marca cuando se cumple su criterio; no marcar jugabilidad solo por compilar.

## H0 - Diseño y preparación

- [x] DOC-01: redactar GDD v0.1 con sistemas y propuestas diferenciadas.
- [x] DOC-02: documentar reglas, continuidad y estructura del repositorio.
- [x] DOC-03: preparar guía de instalación por equipo y registro de herramientas.
- [ ] REV-01: autor revisa GDD, cámara y alcance de primera misión.
- [ ] REV-02: docente revisa concepto, rúbrica y definición de duración [REQ-03].
- [x] SET-01: crear proyecto Universal 3D en `Game/` y registrar `ProjectVersion.txt` (6000.5.6f1; URP 17.5.0).
- [ ] SET-02: comprobar coincidencia de versión de Unity y módulos en ambos equipos.
- [ ] SET-03: completar conexión MCP con un cliente y verificar consola/escena.
- [ ] SET-04: comprobar segundo cliente, manteniendo un solo controlador de editor.
- [ ] SET-05: seleccionar y fijar skills; comprobar carga de AGENTS.md en ambos clientes.
- [ ] SET-06: clonar en laptop y comprobar actualización de documentación y assets.
- [ ] SET-07: hacer primera build Windows vacía y ejecutarla.

## H1 - Base multiplayer [NET-01, NET-02, MOV-01]

- [ ] NET-01A: importar Fusion fijado y configurar App ID local con procedimiento documentado.
- [ ] NET-02A: crear/unirse a sala; mostrar participantes y errores de conexión.
- [ ] MOV-01A: movimiento y cámara de dos jugadores sin controlar al compañero.
- [ ] NET-01B: verificar en PC y laptop, con dos procesos/clientes reales.
- [ ] NET-02B: probar salida de cliente y host; mensajes y retorno al menú.
- [ ] H1-QA: revisión humana de movimiento, cámara y claridad de sala.

## H2 - Primera expedición [MIS-REC-01]

- [ ] INT-01A: interacción con foco, progreso y cancelación.
- [ ] MIS-02A: estado de misión compartido y reinicio limpio.
- [ ] MIS-REC-01A: generador, acceso y núcleo transportable.
- [ ] INT-02A: recoger, soltar y recuperar carga sin duplicación o pérdida fuera del nivel.
- [ ] AI-01A: un enemigo humanoide con navegación y ataque.
- [ ] COM-01A: arma, daño y recarga autoritativos.
- [ ] COOP-01A: incapacitación, ayuda y fracaso del equipo.
- [ ] EXT-01A: activar/cancelar extracción y comprobar carga/jugadores presentes.
- [ ] MIS-REC-01B: objetivo opcional y decisión de continuar o regresar.
- [ ] H2-QA: dos jugadores completan éxito y fracaso desde build; resultado correcto.

## H3 - Progresión [PROG-01, ECON-01, SAVE-01]

- [ ] ECON-01A: desglose de recompensas, elegibilidad y prevención de doble pago normal.
- [ ] PROG-01A: comprar y equipar una mejora con efecto verificable.
- [ ] SAVE-01A: cerrar/abrir conserva compra y opciones; archivo inválido tiene recuperación clara.
- [ ] CLASS-01A: introducir especialidad inicial sin impedir completar la misión con otra composición.
- [ ] H3-QA: jugador entiende qué ganó, qué compró y qué cambia al repetir.

## H4 - Presentación de la primera misión [UI-01, ANIM-01, FEEL-01]

- [ ] ART-01A: elegir dirección visual y validar assets/animaciones/licencias.
- [ ] UI-03A: aprobar una muestra de preparación y HUD antes de ampliar pantallas.
- [ ] UI-01A: menú, sala, preparación, HUD, opciones, resultados y mejoras.
- [ ] UI-01B: estados vacío, carga, error, deshabilitado y navegación atrás.
- [ ] ANIM-01A: locomoción, interacción, transporte, combate y estados de salud coherentes.
- [ ] AUDIO-01A: sonidos críticos y mezcla con volúmenes separados.
- [ ] ACC-01A: legibilidad a 720p/1080p, señales no basadas solo en color y reducción de sacudida.
- [ ] FEEL-01A: revisar movimiento, cámara, impacto e interacción con el autor.
- [ ] H4-QA: misión completa presentable, sin elementos temporales visibles no declarados.

## H5 - Contenido, condicionado a calendario [CONTENT-01]

- [ ] PLAN-01A: acordar alcance final después de medir esfuerzo y requisito de duración.
- [ ] MIS-01A: añadir contratos que cambien decisiones, uno por vez.
- [ ] LVL-01A: añadir sectores compatibles con assets y presupuesto.
- [ ] AI-01B: introducir enemigos con función y lectura distintas.
- [ ] CLASS-01B: completar especialidades acotadas y alternativas de equipo.
- [ ] MIS-03A: alerta y modificadores con señal, límites y pruebas de combinaciones válidas.
- [ ] CONTENT-02A: registrar sesiones y evaluar repetición/progresión según criterio del docente.
- [ ] H5-QA: comprobar nuevos contenidos en multiplayer y revisar balance.

## H6 - Entrega [QA-01]

- [ ] QA-01A: ruta completa de inicio, partida, resultado, mejora y repetición en build.
- [ ] QA-01B: matriz de éxito, fracaso, desconexión, host saliente y nueva sala.
- [ ] PERF-01A: medir FPS, enemigos y carga de host en equipos registrados.
- [ ] QA-01C: cero errores propios reproducibles en la ruta acordada; revisar warnings relevantes.
- [ ] ASSET-01A: procedencia/licencias y créditos finales completos.
- [ ] DOC-04: actualizar GDD, limitaciones, instrucciones de ejecución y PDF.
- [ ] AI-DEV-01A: evidencia breve de trabajo con IA y validación humana.
- [ ] REL-01: build Windows identificada con commit y pasos de demostración.
- [ ] REL-02: aprobación humana y entrega al docente por el autor.

## Checklist de cada implementación

- [ ] Identificar tarea y criterios del GDD.
- [ ] Revisar cambios locales y confirmar quién controla Unity.
- [ ] Implementar sin scripts de setup desechables ni logs decorativos.
- [ ] Esperar compilación/importación y revisar errores.
- [ ] Ejecutar comprobación pertinente; dos clientes si cambia red.
- [ ] Revisar diff, `.meta`, referencias y archivos propios.
- [ ] Actualizar estado, decisiones y registro de prueba.
- [ ] Hacer commit; hacer push para transferir el trabajo.
- [ ] Dar al autor pasos de prueba y registrar después su resultado.

## Registro mínimo de prueba

Copiar por tarea en `Docs/Tests/` cuando comiencen las implementaciones: ID; fecha; agente; commit de implementación; editor/build; equipos y clientes; preparación; pasos; esperado; observado; resultado técnico; resultado humano; limitaciones. No crear registros vacíos ni declarar pruebas ejecutadas a partir de esta plantilla.
