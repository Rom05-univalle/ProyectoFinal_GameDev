# Estado actual

**24 de noviembre de 2026.** Los cuatro árboles, las compras por puntos, los resultados por etapa y la reanimación están integrados en «Abrir paso» (`13cad27`, `40f4929`). Dos procesos confirmaron la reanimación y los puntos individuales por etapa. La aceptación del balance corresponde a la prueba jugada. [Pruebas de progresión](Tests/CLASS-PROGRESSION-02.md). La revisión gráfica de Clases y Opciones tiene [capturas en Play Mode](Tests/UI-CLASES-03.md).

**Prioridad inmediata antes de nuevos escenarios (`CHAR-POLISH-01`):** por indicación del autor, antes de integrar o construir nuevos escenarios se deben resolver tres ajustes en personajes y animación: (1) eliminar el rebote/vaivén lateral de la cabeza al correr con arma en `WeaponGrip.cs` (observado en Fusilero y Bombero; revisar los 4 operadores), (2) rehacer el aspecto de Médico/Ugeer para que coincida con su retrato actual en juego (`operador-1.jpg`: pelo recogido bajo casco, gafas balísticas claras y camiseta sin mangas gris con portaplacas y tijeras médicas) y (3) mejorar la escultura de cabeza y rostro de Granadero alineada a `operador-0.jpg`. Plan detallado en [CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md).

**Avance aislado de entornos (`CAMPAIGN-ENV-01` Fase 2A):** producidos y validados en Blender 5.2.3 LTS (`qa_check.py --profile game`: `0` errores en todos los objetos) `Hero_InsertionHeli.blend`/`fbx` (`9.668` tris, 4 partes animables, PBR `2048 × 2048`), `IndustrialProps_Kit.blend` (`9` props héroe en `Prop_*.fbx`, atlas PBR `2048 × 2048` + Vertex Color `Col`), el shader `EnvironmentWearLit.shader` (URP 17.5.0) y el perfil `VP_Industrial.asset` (ACES/Bloom/SplitToning/Vignette). Su compilación final en Unity e integración en `Mission01.unity` quedan en espera hasta cerrar [CHAR-POLISH-01](Tasks/CHAR-POLISH-01.md). Ver [CAMPAIGN-ENV-01](Tasks/CAMPAIGN-ENV-01.md).

Actualizado el 2026-11-23, America/La_Paz. **ART-UG-06 (Médico / Ugeer)** completa la renovación integral del último personaje pendiente en el estándar actual: escultura femenina atlética desde cero (`1,760 m`), anatomía continua de rostro/cuello/hombros/abdomen, visor balístico ámbar translúcido (`Ugeer_Visor`), vendas 3D en antebrazos, pantalón MultiCam definido, botas tácticas coyote esculpidas con tacos y cordones reales, seis mapas PBR `2048 × 2048`, `Ugeer_MedicAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`) y `Visual Ugeer` reconstruido desempaquetado en `Player.prefab` (`+Z`, `bindHeadYawCorrection = 0`, `macheteGuardLift = 45`). Con **ART-UG-06** (primera valoración visual positiva del autor en `8316549`), los cuatro operadores (`Granadero` `ART-GR-03`, `Médico/Ugeer` `ART-UG-06`, `Fusilero` `ART-RF-02` y `Bombero` `ART-FF-03`) quedan al mismo nivel de acabado artístico, PBR 2048 px, botas esculpidas y rig unificado `+Z`. Por dirección del autor, el próximo foco inmediato pasa a completar los árboles de habilidades de las cuatro clases, fijar precios y monedas por clase, y remodelar la UI de Clases/Mejoras y menús al estilo nodos circulares con icono de World War Z ([REF-09](References/Visual/REF-09-wwz-clases.png), [REF-11](References/Visual/REF-11-wwz-compra-perks.png)), además de la aceptación jugable en misión. H1 sigue activo para aceptación de la base jugable. H2 y H4 tienen trabajo implementado y validación parcial. La entrega académica está prevista para el 1 de diciembre de 2026. [Evidencia ART-UG-06](Tests/ART-UG-06.md) · [Evidencia ART-GR-03](Tests/ART-GR-03.md) · [Evidencia ART-RF-02](Tests/ART-RF-02.md).

## Instalado

Unity 6000.5.6f1, URP 17.5.0, Fusion 2.1.3 Build 2390, Cinemachine 3.1.7, Animation Rigging 1.4.1, Blender 5.2.3 y Coplay 10.3.0 se documentaron previamente. Ver [SETUP](SETUP.md), [TOOLS](TOOLS.md) y las pruebas SET. La disponibilidad del MCP debe comprobarse en la sesión cuando haga falta.

## Implementado

- **Fusilero** (`Technician = 2`) tiene escultura, botas, PBR `2048 × 2048` y rig `+Z` con Avatar Humanoid regenerado (`51` huesos mapeados). La guardia del machete se elevó en `Visual Rifleman`. Play Mode cubrió armas, cura, locomoción, recarga, voltereta y regresión del elenco. [ART-RF-02](Tests/ART-RF-02.md).

- **Médico / Ugeer** (`OperatorClass.Medic = 1`) cuenta con remodelado integral desde cero en `ART-UG-06` (`1,760 m`, `72.336` triángulos cuerpo + `1.040` visor, `ugeer_sculpt.py`/`ugeer_boot.py`/`export_ugeer.py`), melena larga en capas bajo el casco, cuello estilizado continuo, polera táctica ajustada con cuello redondo acanalado y mangas cortas sobre abdomen descubierto (unión hombro-manga cerrada en toda pose), rostro asiático femenino refinado con detalle calibrado y `UG_RestMask`, visor translúcido naranja/ámbar (`M_Ugeer_Visor`), vendas 3D en relieve, MultiCam definido, botas tácticas coyote con tacos/cordones, `6` mapas PBR `2048 × 2048` Cycles CPU (`qa_check.py`: `0` errores en cuerpo y visor), `Ugeer_MedicAvatar` regenerado (`Chest -> Chest`, `maxPosDiff = 0,000000`), `Visual Ugeer` reconstruido desempaquetado en `Player.prefab` (`bindHeadYawCorrection = 0`, `macheteGuardLift = 45`, conservación del agarre `0,86` de pistola de `ART-UG-05`), validado en Play Mode con todas las armas, `Dodge` (6 tiempos), `Heal` y regresión de los 4 operadores. [ART-UG-06](Tests/ART-UG-06.md) · [ART-UG-05](Tests/ART-UG-05.md) · [ART-UG-04](Tests/ART-UG-04.md).

- **Bombero** (`Scout = 3`) tiene escultura y botas de trabajo, pesos continuos en cintura, PBR `2048 × 2048` y rig `+Z`. Se revisaron en Play Mode el hacha de rescate a dos manos, los agarres y la locomoción, incluido el barrido al incorporarse de la voltereta. [ART-FF-03](Tests/ART-FF-03.md).

- GR-ABILITY-01 integra una granada lanzable de Granadero con modelo editable, pose, arco, rebote, explosión y HUD. Los cuatro niveles se compran en orden con su saldo. La habilidad restaura cargas y reposición en checkpoint normal y el equipo inicial al reiniciar en difícil. La primera pasada de economía paga 150 y 225 monedas por éxito según dificultad. Ver resultados y pasos de prueba en [GR-ABILITY-01](Tests/GR-ABILITY-01.md).

- **Granadero** (`Combatant = 0`) está renovado con escultura atlética (`1,862 m`), botas de combate esculpidas, pesos continuos 360° en cintura/equipo, PBR `2048 × 2048` y rig migrado a `+Z` con `GrenadierAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`), `Visual Grenadier` desempaquetado (`bindHeadYawCorrection = 0`, `macheteGuardLift = 45`) y `GR-ABILITY-01` intacta. Play Mode cubrió armas, granada (`Q`), cura (`H`), locomoción, recarga, voltereta y regresión del elenco. [ART-GR-03](Tests/ART-GR-03.md) · [ART-GR-01](Tests/ART-GR-01.md) · [ART-GR-02](Tests/ART-GR-02.md).

- Operaciones, Preparación, Clases y Sala tienen pantallas independientes. La imagen de ciudad queda en la portada. Clases guarda la elección para campaña individual. El primer ciclo de Médico guarda créditos y «Reserva de emergencia», que da un botiquín al iniciar. [UI-CLASS-01](Tests/UI-CLASS-01.md).

- La preparación cooperativa abre una sala con código y cuatro plazas. Muestra clase exclusiva y estado listo. El anfitrión inicia «Abrir paso» con los presentes listos. Se probó con dos procesos en laptop, incluida la reconexión y el rechazo tras iniciar. Quedan cuatro participantes simultáneos, equipos separados y la aceptación jugada del nivel. [NET-02A](Tests/NET-02A.md).

- MainMenu ofrece campaña individual y cooperativa, selector de niveles y preparación. Nivel 1 «Abrir paso» es jugable. Nivel 2 figura en desarrollo. La ficha y la carga muestran el patio actual. [POLISH-01](Tests/POLISH-01.md) · [UI-COVER-01](Tests/UI-COVER-01.md).
- Mission01 recorre acceso industrial, bombas de la galería y patio de evacuación. Tiene intro y cierre subtitulados, checkpoints y resultado. En normal recupera la instantánea de equipo, recursos y posición al alcanzar el checkpoint. En difícil reinicia. Consulta [NIVEL1-02](Tests/NIVEL1-02.md).
- Locomoción, voltereta, cámara al hombro y fuego alineado. Los infectados tienen entradas filtradas, locomoción, ataques alternados y reacción a impactos. Los refuerzos adaptan el ritmo a la salud del equipo y a la etapa. En defensa, el cupo simultáneo es de cinco, ocho o diez según presión. [ENV-02](Tests/ENV-02.md).
- Dos espacios. Granadero, Médico y Fusilero empiezan con pistola y machete. Bombero empieza con pistola y hacha de rescate equipada. Fusil y bate se recogen en el mapa. Pistola, machete, bate y hacha son Tier 1. El fusil es Tier 2. E usa estaciones y G despliega una caja de munición. El HUD distingue arma, tier, espacios y reservas. La cabeza recibe daño adicional y el bate empuja y aturde más que el machete. Consulta [MVP-GEAR-02](Tests/MVP-GEAR-02.md) · [Equipo de Bombero](Tests/ART-FF-01.md).
- La autoridad admite un arma Tier 2 por jugador y el HUD indica qué espacio usar para cambiarla. El bate hace 30 de daño con stamina y 15 sin ella, con transiciones de animación más largas y empuje que desacelera. Ver [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Fuentes editables de modelos, entorno y props en ArtSource. Unity importa FBX, materiales y texturas propios. Los clips Quaternius y fuentes Barlow están acreditados en [ASSETS](ASSETS.md).
- AUDIO-01A integra ambiente continuo entre menú, carga y misión, maquinaria de bombas, tensión de defensa, interfaz, combate, movimiento e infectados. Mezclador con niveles separados expuestos para futuras opciones. Ver [AUDIO-01A](Tests/AUDIO-01A.md).
- El prefab del Infectado Común usa tres variantes visuales, un Avatar Humanoid y clips adaptados de Quaternius. La apariencia se elige con el ID de Fusion. Ver [INFECTADO-01](Tests/INFECTADO-01.md) para la validación parcial y lo que falta en Play Mode.
- Las tres variantes tienen relieves de ropa y hongos, atlas PBR de 2048 × 2048 y material URP compartido. El acabado se probó en la galería de Mission01 sobre la revisión que integra audio y UI carmesí. Falta la aceptación visual del autor y medir rendimiento comparativo. Ver [INFECTADO-02](Tests/INFECTADO-02.md).

## Validado y pendiente

Las primeras integraciones de [Bombero](Tests/ART-FF-01.md) y [Fusilero](Tests/ART-RF-01.md) tienen pruebas cooperativas de dos procesos. En Fusilero quedó pendiente revisar desde la ventana remota. Esas pruebas corresponden a las versiones anteriores a las renovaciones visuales. Las primeras revisiones de Médico se conservan en [ART-UG-02](Tests/ART-UG-02.md) y [ART-UG-03](Tests/ART-UG-03.md).

- MIS-AV-01 tiene una comprobación individual en Play Mode de fracaso, checkpoint, reinicio difícil, evacuación sellada, resultados y vuelta a MainMenu. Se midió una vista fija del patio con diez infectados en laptop. Sigue abierta la aceptación jugada de la ruta y el perfilado a 1080p en ambos equipos. [Registro y protocolo](Tests/MIS-AV-01-QA.md).

- En la misma revisión, un anfitrión en Play Mode y un cliente Windows compartieron defensas y sellado en la laptop. Se verificó un disparo del cliente con munición independiente. Quedan teclado remoto, resultados y regreso de ambos, avisos de búfer de Fusion y prueba en PC y laptop separados. [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md).

- AUDIO-01B incorpora pisadas espaciales de infectados, música original de menú y defensa, ambiente más discreto y hover seco. Los disparos no cambian la animación base del infectado vivo y tienen una reacción breve de torso. Ver [AUDIO-01B](Tests/AUDIO-01B.md).

- UI-FLOW-02 unifica botones de portada, preparación, pausa y resultados. El menú de misión ofrece resumen, guía de controles y una entrada Configurar pendiente. La intro muestra «Abrir paso». El HUD identifica el tier en ambas ranuras y conserva el aviso de límite Tier 2. Ver [UI-FLOW-02](Tests/UI-FLOW-02.md).

Las pruebas dirigidas en Play Mode cubren etapas, reintentos, interfaz, equipo, impactos, fogonazo y las 29 entradas en NavMesh. Con dos procesos en laptop se comprobaron casos de reposición desde el host, presión adaptativa y sellado de evacuación. Las builds locales corresponden a las revisiones indicadas en sus registros. [RECENT_WORK](RECENT_WORK.md).

Quedan pendientes la escucha y balance de audio del autor, la prueba de sus señales en dos clientes, una partida completa del autor, cronometraje de 10–15 minutos, balance, aceptación de controles y animaciones en la ruta completa, cooperación observada desde ambos jugadores y conexión PC/laptop. El panel de equipo en misión sigue pendiente. Opciones de audio/cámara y reanimación se integraron el 24 de noviembre. Tier 3, rúbrica y alcance final de contenido siguen abiertos. Ver [DECISIONS](DECISIONS.md) y [CHECKLISTS](CHECKLISTS.md).

## Continuación

- 2026-11-23. Los cuatro personajes (`Granadero` `ART-GR-03`, `Médico/Ugeer` `ART-UG-06`, `Fusilero` `ART-RF-02` y `Bombero` `ART-FF-03`) quedan al mismo estándar desde cero de `CHARACTER_PIPELINE.md` (escultura anatómica nueva, botas con tacos/cordones, pesos 360° en cintura, PBR `2048 × 2048`, rig `+Z` y `bindHeadYawCorrection = 0`), conservando `Granadero` sus cuatro niveles de granadas (`GR-ABILITY-01`, pagos de prueba 150 normal / 225 difícil). Próximo objetivo: cerrar los árboles de habilidades completos de las cuatro clases (`Granadero`, `Médico`, `Fusilero`, `Bombero`), fijar precios definitivos y monedas por clase, remodelar la UI de Clases/Mejoras y menús al estilo nodos circulares con icono de World War Z (iconos propios según [Referencias WWZ](References/Visual/README.md)), y completar la aceptación jugable del elenco y de «Abrir paso» (individual y cooperativa). [CLASS-PROGRESSION-01](Tasks/CLASS-PROGRESSION-01.md) · [POLISH-NEXT](Tasks/POLISH-NEXT.md).

- ENV-05 integra grietas con pavimento fracturado, raíces y hongos de repisa en las 29 entradas de infectados. Añade hiedra y helechos junto a fachadas. [Pruebas y capturas](Tests/ENV-05.md).

- ENV-04 añade vegetación en los bordes de Mission01, un fogonazo en las armas de fuego y el sellado de la salida antes de resultados. [Pruebas](Tests/ENV-04.md). Quedan por decidir el tratamiento de sangre y el enlace narrativo con la segunda misión.

- Las observaciones del autor y la forma de evitar regresiones se reúnen en [Revisión de producción](PRODUCTION_REVIEW.md) y [Cinemáticas](CINEMATICS.md).

- ENV-03 reemplaza los mapas con diagonales, añade cerrojos e indicadores a los portones, ajusta el rombo durante las defensas y despeja la estación de munición de la galería. [Pruebas](Tests/ENV-03.md).

- UI-COVER-01 renueva la imagen de preparación y carga de «Abrir paso» con una toma del patio de ENV-02 a 2560 × 1440. [Prueba](Tests/UI-COVER-01.md).

- ENV-02 refuerza los cierres de Mission01, diferencia el acceso de la galería y el patio, y corrige el foco al mostrar resultados. Los infectados tienen refuerzos durante el recorrido y defensas ajustadas por salud del equipo. [Pruebas y capturas](Tests/ENV-02.md).

- ENV-01 amplía el entorno de «Abrir paso» con distrito industrial, terreno continuo, cubierta de acceso, vegetación, cielo cubierto y límites físicos. Las líneas de guía dejan de verse y el rombo permanece como guía. [Pruebas y capturas](Tests/ENV-01.md).

- Mission01 usa un rombo carmesí en el HUD para localizar el objetivo activo. Se retiraron los ocho letreros flotantes. [UI-OBJECTIVE-01](Tests/UI-OBJECTIVE-01.md).

- POLISH-01 integra selector de niveles, pausa translúcida y reacción breve del jugador al daño. Nivel 1 disponible y Nivel 2 visible en desarrollo. Consulta [pruebas](Tests/POLISH-01.md) y [decisiones pendientes](Tasks/POLISH-NEXT.md).

La escucha del autor de AUDIO-01B dejó aprobados el hover y la música del menú. AUDIO-01C renovó clics, voces, disparos e impactos y ligó las pisadas de caminata y carrera al Animator. Quedan la escucha y la prueba jugada de sincronía. [AUDIO-01C](Tests/AUDIO-01C.md).

Para jugar, abrir MainMenu y seguir [MVP_RESUME](MVP_RESUME.md). Para otro chat, copiar el prompt de [CHAT_HANDOFF](CHAT_HANDOFF.md). Codex integra y controla Unity. El reparto, los entregables ya integrados y las preferencias por modelo se consultan en [AGENT_EFFICIENCY](AGENT_EFFICIENCY.md) y [RECENT_WORK](RECENT_WORK.md).
