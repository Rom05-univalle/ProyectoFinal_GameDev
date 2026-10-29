# SET-11 - Plugins de Unity Asset Store

Fecha: 2026-10-29. Equipo: laptop. Estado: instalación técnica validada; integración funcional en el juego y otro equipo pendientes.

## Alcance y adquisición

El autor autorizó plugins útiles para animación, UI y desarrollo y confirmó por separado aceptar los términos de DOTween y NaughtyAttributes. En el intento anterior DOTween estaba bloqueado por autenticación; tras iniciar sesión se añadió a My Assets. Ambos se descargaron e importaron desde Package Manager > My Assets en el editor del proyecto Game/.

- DOTween (HOTween v2), Demigiant, 1.3.045, gratuito: https://assetstore.unity.com/packages/tools/animation/dotween-hotween-v2-27676 . Setup ejecutado desde Tools > Demigiant > DOTween Utility Panel; Apply completado y aviso SETUP REQUIRED desaparecido. Módulos Audio, Physics, Physics2D, Sprites y UI activos; UITK/externos desactivados; Safe Mode activo y ErrorsOnly. Se conservó el símbolo DOTWEEN generado por el setup, incluidos sus grupos de plataforma; no implica soporte probado de otras plataformas.
- NaughtyAttributes, Denis Rizov, 2.1.6, gratuito: https://assetstore.unity.com/packages/tools/utilities/naughtyattributes-129996 . Samples desmarcado al importar; Scripts/Test retirado mediante manage_asset del MCP para excluir componentes de demostración de la build. Se conservó Core/Editor, README y metadatos.

No se compró DOTween Pro ni otro asset. Fusion sigue pendiente de alta prioridad por el bloqueo universitario informado por el autor; no se descargó ni importó en esta tarea. Selección, fuentes y skills relacionadas en UNITY_PLUGINS.md.

## Pruebas ejecutadas

1. Git al inicio: main, sin cambios locales. Coplay enumeró una instancia Game@c9a511863acc5f62. execute_code confirmó Application.dataPath del Game/ de este repositorio, Unity 6000.5.6f1 y ausencia de compilación/importación en curso antes de empezar.
2. Tras importar y aplicar setup se esperó compilación/importación. Consulta final: isCompiling=false, isUpdating=false. Ensamblados DOTween/DOTweenEditor cargados; DOTween.Version=1.3.045. Tipos RequiredAttribute de NaughtyAttributes.Core y NaughtyInspector de NaughtyAttributes.Editor encontrados. El ensamblado Editor restringe includePlatforms a Editor.
3. Entrada en Play Mode mediante Coplay. Con execute_code se creó solo durante la prueba un GameObject con CanvasGroup y se llamó DOTweenModuleUI.DOFade de alfa 1 a 0 en un segundo. TweenExtensions.Goto evaluó 0,5 y 1 segundos: alfa 0,25 y 0, respectivamente; aserción aprobada. Se destruyó el objeto y se salió de Play Mode. Sin scripts propios desechables, assets de prueba persistentes ni cambios en SampleScene.
4. Console después de Play: cinco entradas Exception NoSubscription de Unity AI. No se declaró Console vacía ni se retiró el servicio para ocultarlas. El primer intento de consulta DOTween durante importación falló en el compilador aislado de execute_code por DG no disponible; se repitió tras cargar ensamblados y las consultas/prueba anteriores pasaron. Ese intento no era un error de compilación del código del proyecto.
5. Build Coplay build-75dc43577b: StandaloneWindows64, backend Mono existente, Assets/Scenes/SampleScene.unity, opción auto_run. Succeeded; 65,7485792 segundos; 127,04 MB; 0 errores y 485 advertencias. Salida local ignorada: Game/Builds/Windows/Game.exe. Las advertencias de shaders Hidden/Sentis siguen presentes como en SET-10; no se afirma una build sin advertencias.
6. Se observó la ventana del ejecutable Game fuera del editor, renderizando cielo y horizonte de SampleScene. Captura en [windows-build.png](Evidence/SET-11/windows-build.png). Se cerró con Alt+F4. La escena no contiene UI ni personajes: el arranque no demuestra su integración jugable.
7. Estado final consultado por MCP: playing=false, compiling=false, updating=false; SampleScene sin cambios pendientes (dirty=false), con sus tres raíces Main Camera, Directional Light y Global Volume.

## Revisión y límites

Revisión propia del diff: paquetes aislados del código propio, .meta conservados, muestras/pruebas Naughty excluidas, sin cambios de manifest/lock, escenas o gameplay. Se retiraron el preloadedAsset de Input System y la activación UnityConnect generados transitoriamente durante build, conservando configuración DOTween. No se copiaron credenciales ni ajustes personales.

git diff --cached --check pasó para documentación y ProjectSettings. La revisión completa señala espacios finales existentes en archivos del proveedor y metadatos importados; se conservaron sin reformatear el código de terceros. Se comprobó que los archivos/carpetas importados tienen sus .meta.

No se probó un Inspector propio con NaughtyAttributes, calidad visual de transiciones, clips de personaje, networking ni compatibilidad de la otra PC. Corresponden a sus tareas de desarrollo y prueba humana. Repetir instalación/importación en otra máquina no se deduce de este resultado.

Para repetir la comprobación técnica: abrir Game/ con la versión fijada, esperar importación, revisar DOTween Utility Panel sin SETUP REQUIRED, entrar/salir de Play y generar/ejecutar SampleScene para Windows. Cuando exista el primer menú, probar allí una transición y su cancelación/destrucción de objetos; cuando exista el primer componente de configuración, revisar sus campos y validadores en Inspector. No añadir demos al juego solo para mostrar que se importaron plugins.
