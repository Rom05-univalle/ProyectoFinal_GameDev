# Instalación e inicio en PC y laptop

Actualizado: 2026-10-28. Esta guía describe la preparación y verificación entre equipos. El proyecto existe en Game/ y ProjectVersion.txt confirma Unity 6000.5.6f1 (0e0577a1a2ac) en PC y laptop. Manifest confirma URP 17.5.0, Input System 1.20.0 y Coplay MCP 10.3.0 comprobados en ambos equipos.

## 1. Estructura y qué carpeta abrir

```text
ProyectoFinal_GameDev/          <- repositorio y carpeta de agentes
  AGENTS.md                    <- reglas compartidas
  README.md                    <- punto de entrada
  Docs/                        <- GDD, estado, setup y checklists
  Tools/                       <- herramientas mantenidas de documentación
  output/pdf/                  <- GDD exportado para revisión humana
  Game/                        <- proyecto existente; abrir en Unity Hub
    Assets/
    Packages/
    ProjectSettings/
```

No crear un segundo repositorio Git dentro de `Game/`. La raíz contiene un solo `.git`. No abrir la raíz como proyecto en Unity: Unity Hub debe abrir `Game/`. En Codex y Antigravity abrir preferentemente la raíz para tener documentos y juego juntos. En Obsidian abrir `Docs/` como vault si se desea.

## 2. Preparar cada equipo

| Herramienta | Para qué sirve | Comprobación |
| --- | --- | --- |
| Git para Windows | Versionar y transferir trabajo | `git --version` |
| Git LFS | Assets binarios grandes | `git lfs version` |
| Autenticación GitHub | Clonar y publicar repositorio privado | Clonar o consultar el remoto sin compartir tokens |
| Unity Hub | Abrir la versión correcta del proyecto | Proyecto asociado a su editor exacto |
| Unity Editor | Ejecutar el juego y compilar | Coincidir con ProjectVersion.txt |
| Soporte de build Windows | Crear ejecutable | Build y ejecución de prueba |
| IDE C# | Edición y análisis de código | Abrir un script y resolver referencias de Unity |
| Codex y Antigravity | Agentes | Abrir raíz y comprobar lectura de AGENTS.md |
| Python y uv | Servidor MCP de Coplay | `python --version`, `uv --version` |
| Obsidian | Visor opcional de la memoria | Abrir Docs y ver STATE.md |

GitHub CLI es opcional. No es necesario para usar Git ni para abrir el repositorio en el navegador. No instalar herramientas adicionales solo porque aparecen en otra colección de skills.

### Módulos Unity

Usar la misma versión exacta de editor en ambos equipos. La instalación 6000.5.6f1 detectada no prueba que la laptop coincida. No actualizar por ver una versión más reciente. Instalar desde Hub los módulos necesarios para la build elegida; Windows/IL2CPP requiere soporte y herramientas C++ compatibles. Para las primeras verificaciones usar el backend disponible acordado y registrar cuál se probó, sin asumir que IL2CPP esté instalado.

## 3. Crear el proyecto por primera vez

El autor ya creó el proyecto y se revisó la plantilla. Se conserva el procedimiento como referencia; no repetirlo ni crear Game/Game. En la laptop abrir el proyecto clonado, no crear uno distinto:

1. En Unity Hub elegir New project y seleccionar la versión fija de Unity 6.
2. Elegir **Universal 3D**, la plantilla 3D con URP. No elegir HDRP ni una muestra de gran tamaño. URP permite una imagen sencilla o estilizada; la plantilla no impone realismo.
3. Poner nombre `Game` y ubicación en la raíz del repositorio, verificando que la ruta final sea `ProyectoFinal_GameDev/Game/`. La interfaz de Hub puede variar: comprobar la ruta final antes de crear para evitar `Game/Game/`.
4. No activar un sistema de control de versiones adicional. El proyecto usará el Git de la raíz.
5. Esperar importación; abrir Console y comprobar errores.
6. Registrar `Game/ProjectSettings/ProjectVersion.txt`, pipeline y versión URP en `TOOLS.md`.
7. Comprobar metadatos visibles y serialización de assets en texto cuando estén disponibles en los ajustes del editor.
8. Guardar una escena persistente inicial y comprobar Play Mode. No generar escenas con scripts desechables.
9. Revisar `git status`: deben aparecer Assets, Packages y ProjectSettings; no Library, Temp o Logs.
10. Comprobar la primera build Windows, documentar el resultado y hacer commit técnico.

El nombre del producto mostrado al jugador puede cambiar después. Crear `Game/` no obliga a usarlo como título comercial.

## 4. Clonar y preparar la segunda computadora

En una carpeta de trabajo de la laptop:

```powershell
git clone https://github.com/Rom05-univalle/ProyectoFinal_GameDev.git
cd ProyectoFinal_GameDev
git lfs install
git lfs pull
git status
```

Autenticarse mediante el mecanismo habitual de GitHub/Git Credential Manager. Nunca pegar tokens en los documentos. No clonar encima de una carpeta con trabajo local sin revisar.

Después abrir la raíz en el agente, leer `AGENTS.md` y `Docs/STATE.md`, añadir `Game/` a Unity Hub y abrir con el editor exacto. Si aún no existe `Game/`, el repositorio contiene solo documentación: no crear otro proyecto distinto en la laptop para suplirlo.

Las cachés se reconstruyen localmente. No sincronizar `Library/` ni compartir por OneDrive/Dropbox la misma carpeta activa de Unity entre equipos. Git es el mecanismo elegido para transferir este proyecto.

## 5. Configurar MCP for Unity de Coplay

La documentación consultada indica Unity 2021.3 LTS a 6.x y Python 3.10 o superior mediante uv. En PC y laptop ya quedó instalado y verificado Coplay 10.3.0; [MCP_SETUP.md](MCP_SETUP.md) registra conexión, pruebas y pasos de recarga en ambos equipos. Revisar requisitos de la versión fijada antes de repetir la instalación en otro entorno.

1. Instalar uv desde la fuente oficial en cada equipo. En Windows, la documentación ofrece `winget install --id=astral-sh.uv -e` como opción. Reabrir terminal y comprobar `uv --version`.
2. En Unity Package Manager, añadir el paquete por URL Git. Versión de referencia publicada consultada:

```text
https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#v10.3.0
```

3. Verificar compatibilidad e importación. Registrar la versión realmente instalada; no sustituir por `main` silenciosamente. Si la referencia ya no corresponde a una combinación compatible, evaluar otra versión y documentar el cambio.
4. Abrir `Window > MCP for Unity` y configurar un cliente. Si la versión ofrece configuración automática para el cliente instalado, usarla; si no, seguir las instrucciones de transporte de esa versión. No inventar rutas o comandos de servidor.
5. Mantener configuración local, rutas y credenciales fuera de Git. Registrar solo requisitos y versiones reproducibles en `TOOLS.md`.
6. Pedir al cliente que lea escena activa y Console. Comprobar que opera el editor correcto.
7. Probar una operación reversible sobre un objeto de prueba persistente, guardar y verificar. No dejar componentes o scripts temporales.
8. Configurar el segundo cliente, sin permitir dos agentes escribiendo a la vez. Repetir comprobación de lectura y control.
9. En la laptop, el paquete del proyecto vendrá de Git, pero el runtime y la configuración del cliente deben prepararse localmente.

La configuración MCP no se considera lista por instalar un paquete: debe demostrarse lectura, modificación controlada, compilación y revisión de Console.

Fuentes: [Coplay: README](https://github.com/CoplayDev/unity-mcp), [uv: instalación](https://docs.astral.sh/uv/getting-started/installation/).

## 6. Skills y reglas de agentes

Procedencia de las siete guías oficiales ya adaptadas: [Unity Agent Plugin oficial](https://github.com/Unity-Technologies/unity-agent-plugin). El repositorio consultado incluye skills de UI, audio, navegación, URP y Shader Graph y manifiestos para Codex y Antigravity. El conjunto seleccionado está versionado; su inventario actual y las pruebas están en SKILLS.md.

Procedimiento por equipo:

1. Revisar el contenido de las skills relevantes y fijar una versión o commit del paquete en `TOOLS.md`.
2. Usar las carpetas .agents/skills versionadas al clonar/actualizar; no duplicar su instalación global. Verificar que el cliente recargue su catálogo.
3. Comprobar que el cliente descubre las mismas skills seleccionadas y puede leer sus instrucciones.
4. Confirmar que las reglas no contradicen `AGENTS.md`, Fusion ni la versión instalada de Unity.
5. Registrar versiones y comprobación por separado en PC y laptop.

Selección actual: 28 guías según SKILLS.md y BLENDER_SETUP.md. Shaders complejos se añaden cuando una función visual concreta los necesite. El paquete oficial no sustituye conocimientos de Photon Fusion; preparar referencias y una skill específica cuando exista un prototipo de red y decisiones reales.

El catálogo compartido actual tiene 28 skills: catorce Unity (siete oficiales adaptadas, cuatro comunitarias y tres propias) y catorce Blender comunitarias. Ya están versionadas en .agents/skills; no repetir la instalación en cada cliente. SKILLS.md detalla función, fuente, licencia y límites. SET-05 conserva la validación histórica de diez; SET-08 registra la ampliación, con descubrimiento actual confirmado en Codex y pendiente en Antigravity.

## 7. Photon Fusion

Prepararlo después de crear el proyecto y antes de implementar gameplay extenso:

1. Confirmar SDK compatible con Unity y fijar la versión.
2. Usar una aplicación de Photon y registrar cómo se configura el identificador en cada equipo sin incluir secretos de administración.
3. Elegir Host Mode para el primer prototipo propuesto; probar sala y dos jugadores.
4. Identificar qué configuración puede versionarse. El App ID de cliente no es un token administrativo, pero cualquier decisión de exposición debe ser explícita.
5. No guardar API keys, contraseñas de cuenta o tokens en assets o documentos.
6. Probar el comportamiento de desconexión acordado en el GDD.

El acceso de los agentes al editor mediante MCP no configura automáticamente Photon ni sus cuentas.

## 8. Iniciar otro chat o cambiar de cliente

Abrir la raíz del mismo checkout y usar este mensaje:

> Lee AGENTS.md, Docs/STATE.md y la checklist del hito activo. Comprueba rama y cambios locales antes de editar. Usa Docs/GDD.md como diseño vigente y distingue propuestas de requisitos confirmados. Resume el estado y continúa únicamente con la tarea que te indique. Antes del commit valida el cambio, actualiza documentación y deja pasos de prueba humana. No crees scripts desechables de setup ni logs rutinarios o decorativos.

La raíz de `AGENTS.md` se reconoce en la documentación actual de Codex y Antigravity. Confirmarlo en cada instalación pidiendo al agente que identifique las restricciones de este proyecto. Si no lo carga automáticamente, incluir la lectura explícita en el prompt y configurar el mecanismo admitido por ese cliente. No asumir lectura porque el archivo existe.

Abrir Unity no cambia por sí solo el contexto del agente. Unity debe abrir `Game/`; el agente mantiene abierta la raíz. Solo con MCP conectado puede inspeccionar y operar el estado vivo del editor. El historial de un chat no debe ser necesario para continuar una tarea documentada.

## 9. Cerrar sesión y cambiar de equipo

Con el trabajo verificado y guardado, el agente actualiza `STATE.md`, hace commit y push. En el otro equipo, cerrar o dejar Unity sin operaciones activas antes de actualizar archivos; comprobar que el checkout esté limpio y ejecutar `git pull --ff-only`. Si hay cambios locales o ramas divergentes, detener la actualización y resolverlos conservando el trabajo.

Un cambio incompleto o que no compila no debe publicarse como implementación terminada en main. Antes de transferirlo, acordar un commit explícito de trabajo en curso en una rama separada y describir su estado. No usar stash como método de transferencia entre equipos: el stash es local.

## 10. Assets grandes y Git LFS

Antes del primer lote de binarios grandes, definir patrones LFS y confirmar cuotas y licencias. Ejemplos de formatos a evaluar: FBX, BLEND, WAV, PSD y texturas de gran tamaño. No convertir automáticamente todos los archivos; escenas, prefabs y código permanecen en texto.

`git lfs install` configura el cliente local. Los patrones que se adopten se guardan en `.gitattributes` antes de añadir los archivos. Ambos equipos necesitan LFS. No introducir primero archivos enormes al historial esperando resolverlo al final.

## 11. GDD para el docente y exportación

`Docs/GDD.md` es la fuente editable. `output/pdf/GDD_Linea_de_Ruptura.pdf` es una copia para revisión humana. Modificar primero Markdown y regenerar PDF; no mantener dos diseños distintos.

Herramienta mantenida: `Tools/export_gdd.py`. Requiere Python y ReportLab. Instalación opcional para quien vaya a exportar, usando un entorno local externo al repositorio o ignorado:

```powershell
python -m pip install -r Tools/requirements-docs.txt
python Tools/export_gdd.py
```

Para revisar visualmente se puede usar un lector PDF o renderizador. La exportación no forma parte del runtime del juego. No es un script de setup de escenas.

## Fuentes de configuración

- [Unity: crear proyecto URP](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/creating-a-new-project-with-urp.html).
- [Codex: flujo con AGENTS.md y documentación](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex).
- [Antigravity: reglas compartidas](https://antigravity.google/docs/rules/).
- [Photon: elegir topología](https://doc.photonengine.com/fusion/current/fusion-choose).

Las interfaces y requisitos de herramientas pueden cambiar. Ante una discrepancia, registrar versiones y consultar la fuente oficial; no actualizar todo el proyecto automáticamente.


Guías específicas: [skills](SKILLS.md) y [preparación/traspaso a laptop](LAPTOP_HANDOFF.md).

## Orden propuesto para cerrar H0

Este orden es una recomendación operativa, no una autorización para instalar paquetes o implementar gameplay adicional.

1. Completar SET-04 en Codex: Antigravity ya realizó lectura y operaciones MCP en PC y laptop; falta únicamente la llamada nativa desde un chat nuevo de Codex con Unity abierto. El autoarranque al reabrir Unity ya quedó comprobado en ambos equipos.
2. SET-05 completado en PC y laptop: diez skills versionadas en `.agents/skills`, validadas con `quick_validate`, descubiertas en catálogos de Codex y Antigravity y leídas por ambos agentes. Dirección visual y aceptación jugable siguen requiriendo referencias y revisión humana.
3. SET-07 completado en PC y laptop: builds Windows `StandaloneWindows64` Mono generadas y ejecutadas fuera del editor en ambos equipos; advertencias registradas en `Tests/SET-07.md`.
4. SET-02 y SET-06 completados en laptop: repositorio sincronizado, `GDD.md` y PDF presentes, misma versión `6000.5.6f1 (0e0577a1a2ac)` y soporte Windows Mono verificados, y servidor Coplay MCP 10.3.0 operativo sin copiar cachés, rutas de usuario ni credenciales de la PC.
5. Antes del controlador multiplayer, revisar compatibilidad/topología de Fusion, fijar SDK, configurar App ID local y realizar la prueba mínima con dos clientes de H1. Esta instalación es parte de H1; no requiere decidir todo el contenido final.

Preparación suficiente para empezar la base del juego: reglas/contexto compartido, herramientas comprobadas, build ejecutable, skills mínimas seleccionadas y tarea H1 con alcance y aceptación. La laptop puede prepararse en paralelo temporal al trabajo individual en PC; debe estar lista antes de validar conexiones entre equipos. Las decisiones sobre perks, bots, historia detallada y catálogo completo de armas no bloquean esta base.

Obsidian es opcional: permite abrir Docs como vault de Markdown. No sincroniza automáticamente el historial de los agentes ni es requisito para que lean los documentos; la continuidad se mantiene actualizando STATE, DECISIONS, CHECKLISTS y pruebas en Git. No crear un segundo sistema de memoria como requisito previo.

## Antes de instalar paquetes de desarrollo

Consultar PREDEVELOPMENT.md: inventario, recomendaciones por hito y comprobación pendiente de compatibilidad Fusion/Unity. Una recomendación no equivale a instalación ni permiso para cambiar versiones. AGENTS regla 13 exige elegir las skills por tarea sin esperar barra manual.

## Blender para producción de assets

Flujo autorizado y preparado en laptop; consultar [BLENDER_SETUP.md](BLENDER_SETUP.md) para herramientas, 14 guías adicionales (28 totales), conexión de clientes y reproducción en otro equipo. No copiar preferencias ni rutas privadas de la laptop. Validar importación en Unity al producir un asset real.

## Estado de paquetes e IA 3D al 2026-10-29

Cinemachine 3.1.7, Animation Rigging 1.4.1 y Memory Profiler 1.2.0 están fijados y resueltos por UPM; Tests/SET-10.md registra importación, Play Mode y build Windows local. Fusion requiere descarga autenticada del autor, luego importación y prueba en 6000.5.6f1, sin cambiar Unity por suposición. Blender es obligatorio con skills (AGENTS regla 14); Tripo/Meshy/Hunyuan3D se usan según GENERATIVE_ASSETS.md, sin asumir cuentas/API o gratuidad.
