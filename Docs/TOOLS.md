# Registro de herramientas por equipo

Actualización 2026-11-02: OpenCode CLI 1.19.5 probado y posteriormente desinstalado a petición del autor; OpenCode de escritorio quedó configurado con descubrimiento de las 29 skills y MCP `unityMCP` de lectura contra Game. Caveman global existente en Codex; RTK candidato sin instalar. Evidencias y límites en [AGENT_EFFICIENCY.md](AGENT_EFFICIENCY.md) y [Tests/OPENCODE-01.md](Tests/OPENCODE-01.md).

Fecha de inspección inicial en PC y preparación en laptop: 2026-10-28. Detectado no significa validado en este proyecto; la tabla distingue lo instalado y lo comprobado en cada equipo.

| Componente | PC | Laptop | Estado/acción |
| --- | --- | --- | --- |
| Git | 2.53.0.windows.2 | 2.53.0.windows.1 | Disponible y verificado en ambos equipos |
| Git LFS | 3.7.1 | 3.7.1 | Inicializado en ambos equipos; fijar patrones antes de assets grandes |
| GitHub | Cuenta Rom05-univalle; autenticación Git existente | Clon sincronizado con origin/main | Repositorio privado operativo en ambos equipos |
| Unity instalado | 6000.5.6f1; editor abierto inspeccionado | 6000.5.6f1 (0e0577a1a2ac); módulo windowsstandalonesupport Mono | Coincidencia de versión y soporte Windows Mono comprobada (SET-02) |
| Unity del proyecto | 6000.5.6f1 (0e0577a1a2ac) | 6000.5.6f1 (0e0577a1a2ac) | Confirmado por Game/ProjectSettings/ProjectVersion.txt |
| Render pipeline | URP 17.5.0 | URP 17.5.0 | Importado y compilado sin errores C# en ambos equipos |
| Input System | 1.20.0, activo | 1.20.0, activo | Importado y activo en ambos equipos |
| Build Windows | StandaloneWindows64, Mono, Succeeded | StandaloneWindows64, Mono, Succeeded | Ejecutables locales generados y probados fuera del editor (487 advertencias en PC, 485 en laptop); ver Tests/SET-07.md |
| Photon Fusion 2 | Sin comprobación de esta instalación en PC | 2.1.3 Stable Build 2390 importado; App ID local | Build Windows y conexión Host/Client editor+ejecutable en laptop; Tests/NET-01A.md. Gameplay y prueba entre equipos pendientes |
| MCP for Unity | Paquete 10.3.0 y servidor 10.3.0, HTTP local | Paquete 10.3.0 y servidor 10.3.0, HTTP local | Instalado, autoarranque, lectura/escritura, Play Mode y build verificados en ambos equipos; ver MCP_SETUP.md |
| Python de usuario | Ejecutable C:\Python314\python.exe (3.14.3) | Python 3.12.10 | Runtime local de cada equipo verificado para MCP |
| uv | 0.13.6, instalado con WinGet | 0.13.1, en directorio local de usuario (.local/bin) | uvx local configurado en EditorPrefs de cada equipo |
| Codex | unityMCP registrado y enabled, HTTP | App 26.1023.6621.0 / CLI 0.165.0-alpha.1.2; unityMCP registrado y enabled, HTTP | Configurado en ambos equipos; lectura nativa Codex en laptop registrada en H0-LAPTOP-REVIEW; enumeración SET-04 pendiente |
| Antigravity | 2.28.0; unityMCP Ready, 49 herramientas | 2.28.1; unityMCP operativo con llamadas nativas de lectura, escritura, Play Mode y build | Verificado en PC y laptop; ver Tests/SET-04.md |
| OpenCode | Escritorio; sin inspección de escritorio en PC | Escritorio: 29 skills descubiertas; MCP `unityMCP` de lectura contra `Game@c9a511863acc5f62` | Configuración MCP local en `~/.config/opencode/opencode.jsonc`; sin Blender MCP ni primer encargo; ver Tests/OPENCODE-01.md |
| Skills Unity y Blender | Base histórica de 10 comprobada en PC; 29 compartidas por Git | 29 skills (14 Unity, 14 Blender y Caveman) validadas estáticamente; Codex y Antigravity enumeran 28 y OpenCode las 29 | 7 oficiales adaptadas, 4 comunitarias Unity, 3 propias, 14 comunitarias Blender y Caveman; ver SKILLS.md, SET-05, SET-08, SET-09 y OPENCODE-01 |
| Obsidian | Opcional; sin inspección | 1.14.5 instalado y abierto como vault en laptop | `.obsidian/` excluido en `.gitignore`; ver Tests/OBS-01.md |
| Exportación PDF | Python/ReportLab del entorno de trabajo del agente | Docs/GDD.md y output/pdf/GDD_Linea_de_Ruptura.pdf verificados en disco | PDF disponible en ambos equipos; ver Tools/requirements-docs.txt |

Plantilla creada por el autor: Universal 3D/URP, SampleScene con cámara, luz y volumen. Importación y compilación registradas en ambos equipos; entrada/salida de Play Mode comprobadas. Console mostró cero errores C# y cero advertencias de compilación. Existen mensajes informativos NoSubscription del servicio generativo de Unity; no se instalaron ni retiraron paquetes durante esta revisión. Unity AI incluido en la plantilla no equivale a Coplay MCP configurado. En laptop se verificó en Windows 11 con GPU NVIDIA GeForce RTX 3050 6GB Laptop GPU (Direct3D 12).

No copiar rutas locales de esta tabla a comandos de configuración de otro equipo. Las rutas locales de Python y uvx son datos de inspección por máquina, no requisitos portables. Ninguna credencial debe anotarse aquí.

## Registro de validación

Obsidian en laptop usa el vault raíz. El 22 de noviembre se ampliaron las exclusiones de búsqueda y grafo para ocultar los directorios técnicos. Las preferencias quedan locales e ignoradas por Git. [OBS-02](Tests/OBS-02.md).

Plugins Asset Store añadidos en laptop: DOTween 1.3.045 y NaughtyAttributes 2.1.6, adquiridos en My Assets con aceptación explícita del autor e importados en Game/. Configuración, alcance y fuentes en UNITY_PLUGINS.md; pruebas y límites en Tests/SET-11.md. Instalación en la otra PC no comprobada.

Para cada herramienta anotar versión, equipo, fecha, comprobación y resultado. Cambiar la versión fijada requiere una decisión documentada y repetir las pruebas afectadas. No marcar verificaciones de un equipo desde el otro.

Recomendaciones de paquetes actuales: PREDEVELOPMENT.md. Esta tabla conserva verificaciones por equipo; no prueba que el checkout de la otra PC se haya actualizado con los últimos commits.

## Blender añadido en laptop (2026-10-29)

Blender 5.2.3 LTS (e13b728c6880), servidor mcp-for-blender 2.2.6, addon 1.8/protocolo 15 y Rigify activos. STDIO blender en Codex/Antigravity, autoarranque en 127.0.0.1:9876, `env_report.py` y llamadas MCP nativas (`get_addon_status`, `get_scene_info`) verificadas en Antigravity; sesión nativa de Codex con `Ugeer_Medic.blend` confirmada el 2026-11-22. [ART-UG-05](Tests/ART-UG-05.md). Catorce skills Blender añadidas: total 28 confirmadas en catálogos de ambos clientes. No se verificó instalación en PC. Ver BLENDER_SETUP.md y Tests/SET-09.md.

## Paquetes adicionales solicitados (SET-10)

En laptop: Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 resueltos en UPM y consultados desde Unity 6000.5.6f1, con compilación/importación terminada y Play Mode comprobado. Build Windows Succeeded, cero errores y 485 advertencias; ver Tests/SET-10.md. Photon Fusion 2.1.3 se propone para primera importación pero su descarga oficial exige sesión; aún no importado ni verificado. No se confirma instalación en la otra PC por modificar manifest.
