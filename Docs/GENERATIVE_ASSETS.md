# Producción de assets con Blender e IA 3D

Actualizado: 2026-10-29. Decisión del autor: usar Blender con skills/MCP y apoyarse en Tripo, Meshy, Hunyuan3D u otras opciones adecuadas para crear/adaptar modelos y animaciones que no se encuentren con licencia y calidad suficientes. No se introduce IA generativa dentro del ejecutable del juego.

## Regla obligatoria

AGENTS regla 14: toda operación Blender, tanto MCP como bpy/background, requiere leer/aplicar blender-core y las skills específicas. Para modelos usar modelado/UV/materiales/QA; para rigs y clips usar character-rigging/animation; para entregar a Unity usar export-pipelines y validar el importado. No ejecutar recetas sin esas guías ni afirmar calidad por un export exitoso.

## Servicios y estado real

| Opción | Uso previsto | Preparación pendiente |
| --- | --- | --- |
| Tripo | Generar una base 3D desde referencia/texto cuando resulte útil | Cuenta, API key local si se automatiza y presupuesto/licencia por tarea; no se generó nada |
| Meshy | Base 3D/texturas y evaluar rigging/animación del servicio | Cuenta, acceso API y créditos/licencia comprobados; no asumir que créditos web equivalen a API |
| Hunyuan3D (HY3D) | Evaluar generación abierta/local o una instancia remota adecuada | Elegir versión, comprobar licencia/hardware y método de ejecución; no instalado ni conectado |
| Blender + Rigify | Modelar, limpiar, ajustar UV/materiales, rigging/pesos, editar/bake de clips y exportar | Ya preparado técnicamente en laptop; evidencia SET-09; primero validar un asset real en Unity |

El addon MCP instalado ya dispone de integraciones para esos proveedores, pero en la prueba SET-09 estaban desactivadas y no había claves configuradas. La decisión actual autoriza preparar el uso del flujo, no crear cuentas, comprar créditos, suscribirse o generar assets fuera de una tarea concreta. Configurar credenciales mediante el mecanismo local del proveedor, sin copiarlas al repositorio ni enviarlas al chat.

## Gratuito no significa sin condiciones

La página de Meshy consultada ofrece un plan gratuito limitado y señala CC BY 4.0 con atribución para sus resultados de ese plan. Verificar el plan y licencia vigente de cada asset al generarlo; registrar atribución/licencia en ASSETS. No se hace aquí una revisión jurídica de los términos.

Hunyuan3D tiene código/modelos públicos, pero exige revisar las licencias de la versión/pesos elegidos. La documentación de Hunyuan3D-2 declara aproximadamente 6 GB VRAM para geometría y 16 GB para geometría más texturas. La laptop registrada con RTX 3050 de 6 GB no permite dar por viable el pipeline completo local; ni siquiera garantiza que una fase quepa junto con el resto del entorno. Evaluar una variante ligera o ejecución en otro equipo/servicio antes de descargar pesos grandes. Una API alojada puede cobrar aunque el modelo tenga distribución abierta. No se instaló un entorno CUDA/PyTorch ni se descargaron pesos en esta tarea.

## Pipeline de aceptación

1. Definir asset, referencia, tamaño, estilo y uso jugable; revisar si ya existe un recurso con licencia adecuada.
2. Elegir Blender manual/procedural o generación asistida según coste, control, tiempo y resultado; conservar procedencia y parámetros útiles.
3. Revisar la salida generada: silueta/anatomía, partes fusionadas o flotantes, topología, UV, materiales y texturas. Generación no equivale a asset listo para juego.
4. Con skills Blender: retopología/limpieza, rig y pesos, pruebas de deformación y clips. Mantener una fuente .blend editable. Para humanoides comprobar articulaciones y contacto de pies, sin asumir que un auto-rig basta.
5. Bake/export FBX del esqueleto deformante y clips; verificar escala/ejes y reimportación. Validar Avatar/animaciones/materiales URP dentro de Unity. No reconstruir escenas por scripts de setup.
6. Registrar proveedor, licencia, atribución, archivos, agente, pruebas ejecutadas y revisión del autor en ASSETS/Tests. Solo entonces considerar el asset integrado.

## Fuentes primarias consultadas

- [Tripo Platform](https://platform.tripo3d.ai/).
- [Meshy: planes](https://www.meshy.ai/pricing).
- [Tencent Hunyuan3D-2: requisitos y modelos](https://github.com/Tencent-Hunyuan/Hunyuan3D-2).
- [MCP for Blender](https://github.com/ahujasid/mcp-for-blender).

Configuración local Blender y catálogo: BLENDER_SETUP.md y SKILLS.md. Esta decisión no añade habilidades de juego, enemigos o misiones al GDD.


## 2026-11-03 - Assets propios y comprobación al iniciar

El autor prioriza crear assets propios para el proyecto, con Blender y posible apoyo de servicios de modelos/animación. No hay selección final de proveedores, assets o modalidad de grayboxing. Un MVP con recursos provisionales es posibilidad, no decisión aceptada. No se autoriza compra, consumo de créditos ni instalación por mencionar Mixamo, Motion o Tripo. La identidad exacta de «Motion» se aclara si se decide usar ese servicio. No se presume que una base externa modificada sea de autoría íntegramente propia: registrar procedencia y aportación del equipo.

Codex verificará Coplay cuando el autor indique empezar; cada agente comprobará su acceso solo cuando su encargo lo requiera y sin controlar la misma instancia simultáneamente. En esta tarea no se probó el puente ni se lanzó producción. MVP-02 cambia de elegir packs finales a proponer producción propia y opciones provisionales separadas; contratos siguen a cargo de Codex, sin necesitar otra decisión general del autor.
