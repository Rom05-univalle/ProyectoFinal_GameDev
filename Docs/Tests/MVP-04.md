# MVP-04 - Importación y retargeting inicial de maniquíes

Fecha: 2026-11-03. Codex. Fuente: entrega 155843f, preservada en ArtSource. Unity 6000.5.6f1 mediante Coplay, proyecto Game correcto y escena inicial guardada.

Se copiaron los dos FBX a Assets/_Project/Art/Characters y se importaron con ModelImporter Humanoid, CreateFromThisModel, sin importar clips inexistentes. Resultado real: Animator.avatar.isValid=true e isHuman=true para ambos. No se generaron modelos de nuevo. Materiales URP Lit grises propios, fuentes Blender conservadas. Unity generó .meta.

Se crearon diez clips provisionales propios editables (.anim), un controller y curvas de músculos Humanoid para idle, caminar, agachado, salto, esquiva, apuntado, ataque, recarga, curación y caída. Diez clips reportan isHumanMotion=true. No se presentan como animaciones finales. Movimiento continúa en controlador, applyRootMotion=false.

Prueba de muestreo de clip en editor: primer clip solo con brazos mostró desplazamiento vertical incorrecto; se corrigió añadiendo pose corporal de referencia y todos los músculos base. Muestra de pie derecho antes (0.10,0.09,-0.02), después (0.10,0.11,-0.01). Diferencia aproximada de dos centímetros: revisión jugable pendiente. Captura de Play de jugador y enemigos con controller en Evidence/MVP-PLAY-01/gameplay.png; no se atribuye fluidez por haber creado clips.

Importación/compilación terminaron. No errores propios de importación observados; Console conserva NoSubscription de Unity AI en las entradas de Play. Se documentan por separado los scripts de sesión/combat/escena aún en desarrollo. Pendiente: revisión humana de proporciones, pies y deformación durante todas las acciones, refinar movimiento agachado y clips de acciones. Estos maniquíes son contenido provisional para demostrar gameplay.


Seguimiento: añadido CrouchWalk Humanoid y estado correspondiente al controller, once clips en total. La comparación específica de marcha agachada y pies queda pendiente de revisión humana.
