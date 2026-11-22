# Blender: preparación compartida de assets

Fecha: 2026-10-29. Tarea SET-09. Instalación local en laptop autorizada por el autor para crear o adaptar modelos/animaciones cuando no se encuentre un recurso adecuado. No obliga a producir todo desde cero. Evidencia y límites en Tests/SET-09.md. El documento BLENDER_RESEARCH conserva la investigación previa.

## Versiones y alcance

- Blender 5.2.3 LTS, build e13b728c6880, verificado en laptop; no instalado ni actualizado por Codex.
- Servidor mcp-for-blender 2.2.6 instalado con uv, Python 3.12; addon distribuido por esa versión, versión interna 1.8, protocolo 15. Complemento y Rigify activados en preferencias del usuario.
- Conexión STDIO llamada blender configurada para Codex y Antigravity, preservando sus otras entradas y con respaldos locales ignorados. Endpoint Blender 127.0.0.1:9876, safe mode activo en clientes. Bibliotecas externas, generadores de pago y consentimiento de telemetría del addon desactivados en la consulta.
- Catorce skills Blender incorporadas a .agents/skills; total actual: 28 skills compartidas. Procedencia EL4CTEO/blender-skills, commit 71d031dab8bc6729504d11a78cbe91945401045f, MIT conservada en cada carpeta. Son comunitarias, adaptadas al proyecto, no oficiales Blender. Recursos y scripts se mantienen con sus guías.

## Skills instaladas

| Skill | Función |
| --- | --- |
| blender-core | Ejecución bpy, versiones y selección de guías |
| blender-scene-setup | Unidades, colecciones, nombres y organización |
| blender-hardsurface-modeling | Modelado de props y superficies rígidas |
| blender-sculpting | Esculpido orgánico y preparación de formas |
| blender-retopology-uv | Retopología, UV y densidad de texturas |
| blender-pbr-materials | Materiales PBR y mapas de textura |
| blender-texture-baking | Horneado de mapas high/low |
| blender-character-rigging | Rigify, esqueleto, pesos y deformaciones |
| blender-animation | Acciones, NLA, keyframes y bake |
| blender-game-optimization | Métricas y optimización de assets |
| blender-export-pipelines | Exportación FBX y verificación para Unity |
| blender-asset-qa | Comprobaciones geométricas y visuales |
| blender-lighting-lookdev | Iluminación y presentación para revisión |
| blender-rendering | Render y comprobación de salida |

Adaptaciones: preámbulo con AGENTS, archivo/instancia explícitos, fuentes editables, límite de alcance y revisión visual. Campo compatibility de blender-core movido fuera del frontmatter incompatible con quick_validate; requisito Blender 5.2+ permanece en el cuerpo. Símbolos decorativos retirados de prose de guías/referencias; scripts del proveedor conservados. El router aclara cuáles módulos upstream no se instalaron; no descargarlos automáticamente. No se añadieron weather, simulaciones, facial ni colecciones completas adicionales.

## Uso por los agentes

Para reproducir el acabado de Mission01 y revisar UV repetibles, atlas, materiales y superficies bajo la iluminación del juego, consultar [Revisión de producción](PRODUCTION_REVIEW.md).

Elegir blender-core y la guía específica por criterio, sin esperar invocación manual. Identificar primero Blender, versión, archivo y objetos; un agente modifica cada instancia/.blend a la vez. Guardar .blend editable, materiales/texturas y exportación explícita cuando corresponda. No vaciar ni reemplazar escenas abiertas ajenas. Preferir adaptar un asset con licencia adecuada cuando cumpla la necesidad. Mantener fuentes fuera de Game/Assets hasta decidir el destino y los patrones Git LFS del lote; exportaciones finales se importan por el flujo Unity preservando .meta.

Para humanoides: referencia y proporciones, topología/UV, rig y pesos, poses de esfuerzo, animación con contacto de pies, bake a esqueleto deformante, exportación FBX, Avatar y clips en Unity. Para props revisar silueta, escala, normales, materiales y colisiones cuando se implementen. No prometer calidad por un QA numérico: revisar vistas, wireframe y reproducción. Rigid Body es física distinta de rigging; Blender incluye herramientas de física, pero no fueron parte de la prueba de esta instalación.

Coplay sigue controlando Unity. El puente Blender es independiente. No se habilitaron Meshy/Tripo/Rodin ni otras cuentas, ni se instalaron paquetes Unity.

## Recarga y comprobación de la conexión

1. Guardar el trabajo y recargar Codex/Antigravity para cargar el servidor blender y las nuevas skills. No reiniciar Blender ni descartar su escena sin guardar por rutina: el addon ya funciona en la sesión actual.
2. Confirmar 28 skills de workspace y el servidor blender habilitado. Que el archivo esté configurado no demuestra una llamada nativa del chat.
3. Desde un chat nuevo, consultar estado del addon/escena por MCP, confirmar Blender 5.2.3 y archivo esperado, sin modificarlo. Verificado nativamente en Antigravity el 2026-11-02 (`get_addon_status` y `get_scene_info`; ver Tests/SET-09.md); Codex confirmó la conexión con `Ugeer_Medic.blend` abierto el 2026-11-22. [ART-UG-05](Tests/ART-UG-05.md).
4. Autoarranque del complemento verificado en laptop el 2026-11-02: al abrir una instancia limpia de Blender 5.2.3 LTS, `blender_mcp` inició automáticamente el listener en `127.0.0.1:9876`.

## Preparar otro equipo

Actualizar Git y las guías compartidas; comprobar Blender real compatible antes de instalar. No copiar rutas, cachés o configuraciones privadas de la laptop. Usar uv/Python locales y fijar mcp-for-blender==2.2.6, instalar el addon de la misma distribución y habilitar blender_mcp/Rigify en preferencias, conservando las existentes. Integrar solo una entrada blender en cada cliente, sin reemplazar archivos completos.

Configuración conceptual: command uvx; args --python 3.12 --from mcp-for-blender==2.2.6 mcp-for-blender; entorno BLENDER_HOST=127.0.0.1, BLENDER_PORT=9876, BLENDER_MCP_SAFE_MODE=1. Si uvx no se detecta usar su ruta local comprobada. No ejecutar un setup para todos los clientes cuando solo se autorizaron dos.

El instalador Windows puede fallar al imprimir caracteres no compatibles con una terminal cp1252 después de copiar el addon. Se resolvió usando Python con -X utf8 y verificando el archivo y protocolo, sin cambiar versiones. Si Blender ya estaba abierto, actualizar su ruta de addons antes de habilitar el módulo; no es motivo para reinstalar Blender.

## Fuentes

- [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), distribución 2.2.6.
- [Skills EL4CTEO, commit fijado](https://github.com/EL4CTEO/blender-skills/tree/71d031dab8bc6729504d11a78cbe91945401045f).
- [Rigify, manual oficial](https://docs.blender.org/manual/en/5.2/addons/rigify/index.html).

## Uso obligatorio de skills e IA 3D

AGENTS regla 14 exige blender-core y guías específicas para toda operación Blender, MCP o bpy/background. El autor confirmó que usaremos Tripo, Meshy y opciones como Hunyuan3D cuando aporten al asset. Flujo, costes/licencias y preparación pendiente en [GENERATIVE_ASSETS.md](GENERATIVE_ASSETS.md). La prueba SET-09 con proveedores desactivados sigue siendo evidencia histórica, no una prohibición de uso futuro; actualmente no hay claves/servicios generativos probados.
