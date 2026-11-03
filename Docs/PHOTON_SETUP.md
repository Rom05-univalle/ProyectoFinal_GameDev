# Photon Fusion 2 por equipo

SDK elegido: Fusion 2.1.3 Stable Build 2390. Proyecto: Game/, Unity 6000.5.6f1. Fuente oficial: https://doc.photonengine.com/fusion/v2/getting-started/sdk-download . La existencia de versiones posteriores no autoriza actualizar esta instalación sin revisar compatibilidad y pruebas.

## Archivos compartidos y configuración local

El SDK se importa en Game/Assets/Photon conservando sus .meta. No copiar ni versionar el instalador .unitypackage dentro del proyecto. En una copia del repositorio que ya contiene el SDK, no volver a importarlo por rutina.

NetworkProjectConfig.fusion es configuración compartida. PhotonAppSettings.asset y su .meta quedan ignorados por Git porque contienen identificadores/configuración de cuenta que se preparan por equipo. No introducir App ID en scripts, prefabs, capturas o documentos. Mantener Force Text en Editor Settings y los símbolos de compilación generados por Fusion.

El instalador solicitó Mono.Cecil 1.10.2, pero el proyecto ya resolvía 1.11.6 por sus dependencias: quedó fijada explícitamente 1.11.6, la misma versión efectiva usada en las pruebas. Comprobar manifest, lock y Package Manager. El SDK habilitó allowUnsafeCode para su procesamiento de código y runInBackground para que perder el foco no pause la aplicación durante las pruebas multiplayer.

## Preparar otro equipo o un clon

1. Comprobar Git y abrir Game/ con 6000.5.6f1. Esperar importación, resolución de paquetes y compilación.
2. En https://dashboard.photonengine.com usar una aplicación del producto Fusion, versión Fusion 2. Revisar las condiciones/capacidad del plan; no contratar servicios sin autorización. El autor ya creó una aplicación para este proyecto.
3. Abrir Tools > Fusion > Realtime Settings. El menú crea/localiza Game/Assets/Photon/Fusion/Resources/PhotonAppSettings.asset. Desplegar App Settings y pegar App Id Fusion localmente. Hacer clic fuera del campo para aplicar y guardar el proyecto. No enviar contraseñas o claves al otro agente.
4. Comprobar con git check-ignore que PhotonAppSettings.asset y su .meta están excluidos antes de preparar commits. Cada equipo necesita su propia configuración local autorizada.
5. Revisar Console y realizar la prueba de conexión que sigue. Una compilación o un App ID con formato válido no demuestran conectividad.

## Escena técnica mantenida

Assets/_Project/Tests/Fusion/FusionConnectionCheck.unity y Prefabs/FusionSmokeRunner.prefab son assets persistentes de diagnóstico. Usan FusionBootstrap/FusionBootstrapDebugGUI del SDK y un prefab con NetworkRunner, NetworkSceneManagerDefault y NetworkObjectProviderDefault. No hay scripts propios de setup ni lógica de gameplay. SampleScene permanece independiente.

La escena técnica figura primero en EditorBuildSettings para que índices de escena coincidan en editor/build de comprobación; SampleScene se conserva después. Cambiar explícitamente la escena de arranque cuando se prepare el MVP. No confundir el menú de diagnóstico del proveedor con el lobby/UI final del juego. Los paquetes anidados FusionDemos/FusionMenu del instalador se excluyeron; no se importó un ejemplo completo como gameplay propio.

## Prueba repetible

1. Abrir la escena técnica y configurar el App ID local. Mantener PeerMode Single para usar un runner por proceso.
2. Generar una build Windows con esa escena primero y SampleScene después; salida de diagnóstico local recomendada: Builds/FusionCheck/FusionCheck.exe. El build contiene la configuración local necesaria para conectar; no publicarlo como entrega final por rutina.
3. Entrar en Play Mode del editor y usar Start Host en el menú técnico. En el ejecutable usar Start Client con el mismo Room. Se propone LineaDeRupturaSDKCheck como nombre de prueba; cambiarlo en ambos si existe una sesión anterior.
4. Comprobar que el host tiene dos ActivePlayers y que ambos procesos están conectados a la misma sesión. No basarse solo en el rótulo AllConnected del GUI del proveedor: revisar estado real del runner y errores.
5. Cerrar el cliente y comprobar que el host vuelve a un jugador; cerrar host/salir de Play. Verificar que la escena de edición sigue guardada.

La prueba acredita únicamente arranque y conexión básica de SDK. Movimiento, autoridad de acciones/objetivos, reconexión, caída del host y experiencia jugable pertenecen a las tareas H1 y posteriores. Repetir entre PC y laptop antes de cerrar NET-01B: dos procesos en la misma laptop no equivalen a dos equipos.

Resultados ejecutados y limitaciones de la instalación actual: Tests/NET-01A.md. Consultar ese registro antes de declarar aprobada cualquiera de estas pruebas.
