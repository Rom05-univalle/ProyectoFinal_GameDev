# SET-04 - Lectura MCP desde agentes

Fecha: 2026-10-28. Estado: parcial. PC actual; laptop pendiente.

## Antigravity: evidencia aportada por el autor

El autor compartió la respuesta del agente tras ejecutar el prompt de comprobación. No es una nueva ejecución realizada por Codex en esta sesión.

- Leyó AGENTS.md, STATE.md, MCP_SETUP.md y H0.
- Enumeró una instancia Game@c9a511863acc5f62 y la seleccionó explícitamente.
- Consultó proyecto y estado: Unity 6000.5.6f1, Windows, editor idle, sin Play Mode ni compilación pendientes.
- Consultó SampleScene guardada, tres objetos raíz: Main Camera, Directional Light y Global Volume.
- Console: cero fallos C#; un aviso WebSocket del paquete y cinco mensajes NoSubscription del servicio Unity AI, separados en su informe.
- Informó que no modificó escenas, paquetes ni archivos.

La respuesta respalda lectura de herramientas desde Antigravity. No demuestra por sí sola escritura, build ni comportamiento multiplayer.

## Pendientes

- Ejecutar la comprobación nativa desde un chat nuevo/cliente recargado de Codex. El chat actual aún no expone unityMCP; no marcarlo aprobado por la prueba anterior del protocolo Python.
- Comprobar autoarranque al reabrir Unity.
- Repetir preparación y lectura en laptop.
