# Registro de herramientas por equipo

Fecha de inspección inicial: 2026-10-28. Detectado no significa validado en este proyecto. Completar la columna de laptop cuando se prepare realmente.

| Componente | PC de esta sesión | Laptop | Estado/acción |
| --- | --- | --- | --- |
| Git | 2.53.0.windows.2 | Pendiente | PC disponible |
| Git LFS | 3.7.1 | Pendiente | Fijar patrones antes de assets grandes |
| GitHub | Cuenta Rom05-univalle; autenticación Git existente | Pendiente | Repositorio privado creado |
| Unity instalado | 6000.5.6f1; editor abierto inspeccionado | Pendiente | Confirmar laptop |
| Unity del proyecto | 6000.5.6f1 (0e0577a1a2ac) | Pendiente | Confirmado por Game/ProjectSettings/ProjectVersion.txt |
| Render pipeline | URP 17.5.0 | Pendiente | Manifest y GraphicsSettings revisados |
| Input System | 1.20.0, activo | Pendiente | Manifest y activeInputHandler revisados |
| Build Windows | StandaloneWindows64, Mono, Succeeded | Pendiente | Ejecutable probado; 487 advertencias, ver Tests/SET-07.md |
| Photon Fusion 2 | Confirmado, no instalado en proyecto | Pendiente | SDK/topología y App ID se resuelven en H1 |
| MCP for Unity | Paquete 10.3.0 y servidor 10.3.0, HTTP local | Pendiente | Instalado, compilado, lectura/escritura y Play Mode verificados; ver MCP_SETUP.md |
| Python de usuario | Ejecutable C:\Python314\python.exe detectado | Pendiente | Verificar runtime elegido para MCP |
| uv | 0.13.6, instalado con WinGet | Pendiente | uvx configurado localmente en Unity |
| Codex | unityMCP registrado y enabled, HTTP | Pendiente | Probar herramientas en chat nuevo/recargar cliente; esta sesión era previa a la configuración |
| Antigravity | 2.28.0; unityMCP Ready, 49 herramientas | Pendiente | Lectura desde su agente satisfactoria según respuesta compartida por el autor; ver Tests/SET-04.md |
| Skills Unity | 7 oficiales adaptadas y 3 propias en .agents/skills | Pendiente | Versionadas y catálogo Antigravity comprobado; catálogo Codex confirmado tras recarga y arquitectura leída; ver SKILLS.md |
| Obsidian | Opcional; sin inspección | Pendiente | Abrir Docs como vault |
| Exportación PDF | Python/ReportLab del entorno de trabajo del agente | Opcional | Ver Tools/requirements-docs.txt |

Plantilla creada por el autor: Universal 3D/URP, SampleScene con cámara, luz y volumen. Importación y compilación registradas; entrada/salida de Play Mode comprobadas. Console mostró cero errores y cero advertencias. Existen mensajes informativos NoSubscription del servicio generativo de Unity; no se instalaron ni retiraron paquetes durante esta revisión. Unity AI incluido en la plantilla no equivale a Coplay MCP configurado.

No copiar rutas locales de esta tabla a comandos de configuración de otro equipo. La ruta de Python es un dato de inspección, no un requisito portable. Ninguna credencial debe anotarse aquí.

## Registro de validación

Para cada herramienta anotar versión, equipo, fecha, comprobación y resultado. Cambiar la versión fijada requiere una decisión documentada y repetir las pruebas afectadas. No marcar verificaciones de laptop desde la PC.
