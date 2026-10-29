# SET-11 - Plugins de Unity Asset Store

Fecha: 2026-10-29. Estado: bloqueado por autenticación; instalación no realizada.

El autor autorizó instalar los plugins recomendados de Asset Store. Selección acotada: DOTween gratuito para transiciones de UI y feedback; Photon Fusion 2 para la red ya confirmada de H1. No se autorizaron compras ni DOTween Pro.

## Comprobaciones realizadas

- Git: main sincronizada con origin/main y árbol limpio al iniciar la revisión.
- Ficha oficial de DOTween (HOTween v2), Demigiant: gratuito, versión 1.3.045, licencia Standard Unity Asset Store EULA. https://assetstore.unity.com/packages/tools/animation/dotween-hotween-v2-27676
- Se pulsó Add to My Assets en la ficha oficial. Unity redirigió a su página de inicio de sesión; no se añadieron assets a una cuenta ni se descargó/importó el paquete.
- No se encontraron paquetes .unitypackage descargados en Downloads ni en la caché Asset Store de esta laptop durante esta revisión.
- Fusion sigue pendiente de alta prioridad por el bloqueo de la red universitaria informado por el autor. Su ficha oficial es https://assetstore.unity.com/packages/tools/network/photon-fusion-multiplayer-sdk-267958 . No se probó su importación ni funcionamiento.

## Paso necesario del autor

Iniciar sesión en Unity Asset Store con la misma cuenta utilizada en el editor y añadir DOTween gratuito a My Assets, revisando la licencia que presente Unity. No compartir contraseñas ni códigos en el chat. Después descargar/importar desde Window > Package Management > Package Manager > My Assets en el proyecto Game/.

Tras obtener el paquete: importar, ejecutar Tools > Demigiant > DOTween Utility Panel si ese es el menú disponible en la versión importada, completar Setup DOTween, verificar compilación y una prueba técnica de tween, revisar Console y generar/probar build Windows. El nombre exacto del menú se confirmará tras importar; no se ejecutó este procedimiento todavía. No crear una escena de gameplay para justificar la instalación.

## Diferencia respecto a las skills

Las skills originales o adaptadas son instrucciones de trabajo para agentes; no instalan herramientas en Unity. Los plugins Asset Store aportan código, assets o herramientas de editor y sus licencias/dependencias deben revisarse por separado. Coplay MCP es el puente para operar Unity, no sustituye ninguno de ellos. Instalar un plugin tampoco demuestra su integración funcional en el juego.

No se modificó Game/ ni se ejecutaron pruebas de compilación/build para esta tarea bloqueada. Las pruebas de SET-10 pertenecen a los paquetes UPM anteriores y no validan DOTween ni Fusion.
