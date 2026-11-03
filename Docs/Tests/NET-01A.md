# NET-01A - Instalación y comprobación técnica de Fusion

Fecha local de referencia: 2026-11-02, America/La_Paz. Equipo: laptop. Agente: Codex, con creación de aplicación y App ID configurados por el autor. Estado: instalación técnica validada; sistemas jugables H1 y prueba entre equipos pendientes.

## Paquete y alcance

- Fuente: SDK oficial descargado por el autor en Downloads, Photon-Fusion-2.1.3-Stable-2390.unitypackage. Tamaño: 6.694.676 bytes. SHA-256 local: `375E21BC771CE5F7CEA942B5F804E7C28C8F4D858F7E9AAB96725214564BC52E`. Es identificación del archivo usado, no comparación contra un hash publicado por el proveedor.
- El original se conservó en Downloads y se importó mediante AssetDatabase.ImportPackage a través de Coplay. No se movió ni se versionó el instalador. SDK compartido en Game/Assets/Photon, .meta conservados.
- Se retiraron mediante manage_asset las carpetas FusionDemos y FusionMenu que contenían instaladores anidados de ejemplos opcionales. No se importó un juego de ejemplo como trabajo propio ni se modificó el código del SDK.
- Ensamblado NetworkRunner comprobado: Fusion.Runtime, versión 2.1.3.0. Los componentes Unity de FusionBootstrap, GUI, scene manager y object provider también fueron encontrados.
- Editor: Unity 6000.5.6f1, mismo proyecto Game/ de este repositorio. La página de requisitos del proveedor enumera 6.0/6.3 y no nuestra rama exacta: la compatibilidad registrada es empírica y limitada a estas pruebas, no certificación oficial ni garantía para todo el gameplay.

## Preparación

1. Git al iniciar: main, árbol limpio, base a7d3c06. Unity estaba cerrado; Codex abrió la versión exacta con Game/. Coplay se conectó después del arranque y se seleccionó Game@c9a511863acc5f62.
2. Antes de importar: proyecto/versión confirmados, sin Play Mode ni compilación/importación en curso, EditorSettings.serializationMode=ForceText.
3. El SDK ejecutó varias compilaciones/recargas para registrar ensamblados, instalar dependencia y añadir símbolos FUSION2/FUSION_WEAVER/versiones/Photon Realtime. Los mensajes Tundra registrados terminaron con éxito. Durante esas recargas Coplay devolvió temporalmente no_unity_session; se esperó reconexión, sin instalar otro puente.
4. El instalador solicitó Mono.Cecil 1.10.2. PackageInfo confirmó que Unity ya resolvía 1.11.6 (requerida también por dependencias existentes); se fijó explícitamente 1.11.6 mediante UPM, conservando la versión efectiva usada en build. Job 98cc7682e13547c1b62cc4560574c97f succeeded; lock ahora depth=0. No se cambió la versión efectiva del ensamblado respecto a la prueba de build/conexión.
5. Se conservaron runInBackground y allowUnsafeCode habilitados por el SDK y sus símbolos de compilación. Los símbolos añadidos a grupos de plataforma no acreditan pruebas en esas plataformas.
6. El autor creó una aplicación Fusion 2 en Photon Dashboard y pegó su App ID en Realtime Settings de Unity. Se comprobó solamente presencia/formato válido. PhotonAppSettings.asset y .meta están ignorados por Git; el App ID no se imprimió ni se documentó. Configuración local conservada después de reiniciar Unity.

## Assets persistentes de diagnóstico

- Assets/_Project/Tests/Fusion/FusionConnectionCheck.unity: cámara, luz y objeto de comprobación con FusionBootstrap/FusionBootstrapDebugGUI del SDK. No se añadieron scripts propios ni inicializadores ocultos.
- Assets/_Project/Tests/Fusion/Prefabs/FusionSmokeRunner.prefab: NetworkRunner, NetworkSceneManagerDefault y NetworkObjectProviderDefault. Referencia asignada en la escena.
- La escena técnica se añadió primero a EditorBuildSettings y SampleScene se conservó después para mantener índices coherentes entre editor y build de diagnóstico. Al construir el MVP, elegir su escena de arranque explícitamente. SampleScene no se modificó.
- PeerMode Single: un runner por proceso. La prueba usa Host y Client; no cierra la decisión de topología/controlador para todos los sistemas del juego. Room de diagnóstico: LineaDeRupturaSDKCheck. El PlayerCount predeterminado del SDK no significa un máximo de jugadores aprobado por el GDD.

## Pruebas ejecutadas

1. Tras importación: isCompiling=false, isUpdating=false; tipos del SDK y versión encontrados. App ID local válido.
2. Build Coplay `build-2917e61bc7`: StandaloneWindows64, Mono, escenas técnica y SampleScene, opción auto_run. Succeeded; 117,4457152 segundos; 130,42 MB; 0 errores; 485 advertencias. Salida local ignorada: Game/Builds/FusionCheck/FusionCheck.exe. Las advertencias incluyen las de shaders de la plantilla; no se declaró build sin warnings.
3. Ejecutable abrió el menú de diagnóstico del proveedor. Editor entró en Play y se invocó StartHost del componente persistente. Consulta del runner: IsRunning=true, GameMode=Host, un ActivePlayer.
4. Se pulsó Start Client en el ejecutable Windows. Consulta real del host: dos ActivePlayers, IsRunning=true, GameMode=Host, sesión LineaDeRupturaSDKCheck. [Estado del host](Evidence/NET-01A/host-connected.json) y [captura del cliente](Evidence/NET-01A/windows-client-connected.png). La comprobación no se basó únicamente en el rótulo AllConnected del GUI.
5. Se cerró el ejecutable con Alt+F4. El host siguió activo y bajó a un ActivePlayer: [estado después de la salida](Evidence/NET-01A/host-after-client-exit.json). Después se salió de Play Mode del editor.
6. Console mostró tres errores ScriptableSingleton de clases internas de Package Manager durante la recarga forzada y cinco NoSubscription de Unity AI. Se guardó un resumen anterior al reinicio; no se ocultaron ni se presentaron como Console vacía. [Registro previo](Evidence/NET-01A/console-before-restart.json).
7. Se guardó el proyecto, cerró y reabrió Unity una vez. Tras cargar y repetir entrada/salida de Play, compilación/importación terminaron y App ID seguía configurado. Los tres errores ScriptableSingleton no se reprodujeron; quedaron cinco Exception NoSubscription de Unity AI. [Registro posterior](Evidence/NET-01A/console-after-restart.json). No se afirma haber corregido el código interno de Package Manager ni eliminado la incidencia histórica.
8. Consulta final: Unity 6000.5.6f1, escena técnica guardada (dirty=false, tres raíces), playing/compiling/updating=false, Mono.Cecil=1.11.6, runInBackground/allowUnsafeCode=true y ForceText. [Estado final](Evidence/NET-01A/editor-final.json). Editor listo para continuar; no se transfirió control a otro agente durante esta tarea.

## Revisión documental y límites

GDD v0.3 actualizado solo en estado técnico y exportado al PDF actual: 23 páginas reabiertas, renderizadas y revisadas en cuatro hojas de contacto, sin recortes visibles. Avisos de fuentes de Poppler conservados en el log local de render; no se confundieron con fallos del PDF. Diseño y recortes concretos del MVP siguen pendientes de aprobación.

Los dos procesos se ejecutaron en la misma laptop. No se comprobó PC/laptop, jugador móvil, spawn de avatares de juego, movimiento, impactos, sincronización de objetivos, progreso ni reconexión/migración de host. NET-01B, NET-02A y las tareas jugables no se cierran por esta instalación. El diagnóstico tiene menú del SDK, no UI final.

Revisión propia: manifest/lock coherentes con Mono.Cecil efectivo 1.11.6, cambios de PlayerSettings atribuibles al SDK, escena/prefab persistentes, SampleScene sin diff y App settings ignorados. Se retiró la activación transitoria de UnityConnect generada al abrir el editor, conservando su estado versionado previo. No se lanzó otro agente ni se atribuyó revisión independiente.

git diff --cached --check pasó para documentos y configuración propia. El SDK/metadatos importados contienen avisos de espacios finales/líneas vacías del proveedor; se conservaron sin reformatear código de terceros. Todos los archivos/carpetas nuevos inspeccionados tenían sus .meta. Se comprobó que el App ID local no aparece en ningún archivo preparado para commit y que PhotonAppSettings.asset/.meta no están en el índice. Enlaces de guías/evidencias comprobados.

Procedimiento portable: PHOTON_SETUP.md. Continuación y reparto aceptado Codex/Antigravity: CHAT_HANDOFF.md. El siguiente chat debe cerrar alcance del MVP y tareas ordenadas por dependencias, conservando las pruebas de esta instalación.
