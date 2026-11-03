# Agentes y uso eficiente de contexto

Actualizado: 2026-11-02. Complementa WORKFLOW.md y CHAT_HANDOFF.md.

Cambio posterior del autor: usar OpenCode de escritorio. Se desinstaló exclusivamente el paquete global npm `opencode-ai`; npm confirmó eliminación de tres paquetes y listado global vacío para ese nombre. Las pruebas CLI descritas abajo son históricas. La captura aportada muestra selección de modelos en escritorio, no prueba MCP ni aplicación de skills. Configuración pendiente a cargo de OpenCode, sin reinstalar CLI por defecto.

## Reparto y práctica compartida

El autor solicita incorporar OpenCode como apoyo para reducir consumo en Codex y Antigravity. Codex mantiene coordinación e integración. OpenCode puede recibir inventarios, revisión de enlaces, propuestas documentales o cambios pequeños con contrato definido. Usar la plantilla de CHAT_HANDOFF.md indicando OpenCode como destinatario. No ejecutar encargos automáticamente ni compartir el control de Unity. El ahorro depende de evitar trabajo duplicado y de la calidad de la entrega; otro cliente usando la misma cuota no debe asumirse como cuota independiente.

- Leer reglas, estado e hito activo y después fuentes pertinentes. Buscar fragmentos antes de volcar archivos completos; ampliar cuando sea necesario.
- Responder brevemente conservando decisiones, pruebas, bloqueos y siguiente paso. Evitar narrar cada comando o repetir antecedentes.
- Filtrar salidas extensas antes de incorporarlas al contexto. Preferir CLI/API cuando permitan comprobar lo mismo; usar capturas y árboles de accesibilidad cuando aporten evidencia necesaria.
- Cargar solo las skills pertinentes. Conservar pruebas necesarias y errores accionables. No atribuir porcentajes de ahorro sin medición.

## Herramientas

**Caveman:** añadida por petición posterior del autor a `.agents/skills/caveman/`, desde la copia global revisada, con licencia Apache-2.0 conservada. Fuente: https://github.com/JuliusBrussee/caveman. AGENTS regla 15 exige leerla y usarla por defecto en todos los agentes; el usuario puede pedir más detalle o desactivarla. Ahora hay 29 skills compartidas. Verificados archivo, licencia y regla; descubrimiento dinámico en sesiones nuevas de cada cliente pendiente. Orienta respuestas concisas; no comprime imágenes, contexto histórico ni llamadas MCP.

**RTK (Rust Token Killer):** candidato para filtrar salida de comandos. Fuente: https://www.rtk-ai.app/docs/getting-started/installation/. No instalado ni medido. Evaluarlo con comandos representativos conservando acceso a salida original. Confirmar integración antes de habilitar hooks globales. El ahorro de terminal no equivale al de toda una sesión ni comprime automáticamente MCP o capturas.

**OpenCode:** CLI 1.19.5 instalado en laptop con `npm.cmd install -g opencode-ai@1.19.5`, según https://opencode.ai/docs/. Abrir terminal en la raíz y ejecutar `opencode` (o `opencode.cmd` si PowerShell impide el lanzador .ps1). Elegir explícitamente un modelo gratuito disponible con `/models`. La aplicación abierta no implica que todos sus modelos sean gratuitos; límites, disponibilidad y tratamiento de datos dependen del proveedor: https://opencode.ai/docs/models/. No guardar credenciales en Git ni copiar conexiones secretas. MCP de OpenCode no configurado; no hereda automáticamente las conexiones de los otros agentes.

## Pruebas realizadas en laptop

- `opencode.cmd --version`: 1.19.5; ayuda CLI responde.
- `opencode.cmd debug skill`: 29 entradas totales; 28 ubicadas en este repositorio. Verifica descubrimiento, no lectura o aplicación de cada skill por un modelo.
- `opencode.cmd models opencode`: catálogo consultado; incluyó `opencode/deepseek-v4.1-flash-free`.
- Prueba mínima con ese modelo fuera del repositorio: responder OK sin herramientas ni lectura de archivos; devolvió OK, código 0. Sin envío de código del proyecto ni prueba de implementación Unity.
- npm informó postinstall no autorizado por su configuración; no se cambió esa política. Las comprobaciones anteriores funcionaron con el ejecutable instalado.

Pendiente: primer encargo acotado y revisión de calidad; comprobar lectura de reglas y skills al trabajar; MCP si una tarea lo necesita; RTK y preparación del otro equipo. No se midió ahorro de tokens. No se modificó Unity para esta preparación.
