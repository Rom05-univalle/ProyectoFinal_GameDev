# Blender para agentes: investigación inicial

Fecha: 2026-10-29. Estado: opciones investigadas, no instaladas ni probadas. No es una decisión de cambiar el pipeline ni una garantía artística. La petición actual es buscar herramientas/skills.

## Puente recomendado para evaluar

[MCP for Blender, ahujasid](https://github.com/ahujasid/mcp-for-blender), MIT, commit observado `992233bb258975a05eec8b5691465c50c2831e34`. El README declara integración con Codex y Antigravity, ejecución de Python, inspección de escena y vistas múltiples/frames para revisión. Es comunitario, no oficial Blender. El paquete actual se llama mcp-for-blender; blender-mcp es el nombre anterior. Antes de instalar, fijar versión y revisar addon/servidor/configuración, conservar otras conexiones y trabajar en loopback. No ejecutar instaladores remotos por rutina ni habilitar servicios generativos de pago sin necesidad.

Un agente modifica una instancia/archivo Blender a la vez, igual que Unity. Conectar ambos clientes no permite escritura concurrente. Coplay sigue siendo el puente de Unity: un MCP de Blender cubre otra aplicación y no lo sustituye. Se puede evaluar también Blender en modo background mediante scripts bpy, sin MCP, para tareas reproducibles; la inspección visual sigue siendo necesaria.

El pack RobLe3 menciona un MCP de Blender Lab como alternativa oficial. No se logró consultar su página primaria en esta investigación, así que no se confirma disponibilidad, compatibilidad ni se lo selecciona solo por esa mención.

## Skills candidatas

### EL4CTEO/blender-skills

[Repositorio](https://github.com/EL4CTEO/blender-skills), MIT, commit observado `71d031dab8bc6729504d11a78cbe91945401045f`. Declara Blender 5.2 LTS o superior y ejecución MCP o background. Revisados README e instrucciones core, rigging, animación y exportación; no se ejecutaron ni auditaron todos sus scripts.

Subconjunto pertinente para evaluar, no colección entera por defecto:

- blender-core: ejecución bpy, versiones y selección de guías.
- blender-hardsurface-modeling: props, piezas y geometría rígida.
- blender-retopology-uv y blender-pbr-materials: topología, UV y materiales.
- blender-character-rigging: armatures, Rigify, pesos y pruebas de deformación.
- blender-animation: acciones, NLA, keyframes, retargeting y bake de IK/constraints.
- blender-export-pipelines: FBX/Humanoid para Unity y comprobación tras exportar.
- blender-asset-qa: validación geométrica y revisión visual.

No instalar hasta comprobar versión local Blender, dependencias compartidas, scripts y adaptación a AGENTS. Conservar licencia y recursos relacionados. Las cifras de calidad del proveedor son afirmaciones del proveedor; no pruebas de este proyecto.

### RobLe3/cc-blender-skill

[Repositorio](https://github.com/RobLe3/cc-blender-skill), MIT, commit observado `a2634b588e80265e796aa53f8ab178d75105c2af`. Alternativa Blender 5.x con modelado, materiales, animación, exportación y animation-quality-gate. El propio README distingue corrección técnica de refinamiento artístico y reconoce límites en caras humanas desde primitivas. Evaluar frente al anterior; no instalar ambos stacks completos por solapamiento.

## Herramientas de rigging y criterio de calidad

[Rigify, manual oficial](https://docs.blender.org/manual/en/5.2/addons/rigify/index.html), es candidato para generar controles de un rig humanoide; no crea automáticamente buena anatomía, topología, pesos o actuación. Antes de adoptarlo, confirmar extensión y versión Blender, ajustar metarig al personaje y comprobar deformación. Para Unity exportar el esqueleto deformante y animación horneada, sin asumir que constraints/controladores viajan al motor.

Para personajes principales conviene partir de un humanoide con rig y licencia adecuados y hacer ajustes verificados; modelar/animar todo desde cero debe justificarse por tiempo y resultado. Los agentes pueden producir props y variantes, preparar UV/materiales, corregir rigs y editar animaciones; tener MCP/skills no garantiza calidad profesional de personajes o movimiento.

## Prueba piloto antes de adoptar

1. Confirmar versión/ruta real de Blender en ambos equipos. No se detectó blender en PATH ni en la carpeta habitual Program Files/Blender Foundation de esta laptop; no es una búsqueda exhaustiva ni prueba de ausencia total.
2. Instalar/configurar solo el puente elegido y un subconjunto revisado de skills cuando se solicite la preparación; conservar otras conexiones. Registrar descubrimiento por cliente.
3. Producir un prop pequeño: referencia, .blend editable, UV/materiales, exportación FBX y revisión en URP.
4. Con humanoide autorizado: comprobar rig, pesos en hombros/codos/rodillas, un idle y caminar, bake y Avatar Humanoid de Unity. Verificar escala/ejes, clips, root motion y reimportación.
5. Revisar silueta desde varios ángulos, wireframe, deformaciones y animación completa. Medir tris/materiales/texturas sin fijar presupuesto arbitrario; revisar dentro de Unity y con el autor.

No se instaló Blender, MCP ni skills nuevas. El catálogo de plugins consultado no devolvió resultados para Blender; no se confundió esa búsqueda con la inexistencia de herramientas externas. No hay herramientas Blender expuestas en este turno. Instalación en Antigravity, archivos generados, calidad de modelos y round-trip Unity siguen sin probar.

Actualización posterior: el autor autorizó instalar; preparación local de laptop realizada y documentada en BLENDER_SETUP.md y Tests/SET-09.md. Este archivo conserva hallazgos previos, no el estado operativo actual.
