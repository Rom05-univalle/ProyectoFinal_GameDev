# Preparar la laptop y continuar el proyecto

Registro histórico de la preparación en laptop del 28 de octubre de 2026 (SET-02, SET-04 en Antigravity, SET-05, SET-06 y SET-07). Para una instalación o transferencia actual, usar [SETUP](SETUP.md), [WORKFLOW](WORKFLOW.md) y [CHAT_HANDOFF](CHAT_HANDOFF.md). El [estado actual](STATE.md) recoge las versiones y el [catálogo compartido](SKILLS.md) recoge las skills vigentes.

## Tener el GDD disponible para la presentación

Con Git instalado y autenticación del repositorio privado:

```powershell
git clone https://github.com/Rom05-univalle/ProyectoFinal_GameDev.git
cd ProyectoFinal_GameDev
git lfs install
git lfs pull
git status --short
```

Si ya existe el clon, revisa primero git status y, estando limpio, usa git pull --ff-only en vez de clonar otra vez. No clonar dentro de Game. El GDD editable está en Docs/GDD.md y el PDF para presentar en output/pdf/GDD_Linea_de_Ruptura.pdf. No necesitas Unity, Obsidian ni el exportador para abrir ese PDF.

## Preparación técnica

1. Abrir la raíz del clon en Codex/Antigravity, Local Checkout. Leer AGENTS, STATE, CHECKLISTS, SKILLS, SETUP y MCP_SETUP. Las skills vienen en .agents/skills; verificar catálogo al iniciar un chat nuevo. No volver a descargarlas ni instalar otra colección global.
2. Comprobar el editor contra Game/ProjectSettings/ProjectVersion.txt: 6000.5.6f1. Registrar módulos Windows y disponibilidad de Git LFS. No actualizar Unity.
3. Abrir Game desde Hub. Esperar importación/compilación; los paquetes fijados incluyen Coplay 10.3.0. No copiar Library ni recrear la plantilla.
4. Comprobar Python y uv. Si uv falta, la opción documentada para Windows es winget install --id astral-sh.uv -e. Reabrir terminal tras instalar. Usar Python compatible realmente detectado; la PC usó Python 3.14.3, pero su ruta no es portable.
5. Instalar el servidor fijado: uv tool install --python python mcpforunityserver==10.3.0. Si python no resuelve al intérprete adecuado, usar la ruta local comprobada. Verificar la instalación y no cambiar a una versión distinta ante un fallo sin diagnosticarlo.
6. Ctrl+Shift+M en Unity: HTTP Local, 127.0.0.1:8080; configurar el uvx local si hace falta. Iniciar servidor/conectar y verificar Session Active para este Game. Debug Logging y Log Record apagados. Probar antes de activar autoarranque.
7. Codex: codex mcp add unityMCP --url http://127.0.0.1:8080/mcp. Conservar otras conexiones. Si ya existe, inspeccionarla antes de volver a añadirla.
8. Antigravity App: integrar la entrada unityMCP de MCP_SETUP.md en su archivo global local, conservando servidores existentes. No reemplazar todo el JSON ni copiar archivos secretos de la PC. Recargar clientes y probar lectura mediante sus agentes.
9. Verificar catorce skills disponibles y reglas compartidas. Si solo se pueden leer por ruta, distinguirlo de descubrimiento automático y documentar el pendiente.
10. Hacer una build Windows local y ejecutarla. La build de la PC no viaja en Git. Registrar resultado, backend y advertencias. No instalar Fusion todavía: Photon Fusion 2 está confirmado, pero su integración corresponde a H1.

La importación de Unity puede escribir assets y ajustes estándar. Revisar el diff antes de commit; no descartar ni incluir cambios ajenos por rutina. Actualizar TOOLS, STATE y Tests con evidencia de laptop; no modificar el GDD para registrar instalaciones.

## Prompt para el agente de la laptop

```text
Estamos preparando la laptop para continuar ProyectoFinal_GameDev; la PC ya tiene su propia configuración. Abre la raíz en Local Checkout. Lee AGENTS.md, Docs/STATE.md, el hito H0 de Docs/CHECKLISTS.md, Docs/LAPTOP_HANDOFF.md, Docs/SKILLS.md y Docs/MCP_SETUP.md.

Primero comprueba Git, rama y cambios locales. Actualiza desde origin solo si el checkout está limpio y permite fast-forward. Confirma que el GDD y su PDF están disponibles para presentar.

Ejecuta SET-02 y SET-06: comprueba Unity 6000.5.6f1, prepara runtime/servidor Coplay 10.3.0 y configura MCP local para Codex y Antigravity conservando sus otras conexiones. Las catorce skills vienen versionadas: verifica su descubrimiento, no instales otra colección. No copies rutas ni secretos de la PC. Si necesitas autenticación o un paso físico mío, indícame el paso concreto y continúa con comprobaciones independientes.

Prueba lectura del editor correcto mediante MCP y una build Windows de la plantilla fuera del editor. Registra solo resultados ejecutados. No implementes gameplay ni instales Fusion: está confirmado Photon Fusion 2 para H1. Un agente controla Unity a la vez. Actualiza estado/evidencias, revisa diff, haz commit y push de la preparación validada. No uses emojis.
```

## Cambio de equipo habitual

En el equipo de origen: guardar, validar, actualizar documentos, commit y push. En el destino: revisar estado, pull --ff-only cuando esté limpio y abrir el Game local con versión correcta. El servidor MCP, credenciales y cachés son locales. Los documentos son el contexto compartido; los chats no se sincronizan por Git.

Ampliación del 2026-10-29: hay catorce skills compartidas, catálogo confirmado en Codex y pendiente de verificar las cuatro nuevas en Antigravity. SET-05 conserva la base histórica de diez; SET-08 sigue la ampliación. Revisar PREDEVELOPMENT.md antes de iniciar H1. Los agentes deben seleccionar las guías útiles según AGENTS regla 13 sin esperar barra manual.
