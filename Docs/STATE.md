# Estado actual

Actualizado el 2026-11-22, America/La_Paz. **ART-RF-02 (Fusilero)** integra la escultura robusta, botas con tacos y cordones, seis mapas PBR 2048 × 2048, rig +Z con Avatar regenerado (`51` huesos, `Chest -> Chest`) y `Visual Rifleman` reconstruido desempaquetado en `Player.prefab`, sobre la integración previa de **ART-UG-04/ART-UG-05 (Médico)**. Queda la aceptación artística y jugable del autor para ambos personajes. H1 sigue activo para aceptación de la base jugable. H2 y H4 tienen trabajo implementado y validación parcial. La entrega académica está prevista para el 1 de diciembre de 2026. [Evidencia ART-RF-02](Tests/ART-RF-02.md) · [Evidencia ART-UG-04](Tests/ART-UG-04.md).

## Instalado

Unity 6000.5.6f1, URP 17.5.0, Fusion 2.1.3 Build 2390, Cinemachine 3.1.7, Animation Rigging 1.4.1, Blender 5.2.3 y Coplay 10.3.0 se documentaron previamente. Ver [SETUP](SETUP.md), [TOOLS](TOOLS.md) y las pruebas SET. La disponibilidad del MCP debe comprobarse en la sesión cuando haga falta.

## Implementado

- ART-RF-02 renueva integralmente a **Fusilero** (`Rifleman`, `OperatorClass.Technician = 2`): escultura robusta de 1,862 m fiel a las tres láminas (rostro calvo con gafas tácticas, jersey grafito `#12` sobre camiseta blanca, tatuajes tribales polinesios en ambos brazos, reloj, 2+2 portacargadores, cuchillo, cadena, riñonera lumbar con correas y botas militares de caña alta con tacos y cordones), pesos 360° continuos en cintura (`Hips -> Spine -> Chest`), 6 mapas PBR `2048 × 2048` en Cycles CPU (`qa_check.py --profile game`: `0` errores, `49.416` triángulos), FBX `+Z` con `RiflemanAvatar` regenerado (`51` huesos, `Chest -> Chest`, `maxPosDiff = 0,000000`) y `Visual Rifleman` reconstruido desempaquetado en `Player.prefab` (`MannequinGameplay`, `bindHeadYawCorrection = 0`, `macheteGuardLift = 45` con punta del machete a `+36,9°` en `Idle`/`Crouch` y `+31,1°` en `Run` y bate a `+59,3°`/`+42,8°`, sockets en espacio de palma). Validado en Play Mode (`Mission01`, `0` errores Console, sin build Windows) en `Pistol`, `Rifle`, `Bat`, `Machete`, `Heal`, `Crouch`, `CrouchWalk`, `Run`, `Reload`, `Dodge` (6 tiempos) y regresión de los 4 operadores. Queda la aceptación artística y jugable del autor. [ART-RF-02](Tests/ART-RF-02.md).

- ART-UG-05 afina los agarres de Médico. El machete apunta en diagonal ascendente, la pistola encaja más arriba en el guante y el bate conserva su guardia. Se verificó en Play Mode. Coplay retomó la sesión tras un cierre de WebSocket. Blender MCP respondió. [ART-UG-05](Tests/ART-UG-05.md).

- ART-UG-04 actualiza solo a `Ugeer` (`OperatorClass.Medic = 1`). La malla de 1,767 m conserva el abdomen visible y usa un gradiente continuo en la cintura. Blender verificó escala, suelo, UV, geometría y pesos con cero errores. Unity usa `Chest → Chest`, `MannequinGameplay` y sockets calibrados en palma. Se revisaron el modelo, armas, poses y botiquín en `Mission01`. [ART-UG-04](Tests/ART-UG-04.md).

- ART-FF-03 completa e integra la mejora integral de **Bombero** (`Scout = 3`): escultura PBR 2048 px y botas esculpidas reales, suavizado 360° de pesos lumbares/abdominales (`4514` vértices, `qa_check.py`: `0` errores), reconstrucción de `Visual Firefighter` en `Player.prefab` (`bindHeadYawCorrection = 0`, `MannequinGameplay.controller`, sockets calibrados en espacio de palma, `PrimaryGrip`/`SupportGrip`), agachado táctico con inclinación ligera (`8°..16°`), carrera sin tirón lumbar ni cabeza hacia atrás, guardia compacta y hachazo a dos manos invertido (`arriba-izquierda -> abajo-derecha`) con *axe-slide grip* y transferencia de peso corporal, porte natural de `Bat`/`Machete` (`FitOneHandMelee`), y barrido limpio al frente al incorporarse de `Roll` (`46 %`) sin arma flotante ni brazos esposados atrás. Auditado visualmente en Play Mode en todas las armas y estados (`0` errores Console, regresión de los 4 personajes). [ART-FF-03](Tests/ART-FF-03.md).

- ART-FF-01 integra la primera versión jugable de Bombero en la plaza `Scout = 3`, fusionada en `main` junto con Fusilero. La fuente Blender y la lámina conservan la dirección de la imagen del autor. Empieza con pistola y hacha equipada. Se comprobó en individual y con dos clientes. Queda la revisión jugable del autor. [Prueba](Tests/ART-FF-01.md).

- ART-RF-01 crea e integra al tercer personaje jugable «Fusilero» (`Rifleman`) sobre `OperatorClass.Technician` (`2`), actualizando su etiqueta visible de «Técnica» a «Fusilero» en `ClassProfile`, `LobbyMenu`, `ClassMenu` y `MainMenu.unity` sin alterar índices ni saldos y manteniendo el equipo inicial aprobado (pistola y machete). Añade `ArtSource/Characters/Rifleman/Rifleman.blend`, `Tools/Art/build_rifleman.py`, `Rifleman.fbx`, seis mapas PBR 2048 × 2048 horneados en Cycles, `M_Rifleman_Body.mat` y `Visual Rifleman` en `Player.prefab` con `WeaponGrip` (`bindHeadYawCorrection = 0`), Avatar Humanoid (`47` huesos, `Chest` mapeado) y los 5 objetos de equipo. Validado en Blender (`qa_check.py`: 0 errores, 39858 triángulos), Play Mode individual (UI, locomoción, poses, recogida, recarga, impactos reales sobre infectados y regresión) y sesión cooperativa de dos procesos (sala con exclusividad y `Mission01` con Fusilero + Granadero vistos desde el anfitrión). Quedan la aceptación jugable del autor y la observación visual desde la ventana del cliente remoto. [ART-RF-01](Tests/ART-RF-01.md).

- GR-ABILITY-01 integra una granada lanzable de Granadero con modelo editable, pose, arco, rebote, explosión y HUD. Los cuatro niveles se compran en orden con su saldo. La habilidad restaura cargas y reposición en checkpoint normal y el equipo inicial al reiniciar en difícil. La primera pasada de economía paga 150 y 225 monedas por éxito según dificultad. Ver resultados y pasos de prueba en [GR-ABILITY-01](Tests/GR-ABILITY-01.md).

- ART-GR-01 crea e integra al segundo personaje jugable «Granadero» sobre `OperatorClass.Combatant` (`0`), renombrando su etiqueta visible de «Combatiente» a «Granadero» en `ClassProfile`, `LobbyMenu` y `MainMenu.unity` sin añadir una quinta clase. Añade `ArtSource/Characters/Grenadier/Grenadier.blend`, `Tools/Art/build_grenadier.py`, `Grenadier.fbx`, seis mapas PBR 2048 × 2048 horneados en Cycles, `M_Grenadier_Body.mat` y la jerarquía `Visual Grenadier` en `Player.prefab` con `WeaponGrip` y los 5 objetos de equipo (`Pistol`, `Rifle`, `Machete`, `Bat`, `Botiquín en mano`), preservando a `Ugeer` en `OperatorClass.Medic` y el maniquí gris en `Technician`/`Scout`. Validado en Blender (`qa_check.py`: 0 errores, pesos hombros continuos) y en Play Mode multiframe en Unity (`Idle`, `Pistol`, `Rifle`, `Machete`, `Bat`, `Heal`, `CrouchCentered`, `Dodge`, `Down`, cámaras y regresión de `Ugeer`). Quedan la aceptación visual/jugable del autor y la prueba cooperativa en dos clientes. [ART-GR-01](Tests/ART-GR-01.md).

- La revisión técnica posterior de Granadero comprobó el cableado y la importación. Queda pendiente repetir Play Mode de forma independiente. Las granadas visibles del modelo son utilería. Ugeer y Granadero tienen modelos propios. Técnica y Explorador conservan el maniquí y son plazas provisionales. [ART-GR-02](Tests/ART-GR-02.md).

- ART-UG-03 asigna el hueso de pecho de Ugeer en el Avatar, adelanta el fusil al nivel del hombro y centra el agachado con ambas botas sobre el suelo en reposo. Los golpes usan la capa superior para conservar la base de locomoción. La portada y los botones pares de Operaciones, Preparación y Clases comparten tamaño y estilo dentro de sus grupos. [ART-UG-03](Tests/ART-UG-03.md).

- Ugeer es la apariencia jugable de Médico en `Player.prefab`. ART-UG-02 rehace la silueta de piernas con pantalón continuo, ajusta la unión del cuello con el rostro, añade cabello sobre la nuca y oscurece el visor. Los cuatro montajes de armas y los apoyos de la mano izquierda se revisaron en dos enfrentamientos con infectados. Se comprobó que el HUD de salud sigue el daño y la curación. El autor aprobó la revisión posterior ART-UG-03. Quedan el contacto dinámico de pies, el pulido en poses extremas y la comprobación cooperativa. [ART-UG-02](Tests/ART-UG-02.md) · [ART-UG-03](Tests/ART-UG-03.md).

- Operaciones, Preparación, Clases y Sala tienen pantallas independientes. La imagen de ciudad queda en la portada. Clases guarda la elección para campaña individual. El primer ciclo de Médico guarda créditos y «Reserva de emergencia», que da un botiquín al iniciar. [UI-CLASS-01](Tests/UI-CLASS-01.md).

- La preparación cooperativa abre una sala con código y cuatro plazas. Muestra clase exclusiva y estado listo. El anfitrión inicia «Abrir paso» con los presentes listos. Se probó con dos procesos en laptop, incluida la reconexión y el rechazo tras iniciar. Quedan cuatro participantes simultáneos, equipos separados y la aceptación jugada del nivel. [NET-02A](Tests/NET-02A.md).

- MainMenu ofrece campaña individual y cooperativa, selector de niveles y preparación. Nivel 1 «Abrir paso» es jugable. Nivel 2 figura en desarrollo. La ficha y la carga muestran el patio actual. [POLISH-01](Tests/POLISH-01.md) · [UI-COVER-01](Tests/UI-COVER-01.md).
- Mission01 recorre acceso industrial, bombas de la galería y patio de evacuación. Tiene intro y cierre subtitulados, checkpoints y resultado. En normal recupera la instantánea de equipo, recursos y posición al alcanzar el checkpoint. En difícil reinicia. Consulta [NIVEL1-02](Tests/NIVEL1-02.md).
- Locomoción, voltereta, cámara al hombro y fuego alineado. Los infectados tienen entradas filtradas, locomoción, ataques alternados y reacción a impactos. Los refuerzos adaptan el ritmo a la salud del equipo y a la etapa. En defensa, el cupo simultáneo es de cinco, ocho o diez según presión. [ENV-02](Tests/ENV-02.md).
- Dos espacios. Inicio pistola y machete, con fusil y bate recogibles. Tier 1 incluye pistola, machete y bate, y Tier 2 al fusil. E usa estaciones y G despliega una caja de munición. El HUD distingue arma, tier, espacios y reservas. La cabeza recibe daño adicional y el bate empuja y aturde más que el machete. Consulta [MVP-GEAR-02](Tests/MVP-GEAR-02.md).
- La autoridad admite un arma Tier 2 por jugador y el HUD indica qué espacio usar para cambiarla. El bate hace 30 de daño con stamina y 15 sin ella, con transiciones de animación más largas y empuje que desacelera. Ver [MVP-GEAR-03](Tests/MVP-GEAR-03.md).
- Fuentes editables de modelos, entorno y props en ArtSource. Unity importa FBX, materiales y texturas propios. Los clips Quaternius y fuentes Barlow están acreditados en [ASSETS](ASSETS.md).
- AUDIO-01A integra ambiente continuo entre menú, carga y misión, maquinaria de bombas, tensión de defensa, interfaz, combate, movimiento e infectados. Mezclador con niveles separados expuestos para futuras opciones. Ver [AUDIO-01A](Tests/AUDIO-01A.md).
- El prefab del Infectado Común usa tres variantes visuales, un Avatar Humanoid y clips adaptados de Quaternius. La apariencia se elige con el ID de Fusion. Ver [INFECTADO-01](Tests/INFECTADO-01.md) para la validación parcial y lo que falta en Play Mode.
- Las tres variantes tienen relieves de ropa y hongos, atlas PBR de 2048 × 2048 y material URP compartido. El acabado se probó en la galería de Mission01 sobre la revisión que integra audio y UI carmesí. Falta la aceptación visual del autor y medir rendimiento comparativo. Ver [INFECTADO-02](Tests/INFECTADO-02.md).

## Validado y pendiente

- MIS-AV-01 tiene una comprobación individual en Play Mode de fracaso, checkpoint, reinicio difícil, evacuación sellada, resultados y vuelta a MainMenu. Se midió una vista fija del patio con diez infectados en laptop. Sigue abierta la aceptación jugada de la ruta y el perfilado a 1080p en ambos equipos. [Registro y protocolo](Tests/MIS-AV-01-QA.md).

- En la misma revisión, un anfitrión en Play Mode y un cliente Windows compartieron defensas y sellado en la laptop. Se verificó un disparo del cliente con munición independiente. Quedan teclado remoto, resultados y regreso de ambos, avisos de búfer de Fusion y prueba en PC y laptop separados. [MIS-AV-01-QA](Tests/MIS-AV-01-QA.md).

- AUDIO-01B incorpora pisadas espaciales de infectados, música original de menú y defensa, ambiente más discreto y hover seco. Los disparos no cambian la animación base del infectado vivo y tienen una reacción breve de torso. Ver [AUDIO-01B](Tests/AUDIO-01B.md).

- UI-FLOW-02 unifica botones de portada, preparación, pausa y resultados. El menú de misión ofrece resumen, guía de controles y una entrada Configurar pendiente. La intro muestra «Abrir paso». El HUD identifica el tier en ambas ranuras y conserva el aviso de límite Tier 2. Ver [UI-FLOW-02](Tests/UI-FLOW-02.md).

Las pruebas dirigidas en Play Mode cubren etapas, reintentos, interfaz, equipo, impactos, fogonazo y las 29 entradas en NavMesh. Con dos procesos en laptop se comprobaron casos de reposición desde el host, presión adaptativa y sellado de evacuación. Las builds locales corresponden a las revisiones indicadas en sus registros. [RECENT_WORK](RECENT_WORK.md).

Quedan pendientes la escucha y balance de audio del autor, la prueba de sus señales en dos clientes, una partida completa del autor, cronometraje de 10–15 minutos, balance, aceptación de controles y animaciones en la ruta completa, cooperación observada desde ambos jugadores y conexión PC/laptop. También siguen pendientes opciones, panel de equipo en misión y reanimación. Tier 3, rúbrica y alcance final de contenido siguen abiertos. Ver [DECISIONS](DECISIONS.md) y [CHECKLISTS](CHECKLISTS.md).

## Continuación

- 2026-11-19. Próximo objetivo: definir con el autor las dos plazas restantes y las habilidades de los cuatro personajes. El borrador de cuatro niveles de Granadero propone una granada en nivel 1, dos en nivel 2 y recarga de una cada dos minutos con tope de tres en nivel 3. El efecto de nivel 4, reposición, reinicios y balance siguen abiertos. [CLASS-PROGRESSION-01](Tasks/CLASS-PROGRESSION-01.md).

- 2026-11-17. El autor confirma progreso solo con monedas de cada personaje y compra secuencial de niveles. Difícil deberá pagar más que normal. La implementación actual sigue con 100 créditos por éxito individual en ambas dificultades y «Reserva de emergencia» de Médico. La ruta completa de «Abrir paso» conserva su propia aceptación en H1. [POLISH-NEXT](Tasks/POLISH-NEXT.md).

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
