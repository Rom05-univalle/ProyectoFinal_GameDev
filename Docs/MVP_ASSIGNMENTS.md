# Encargos iniciales del MVP

Archivo de los encargos iniciales. MVP-02B, MVP-02C y MVP-09A ya están entregados e integrados. Para nuevos encargos y modelos, usa [CHAT_HANDOFF](CHAT_HANDOFF.md) y [AGENT_EFFICIENCY](AGENT_EFFICIENCY.md).

Fecha: 2026-11-03. Fuente de alcance: GDD.md y MVP_PLAN.md. Documento de despacho; no implica que los agentes ya hayan empezado.

## Reparto revisado tras primeras entregas

MVP-02B y MVP-02C entregados en 756c20e/155843f, ambos ya en main. No reenviar sus prompts. Codex revisó guion y tres láminas de imágenes; los modelos siguen pendientes de validación Unity. Ahora Codex conserva Blender/modelado/MCP; Antigravity usa Gemini 3.8 Flash High para tareas menores sin editores, Sonnet 5.5 solo análisis corto difícil según cuota del autor. OpenCode/DeepSeek High recibirá un módulo puro con contrato y pruebas cuando estén listos; no otra transcripción documental como principal ahorro. Modelo/nivel y reglas antiiteración en AGENT_EFFICIENCY.md. No hay nuevo encargo despachado. Los prompts anteriores se conservan como historial.

## Inicio autorizado y encargo vigente

El autor ya pidió comenzar. Antigravity debe ejecutar **MVP-02C**, leyendo Docs/Tasks/MVP-02C.md, para crear maniquíes grises propios en Blender; el prompt de investigación MVP-02 conservado abajo ya no es la primera tarea. OpenCode conserva el prompt MVP-02B de este documento. Codex redactó contrato inicial en Docs/Contracts/MVP.md y creó Mission01_Blockout estática; control del checkout vuelve al autor tras el commit de esta entrega. Para misma raíz, ejecutar OpenCode y luego Antigravity secuencialmente; devolver sus commits para integrar antes de que Codex modifique de nuevo. No se enviaron encargos automáticamente.

## Reparto confirmado

| Agente / modelo solicitado | Responsabilidad |
| --- | --- |
| Codex | Complejidad alta: contratos, autoridad Fusion, controlador, combate/objetivos de red, integración, depuración y aceptación técnica. |
| Antigravity / Argon | Complejidad media: selección técnica de assets, módulos pequeños y presentación con contratos cerrados. No queda limitado a documentación. |
| OpenCode / DeepSeek | Tareas simples y mecánicas: tablas, transcripción de casos acordados, créditos/enlaces y datos pequeños con esquema cerrado. No decide arquitectura, diseño ni licencias ambiguas. |

Los modelos son preferencia del autor; no se ha comprobado su selección o disponibilidad en los otros clientes ni se han enviado mensajes a ellos. El autor transmite los encargos. Codex revisa resultados antes de integrarlos.

## Aclaración vigente sobre assets

El autor prioriza assets propios para el proyecto. MVP-02 propone cómo producirlos y qué alternativa provisional permitiría probar el MVP; no decide comprar/importar packs finales. Grayboxing puro o híbrido todavía son propuestas. No ejecutar generación, Blender ni créditos en esta tarea documental. Coplay se comprobará cuando el autor indique empezar; no en esta preparación.

## Qué puede empezar ahora

El alcance necesario para el primer incremento está aceptado (MVP-01 para preparación). No hace falta elegir habilidad, perk o economía ahora. MVP-01 completo conserva reglas de fases posteriores pendientes. Pueden ejecutarse estas tres tareas independientes, todas con dependencia solo de ese alcance:

| ID | Responsable | Entrega | Estado |
| --- | --- | --- | --- |
| MVP-02 | Antigravity | Docs/Assets/MVP_CANDIDATES.md | Encargo preparado, sin despachar. La investigación puede empezar; importación espera selección aprobada. |
| MVP-02B | OpenCode | Docs/Tests/MVP_MOVEMENT_CASES.md | Encargo preparado, sin despachar. Guion documental, no pruebas ejecutadas. |
| MVP-03 | Codex | Docs/Contracts/MVP.md | Pendiente. Necesita inspección dirigida del SDK y versiones instaladas; sin gameplay durante la redacción. |

El commit de referencia para las decisiones es a0231d3. Este documento y el MVP_PLAN actualizado deben estar presentes también en el checkout de cada agente. Ningún resultado posterior se considera integrado automáticamente.

## Ejecución sin solapamientos

En la misma carpeta, hacer los encargos secuencialmente: terminar, revisar, commit y devolver control antes del siguiente. Para ejecutarlos simultáneamente, usar ramas/checkouts separados, con estos archivos exclusivos; integrar por commit mediante Codex. No abrir tres agentes escribiendo sobre este mismo checkout. No se han creado worktrees en esta tarea.

Estos dos encargos de apoyo no usan Unity ni Blender, no descargan/importan assets, no instalan herramientas y no cambian gameplay. Codex conserva el control de escenas, prefabs, paquetes, ajustes y documentos centrales. Coplay sigue siendo el puente requerido; comprobar su acceso al proyecto correcto antes de implementar. Esta sesión no dispone actualmente de las herramientas Unity MCP y no se ha probado el editor; eso no bloquea estos encargos documentales.

Cada agente comprobará Git al iniciar, leerá AGENTS, Caveman, STATE, H0 de CHECKLISTS y este encargo. Consultará solamente fuentes pertinentes y skills necesarias. Nunca afirmará haber jugado o compilado por redactar una tabla. Entrega final: commit, archivos, comprobaciones y pendientes. Si surge una decisión fuera del contrato, anotarla para Codex; no extender el encargo.

## Prompt para Antigravity / Argon

```text
Trabaja como apoyo de ProyectoFinal_GameDev. Tarea MVP-02: propuesta de producción de assets propios y alternativas provisionales para el primer incremento. Usa Argon si está disponible; si no, informa qué modelo usas. Lee AGENTS.md, .agents/skills/caveman/SKILL.md, Docs/STATE.md, H0 de Docs/CHECKLISTS.md y Docs/MVP_ASSIGNMENTS.md. Comprueba Git antes de editar. Alcance aceptado en a0231d3 y documentos actuales; no necesitas que MVP-03 termine para investigar candidatos.

Único archivo editable: Docs/Assets/MVP_CANDIDATES.md. No edites STATE, GDD, CHECKLISTS, referencias existentes ni Game/. No uses Unity o Blender, no descargues, compres, generes ni instales nada. Para trabajo simultáneo necesitas checkout separado; de otro modo espera transferencia de control del checkout.

Lee gamedev-visual-review y unity-animator para evaluar coherencia visual y cobertura de clips. Fuentes: secciones 4, 6, 7 y 10 del GDD, y Docs/References/Visual/README.md. Busca fuentes originales del proveedor y verifica condiciones actuales. No des por hecho compatibilidad URP o licencia por una captura de tienda.

Salida: plan breve de producción propia en Blender (entorno modular/puerta/props y humanoides), distinguiendo trabajo del equipo, posibles bases externas y clips. No presentes packs de terceros como assets finales decididos. Compara una opción provisional híbrida con grayboxing puro, sin seleccionar ninguna por el autor. Como alternativas provisionales, máximo dos combinaciones viables de humanoide y animaciones para caminar/correr/agacharse/saltar/esquiva corta/apuntar/disparar/recargar/machete. Añade un entorno industrial modular y un infectado humanoide lento/resistente candidatos. Dirección semirrealista, proporciones humanas y detalle moderado. No se exige un pack que contenga todo: enumera explícitamente clips/elementos faltantes.

Por candidato incluye URL original, autor, licencia y fuente exacta de condiciones, precio observado/fecha o gratuito, restricciones conocidas, formato, rig/Avatar y compatibilidad URP demostrada o pendiente. Incluye referencias candidatas de pistola/fusil/machete si el pack no los contiene, sin ampliar el catálogo. Identifica incertidumbres; no inventes verificaciones de importación. Recomienda una ruta de producción y una alternativa provisional, con motivos breves y trabajo de adaptación. La decisión queda con el autor. Si solo encuentras parte, entrega el faltante claro. Pago/descarga/selección requieren revisión del autor; este encargo solo investiga.

Aceptación: se puede decidir qué importar y qué clips faltan sin repetir la búsqueda completa. Comprueba que URLs/condiciones soportan lo escrito y revisa tu diff. Haz commit solo de tu archivo. Devuelve commit, candidatos recomendados, licencias/costes y bloqueos. No ejecutes pruebas Unity ni declares assets listos para producción.
```

## Prompt para OpenCode / DeepSeek

```text
Trabaja como apoyo de ProyectoFinal_GameDev. Tarea MVP-02B: convertir los casos de movimiento ya definidos en un guion manual. Usa DeepSeek seleccionado por el autor; no cambies proveedor o modalidad por tu cuenta. Lee AGENTS.md, .agents/skills/caveman/SKILL.md, Docs/STATE.md, H0 de Docs/CHECKLISTS.md y Docs/MVP_ASSIGNMENTS.md. Comprueba Git antes de editar. Dependencia: alcance aceptado en a0231d3 y documentos actuales; no depende de los assets ni de MVP-03 para esta redacción.

Único archivo editable: Docs/Tests/MVP_MOVEMENT_CASES.md. No edites otros archivos ni Game/. No uses Unity/Blender, no instales nada, no investigues diseño ni hagas búsquedas externas. Para trabajo simultáneo usa checkout separado; en la misma carpeta espera transferencia explícita.

Transcribe estos casos a una tabla: ID estable, preparación, pasos, resultado esperado, ejecución pendiente. No añadas resultados observados ni casillas aprobadas.
1. WASD mueve al jugador local y el ratón controla su cámara.
2. Correr consume stamina; caminar no la consume.
3. Agacharse reduce altura; no puede levantarse bajo techo bajo.
4. Salto/aterrizaje mantienen colisiones sin atravesar paredes.
5. Esquiva corta consume stamina y cancela recarga.
6. Protección de esquiva reduce parcialmente daño: porcentaje y ventana pendientes de balance, sin inventarlos.
7. Correr/esquivar no se ejecutan sin stamina suficiente.
8. Stamina regenera tras pausa sin correr/esquivar/atacar; duración/cantidad pendientes.
9. Machete sin stamina permite golpes más lentos y débiles.
10. Apuntar acerca suavemente cámara al hombro; soltar devuelve encuadre normal.
11. Cámara ante pared y arma obstruida no permiten ver/disparar a través del obstáculo.
12. Con dos clientes cada uno controla solo su jugador y cámara; acciones visibles en el compañero. Prueba futura en dos procesos, no obligatoria para la presentación individual.

Consulta GDD secciones 4 y 7 para usar sus términos. Cifras y teclas no cerradas se marcan pendientes; no las inventes. El guion debe poder ejecutarse después de implementar; ahora no hay gameplay propio para aprobarlo. Incluye nota de prueba humana de respuesta, encuadre y animaciones, sin afirmar calidad por compilación.

Aceptación: doce casos completos, sin decisiones añadidas ni pruebas ficticias. Revisa numeración y diff, ejecuta git diff --check sobre tu archivo y haz commit solo de ese archivo. Devuelve commit, ruta y pendientes. No actualices documentos centrales.
```

## Próximos encargos técnicos

MVP-03 fija nombres, rutas por funcionalidad, interfaces exactas y autoridad usando Fusion instalado. Codex comprobará que los productores y consumidores coincidan y concretará estados de stamina, equipo, curación, misión y sesión. Esas firmas aún no existen: no dar código de equipo/UI a otro agente antes de cerrarlas.

Después Codex subdivide MVP-08 en arma/disparo, daño/salud, enemigo, machete y botiquín con rutas y pruebas propias. Antigravity puede recibir esos módulos de complejidad media cuando se separen de la autoridad/red y se definan contratos. OpenCode puede llenar datos y créditos con esquema/fuentes ya revisados. La dependencia de MVP-17 sobre UI no impide el encargo independiente MVP-02B preparado aquí.

Decisiones posteriores, sin bloquear preparación: valores de balance, uso/cancelación/capacidad de botiquines antes de su módulo, guion/corte de cinemáticas, derrota cooperativa y progresión aplazada. Assets y licencias se aprueban antes de importar. Una build completa requiere integrar y probar, no solo terminar estos documentos.

## Revisión de preparación

Comprobación documental de Codex: 19 IDs únicos en MVP_PLAN, todas las dependencias hacia filas anteriores; enlaces Markdown locales de plan, encargos, estado y handoff existentes. Rutas de los dos apoyos sin solapamiento y resultados separados de pruebas ejecutadas. git diff --check sin errores. No se ejecutó Unity ni se comprobó disponibilidad de los modelos externos. GDD/PDF permanecen sin cambios porque esta tarea organiza trabajo, no altera diseño.
