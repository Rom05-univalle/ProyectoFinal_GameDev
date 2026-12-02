# CAMPAIGN-ENV-01 · Dirección narrativa, expansión de niveles y mejora visual de escenarios

Borrador técnico y creativo elaborado el 2026-11-24. Actualizado tras entrevista `/grill-me` con el autor (2026-11-24). Relacionado con `NAR-01A`, `LVL-01A`, `MIS-01A`, `CONTENT-01`, `CONTENT-02`, `ART-01A` y `H4-QA` en [CHECKLISTS](../CHECKLISTS.md).

## 0. Decisiones confirmadas por el autor (2026-11-24 / 2026-11-25)

0. **Bloqueo previo COMPLETADO (`CHAR-POLISH-01`, 2026-11-25):** [CHAR-POLISH-01](../Tests/CHAR-POLISH-01.md) quedó validado en Blender y Play Mode real (`0` errores Console, `0.95°–1.44°` yaw en sprint) y cerrado por el autor para esta etapa. Queda desbloqueada la integración en `Mission01.unity`, la base multimisión (`Hito C`) y la creación jugable de `Mission02.unity`.
0.1. **Directrices adicionales del autor para Nivel 1 y Nivel 2 (2026-11-25):**
   - **Retirar elementos sin sentido en `Mission01`:** eliminar el **arco con luz verde del final de Nivel 1** (reemplazando la lectura de salida por arquitectura/señalética diegética creíble). Todo elemento colocado en cualquier mapa debe tener una función real en el escenario.
   - **Lluvia y ambiente vívido en Nivel 1 y Nivel 2:** aplicar lluvia ligera optimizada, superficies húmedas/charcos (`EnvironmentWearLit.shader`) y perfiles URP Volume propios tanto en `Mission01` como en `Mission02`.
   - **Biblioteca reutilizable de FBX y texturas en Blender:** crear modelos y texturas PBR propios en Blender (`ArtSource/Environment/` -> `Game/Assets/_Project/Art/Environment/`) —incluyendo **vehículos/autos urbanos**, fachadas/edificios bien detallados, calzada/aceras/cemento no genéricos y mobiliario urbano— organizados para reutilizarse en niveles posteriores, cuidando draw calls, instancing y presupuesto de FPS con 10 infectados activos.
   - **Prioridad inmediata:** dejar **Nivel 2 (`Mission02` · «Avenida cortada»)** completamente jugable junto con el upgrade de `Mission01` y la base multimisión.
1. **Coordinación Git/Codex:** Codex cerró `CLASS-PROGRESSION-02` en `13cad27` y `40f4929`. Fase 2A quedó aislada en archivos nuevos (Blender `ArtSource/Environment/`, `EnvironmentWearLit.shader`, `VP_Industrial.asset` y exportaciones en `Game/Assets/_Project/Art/Environment/Industrial/`).
2. **Premisa narrativa y objetivo de campaña:** el equipo debe llegar a pie a un **Laboratorio lejano**. En Nivel 1 («Abrir paso»), el helicóptero de inserción deja al escuadrón en el complejo industrial y aborta/se retira debido a una **tormenta e inestabilidad climática severa** que impide seguir volando. Sin premisa de convoy en Nivel 2: el escuadrón avanza a pie por las calles de la ciudad hasta la **boca del metro**, que abre Nivel 3; el metro desemboca en un nuevo escenario para Nivel 4 y así sucesivamente hasta llegar al Laboratorio.
3. **Alcance y variedad visual de capítulos:** visión objetivo de **5 a 6 capítulos** (hasta 7 si alcanza el calendario) construidos y validados uno por vez (N1 renovado -> N2 Ciudad -> N3 Metro -> N4+ hacia el Laboratorio). Cada nivel debe sentirse visualmente distinto; no repetir mapas ni ambientes casi idénticos (reutilización parcial de piezas solo si el calendario lo exige y manteniendo identidad visual propia).
4. **Atmósfera de Nivel 1 (tormenta activa controlada):** cielo encapotado oscuro, lluvia ligera con partículas de bajo coste, charcos reflectantes mediante `EnvironmentWearLit.shader`, luces prácticas cálidas/ámbar contrastando sombras azul-acero (`VP_Industrial.asset` con ACES + Bloom contenido + SSAO) y relámpagos muy sutiles respetando accesibilidad (`ACC-01`).
5. **Cinemáticas y salto:** secuencias breves (`8–10 s` intro, `4–5 s` outro) con subtítulos + audio ambiental/radio/rotores (sin doblaje inicial). Saltables manteniendo Espacio/Enter en individual; en cooperativo el anfitrión puede saltar para todos.
6. **Selector de capítulos y sala:** todos los capítulos implementados desbloqueados desde el inicio en Operaciones; capítulos pendientes visibles como «En desarrollo». En cooperativo el anfitrión elige capítulo antes de abrir la sala y los clientes ven la misión seleccionada.
7. **Evolución de defensas (objetivos protegibles + preparación):** conservar los bloques estables de red y sumar en los nuevos niveles (y base reutilizable de Hito C) una fase breve de **preparación táctica** y **defensa de un objetivo/zona con integridad o riesgo de interrupción**, no solo aguantar un cronómetro.
8. **Estándar de modelado 3D:** producción de escenarios y props héroe con alto nivel de acabado mediante Blender MCP / pipeline Blender 5.2.3 LTS + QA (`0` errores) o assets verificados con licencia válida.

---

## 1. Diagnóstico real del estado actual

- **Elenco cerrado para esta fase:** los cuatro operadores jugables (`Granadero`, `Médico/Ugeer`, `Fusilero` y `Bombero`) ya están integrados bajo el estándar PBR 2048 px y rig `+Z`. No se vuelven a abrir modelos de personajes salvo bugs críticos de gameplay.
- **Brecha narrativa en Nivel 1 («Abrir paso»):** `CinematicPresenter.cs` inicia `Mission01` con el texto genérico *"Despiertas en un acceso industrial."* sin explicar por qué el escuadrón está ahí, de dónde llega ni hacia dónde continúa tras sellar la persiana de despacho.
- **Brecha visual en `Mission01` (por qué hoy se ve más plano que los personajes):**
  1. **Post-procesado prácticamente apagado:** `Game/Assets/Settings/DefaultVolumeProfile.asset` tiene `Tonemapping = None (0)`, `Bloom = 0`, `Contrast = 0`, `Saturation = 0` y sin gradación de color ni viñeteado. Tampoco hay perfiles de volumen propios por bioma.
  2. **Superficies sin ruptura de tiling ni contacto:** `YardAsphalt`, `PittedConcrete`, `CargoCream`, `CargoOxide` y muros usan `URP/Lit` plano con repetición uniforme. Faltan variación macro en espacio de mundo, suciedad/humedad en zócalos (`Y ≈ 0..1 m`), charcos especulares y mezcla por color de vértice (`Vertex Color`). Hoy solo los infectados tienen shader propio (`Game/Assets/_Project/Art/Materials/InfectedLit.shader`).
  3. **Utilería y storytelling ambiental limitados:** contenedores sin barras de cierre detalladas ni estarcidos, maquinaria/generadores con siluetas muy simples y pocos elementos que cuenten qué ocurrió en el complejo (barricadas, cables, señalética industrial, vehículos/carretillas, focos prácticos).
  4. **Transición dura en grietas fúngicas (`ENV-05`):** las placas levantadas destacan sobre hormigón uniforme; ganan mucho con un faldón/decal oscuro de humedad y esporas ambientales sutiles.
- **Cuello de botella técnico para agregar niveles:**
  - `Game/Assets/_Project/UI/Scripts/MissionLaunch.cs` carga `"Mission01"` fijo en `LoadSceneAsync("Mission01")`.
  - `Game/Assets/_Project/UI/Scripts/FrontEnd.cs` expone hoy un único botón jugable (`availableLevel`).
  - `Game/Assets/_Project/Missions/Scripts/MissionDirector.cs` tiene las etapas de «Abrir paso» (`PowerA`, `PowerB`, `PumpHold`, `Yard`, `ExtractionHold`, `Evacuate`, `SealExit`) embebidas en el mismo script.

---

## 2. Lluvia de ideas · Origen narrativo de la Misión 1 («Abrir paso»)

Objetivo: dar una razón inmediata, creíble y memorable para que el escuadrón de 1 a 4 operadores comience dentro del complejo industrial, sin depender de cinemáticas pesadas difíciles de sincronizar en Photon Fusion.

| Opción | Premisa y puesta en escena (`Intro.playable` 8–12 s) | Ventajas | Coste y riesgo técnico |
| --- | --- | --- | --- |
| **A. Inserción aérea abortada en el perímetro (Recomendada)** | Un helicóptero utilitario de evacuación/respuesta rápida desciende brevemente sobre un claro/helipuerto exterior del complejo con foco de búsqueda, polvo y audio de rotores. Por densidad de esporas y fallo de visibilidad, deja al escuadrón ya desplegado en posición táctica junto al acceso y asciende retirándose por radio: *"No podemos sostener estacionario sobre el distrito. Crucen el complejo de servicio hacia la avenida y bajen al metro; punto de extracción en la línea norte."* | Cumple exactamente la fantasía táctica solicitada; explica la llegada del equipo de 4 especialistas; da continuidad directa hacia Ciudad -> Metro -> Extracción; alto impacto visual en los primeros 10 segundos. | **Bajo-medio:** requiere 1 modelo optimizado de helicóptero en Blender (fuselaje + rotor principal/cola animables + foco), polvo/partículas y un recorrido simple en `Intro.playable`. No requiere animar cuerdas sincronizadas para 4 clientes en red porque el escuadrón ya arranca en el suelo mirando al helicóptero elevarse. |
| **B. Convoy táctico varado en el acceso** | Un transporte blindado ligero accidentado contra la barricada del portón de entrada, con luces de emergencia parpadeando y humo ligero detrás del spawn. Radio inicial: *"El transporte quedó inutilizado en el perímetro. Abran paso a pie por el complejo de servicio hacia la avenida."* | Coste muy bajo (vehículo estático + luces + humo); refuerza el tono opresivo inmediato y sirve además de cierre físico real detrás del jugador. | **Muy bajo**, pero menos épico que el helicóptero como arranque de campaña. |
| **C. Híbrida (Helicóptero en Nivel 1 + Convoy en Nivel 2)** | Nivel 1 abre con la retirada del helicóptero tras dejar al equipo en el complejo (Opción A); al salir por la persiana al inicio de Nivel 2, el escuadrón encuentra el bloqueo militar/convoy caído en la avenida (Opción B) que los obliga a desviarse hacia el metro. | Máxima variedad visual y continuidad narrativa real entre misiones. | **Medio**, totalmente viable reutilizando el vehículo como prop del kit urbano. |

---

## 3. Arco de campaña propuesto y alcance realista (entrega 1 de diciembre)

Considerando el calendario (`2026-11-24` -> entrega `2026-12-01`), intentar producir 5 o 6 mapas enormes destruiría calidad y pruebas cooperativas. La estrategia sólida es una **campaña cerrada de 3 episodios jugables encadenados** (con un 4.º capítulo de epílogo/extracción solo si los 3 primeros quedan validados con holgura), diseñados en corredores guiados con alto acabado visual.

### Secuencia narrativa propuesta

1. **Episodio 1 · «Abrir paso» (Complejo industrial / servicio — existente, renovado)**
   - **Origen:** inserción aérea en el borde del complejo de servicio (Opción A).
   - **Recorrido (`10–15 min`):** Acceso industrial -> Galería de bombas -> Patio de contenedores -> Persiana de despacho sellada.
   - **Enlace de salida:** el cierre confirma que detrás del corredor seguro se abre la salida hacia la avenida del distrito en cuarentena.
   - **Mejora en este ciclo:** nueva intro con helicóptero/radio + pase visual completo (shader de desgaste, iluminación con focos prácticos, Volume ACES/Bloom/SSAO, props héroe).

2. **Episodio 2 · «Avenida cortada» (Calles de la ciudad -> Boca del metro — NUEVO)**
   - **Origen:** el escuadrón emerge del túnel/persiana del complejo industrial hacia una avenida urbana colapsada bajo neblina densa.
   - **Recorrido (`10–15 min`) por 3 sectores con ritmo alternado:**
     1. *Tramo de barricadas y tráfico abandonado:* avance táctico usando autos, furgonetas y barreras Jersey como cobertura; primer punto de control en una esquina con paso bloqueado.
     2. *Pasaje comercial / farmacia o subestación lateral (interior breve):* desvío obligado para rodear un autobús volcado/paso elevado caído y restaurar energía o desactivar una alarma que atrae infectados.
     3. *Plaza de la estación de metro:* activar la verja motorizada / cortina metálica de la boca del metro y resistir la horda en el exterior usando cobertura urbana hasta descender por las escaleras y sellar el acceso subterráneo.
   - **Paleta y luz:** tarde nublada fría / bruma urbana + neones/semáforos ámbar y balizas policiales rojas-azules apagadas o intermitentes.

3. **Episodio 3 · «Línea subterránea» (Estación y túneles del metro -> Evacuación — NUEVO)**
   - **Origen:** descenso directo desde la boca de metro sellada al final del Episodio 2.
   - **Recorrido (`10–15 min`) por 3 sectores de alto contraste:**
     1. *Vestíbulo y andén principal:* torniquetes, columnas de azulejo roto, iluminación fluorescente fría/intermitente y primera defensa para abrir paso hacia las vías.
     2. *Túnel con vagones descarrilados:* avanzar cruzando el interior de un vagón abierto y bordes de vía entre luces rojas de emergencia y brotes fúngicos densos en paredes húmedas.
     3. *Sala técnica y pozo de salida / terminal norte:* activar el ventilador/compuerta de salida y resistir la oleada final hasta alcanzar la zona segura de evacuación (cierre narrativo de la campaña con contacto aéreo recuperado).
   - **Paleta y luz:** penumbra húmeda, luces rojas/ámbar de emergencia, conos de luz cálida en estaciones y reflejos en suelo mojado.

4. **Episodio 4 (Condicionado a calendario) · «Punto de enlace» (Azotea / puente de extracción)**
   - Solo entra en producción si los Episodios 1–3, el selector de misiones y la prueba cooperativa quedan aprobados antes del 28–29 de noviembre. Si no, el Episodio 3 cierra la historia de forma completa y satisfactoria.

### Respuesta honesta al requisito `[REQ-03]` (rejugabilidad / «un día»)
- Tres episodios distintos y bien cerrados (`35–45 min` por recorrido completo) combinados con:
  - **2 dificultades** (`Normal` con checkpoints vs `Difícil` sin checkpoints y mayor presión),
  - **4 clases jugables** con árboles completos independientes de habilidades (`CLASS-PROGRESSION-02`, donde subir todas las clases requiere completar múltiples misiones en distintas dificultades),
  - **Juego individual y cooperativo 1–4 jugadores**,
  - **Desvíos opcionales de riesgo/suministros** en cada nivel,
  generan horas reales de juego con variedad de decisiones, mucho más defendible ante el docente que muchos mapas vacíos o repetitivos. (Confirmar la interpretación exacta con el docente según `GDD 9.4`).

---

## 4. Estrategia de rendimiento y diseño anti-bugs (caminos guiados)

Para evitar caídas de FPS y bugs de jugadores saliendo del mapa:
- **Cierres físicos primero, paredes invisibles como respaldo:** nunca usar una pared invisible en medio de una calle vacía. Cerrar visualmente con autobuses volcados, barricadas de hormigón Jersey, vallas con lonas, persianas metálicas, escombros y edificios perimetrales, y colocar detrás un `BoxCollider` continuo (altura `>= 4,5 m`) que impida saltar o hacer voltereta por encima.
- **Trazado en «L» y «S» (control de líneas de visión):** quebrar cada mapa en 3 sectores separados por esquinas, portones o desniveles para limitar lo que ve la cámara al mismo tiempo (favorece culling y mantiene FPS estables con 10 infectados activos).
- **NavMesh limpio y verificado por sector:** toda entrada de infectados debe quedar fuera de vista y con punto válido en `NavMesh` dentro de `1,1 m`, reutilizando la validación ya probada en `ENV-05`.
- **Reutilización inteligente de mallas y materiales:** usar trim sheets PBR `2048 × 2048` y prefabs modulares instanciados (`GPU Instancing` activado) en lugar de cientos de materiales únicos.

---

## 5. Plan de mejora visual · Shaders URP, iluminación y Blender

### A. Shader maestro de entorno URP (`LineaDeRuptura/EnvironmentWearLit.shader`)
Extender el enfoque ya validado en `InfectedLit.shader` (HLSL sobre `LitForwardPass.hlsl` para URP `17.5.0`, compatible con `ShadowCaster`, `DepthOnly`, `DepthNormals` e instancing):
- **Variación macro world-space:** modulación sutil de albedo y smoothness por coordenadas de mundo (`positionWS.xz`) para eliminar la repetición visible en suelos de hormigón, asfalto y paredes largas.
- **Suciedad/humedad en base (`Ground Grime`):** oscurecimiento y cambio de rugosidad automático en los primeros `0,5–1,1 m` sobre el suelo (o por canal `Vertex Color`), anclando muros, columnas y contenedores al piso sin flotar.
- **Charcos y humedad en pavimento:** máscara de suavidad (`Smoothness`) controlada por ruido de mundo + umbral ajustable para crear parches húmedos que reflejan luces de emergencia y cielo nublado en el patio, la avenida y el metro.
- **Mezcla por `Vertex Color` (4 canales):** `R` = desgaste/óxido/descascarado, `G` = musgo/moho húmedo, `B` = mancha orgánica/esporas fúngicas cerca de grietas. Permite personalizar cada módulo sin crear docenas de texturas nuevas.

### B. Iluminación y Post-Procesado URP (`urp-postprocessing`)
- Sustituir la dependencia de `DefaultVolumeProfile.asset` (actualmente inactivo) por un `Volume` global por escena con perfiles dedicados:
  - `VP_Industrial.asset` (`Mission01`): `Tonemapping = ACES`, `Bloom` contenido (`threshold ~1.0`, `intensity 0.30`), `ColorAdjustments` (contraste `+12`, saturación `-8`), `SplitToning` (sombras azul-acero, luces cálidas ámbar), `Vignette` sutil (`0.22`) y niebla industrial densa a media distancia.
  - `VP_City.asset` (`Mission02`): cielo cubierto frío, niebla atmosférica que oculta el horizonte de edificios de fondo, acentos cálidos de farolas/fuego/balizas.
  - `VP_Metro.asset` (`Mission03`): exposición más dramática, contraste alto, luces prácticas rojas/ámbar de emergencia y tubos fluorescentes fríos que guían la ruta sin depender solo del marcador HUD.
- Activar/calibrar **SSAO** en el renderer URP para dar contacto real bajo contenedores, vehículos, columnas, grietas y personajes (midiendo coste en FPS en laptop).

### C. Kits modulares y props héroe en Blender 5.2.3 LTS
Producir con las skills obligatorias (`blender-core`, `blender-hardsurface-modeling`, `blender-pbr-materials`, `blender-retopology-uv`, `blender-game-optimization`, `blender-asset-qa`, `blender-export-pipelines`) y guardar fuentes `.blend` en `ArtSource/Environment/`:
1. **Lote 1 — Upgrade Industrial + Intro (`Mission01`):**
   - `Hero_InsertionHeli.blend`: helicóptero utilitario estilizado-semirrealista (rotores separados para girar en Timeline, foco de búsqueda, sin interior complejo).
   - `IndustrialProps_Kit.blend`: mejoras de contenedores (barras de cierre/esquineros/estarcidos), generador industrial detallado, barrera Jersey de hormigón, barriles metálicos, palés con cajas/lonas, cajas eléctricas con cables colgantes, baliza de emergencia giratoria/fija y señales de seguridad.
   - Mejora de borde de grietas fúngicas (faldón oscuro húmedo + sistema de partículas liviano de esporas flotantes).
2. **Lote 2 — Kit Urbano (`Mission02` — Ciudad):**
   - `CityStreets_Kit.blend`: módulos de calzada/acera con bordillos y alcantarillas, 3 fachadas modulares bajas con persianas cerradas y marquesinas (trim sheet de ladrillo/hormigón/metal), 3 vehículos bloqueadores (sedán, furgoneta de carga y autobús volcado), farolas/semáforos, barricadas de cuarentena y **boca de metro héroe** (barandillas, letrero luminoso, escalera descendente y verja metálica).
3. **Lote 3 — Kit Subterráneo (`Mission03` — Metro):**
   - `SubwayStation_Kit.blend`: módulo de túnel abovedado con nervaduras y tuberías, módulo de andén con azulejos desgastados y bancos, columnas metálicas con cartel de estación, torniquetes/taquilla, **vagón de metro modular** (versión cerrada + versión transitable por dentro con puertas abiertas), puertas blindadas de mantenimiento y lámparas de emergencia.

---

## 6. Arquitectura técnica en Unity para soportar múltiples misiones

Antes de construir `Mission02` y `Mission03`, preparar una base limpia y reutilizable en un solo incremento pequeño:
1. **Catálogo de misiones (`MissionCatalog`):** definir `MissionId` (`Mission01_AbrirPaso`, `Mission02_AvenidaCortada`, `Mission03_LineaSubterranea`), nombre visible, descripción, escena Unity (`Build Settings`), imagen de ficha/carga y orden de campaña.
2. **Enrutamiento en `MissionLaunch`, `FrontEnd` y `LobbyRoom`:**
   - Añadir `MissionId` / índice de misión a `MissionLaunch.Request` y al estado de sala de `LobbyRoom` para que en cooperativo todos los clientes carguen la misma misión elegida por el anfitrión.
   - Habilitar en `FrontEnd` (selector de Operaciones) los capítulos disponibles con su ficha e imagen propia, manteniendo estado «En desarrollo» solo para capítulos no construidos.
3. **Director de misión reutilizable:** refactorizar o derivar sobre la base probada de `MissionDirector.cs` para que cada escena configure sus propias etapas (avance -> interacción -> aguante -> cierre/sellado), puntos de spawn en NavMesh, checkpoints y pagos por etapa (`CLASS-PROGRESSION-02`) sin duplicar lógica de red.
4. **Cinemáticas ligeras por nivel:** parametrizar `CinematicPresenter.cs` con los textos de intro/outro desde datos de la misión (no hardcodeados en `Update()`), conservando retorno limpio de cámara, input y HUD.

---

## 7. Orden de ejecución recomendado (incrementos comprobables)

1. **Hito A — Cerrar decisión de diseño con el autor:** elegir Opción de intro (`A`/`B`/`C`), confirmar el arco de 3 episodios (`Abrir paso` -> `Avenida cortada` -> `Línea subterránea`) y aprobar el alcance visual.
2. **Hito B — Upgrade visual + Intro de `Mission01` (base de shaders y pipeline):** crear `EnvironmentWearLit.shader`, perfiles URP Volume + SSAO, `Hero_InsertionHeli` + `IndustrialProps_Kit`, nueva `Intro.playable` con narrativa clara, validar FPS y visual en Play Mode.
3. **Hito C — Base multimisión en código:** `MissionCatalog`, `MissionLaunch` dinámico, selector de niveles en `FrontEnd`/`LobbyRoom`, director reutilizable y `CinematicPresenter` parametrizado (sin romper `Mission01`).
4. **Hito D — Episodio 2 (`Mission02` · «Avenida cortada»):** kit Blender urbano, montaje persistente en `Mission02.unity` con cierres físicos + colisiones limpias + NavMesh + iluminación + `VP_City`, Play Mode completo.
5. **Hito E — Episodio 3 (`Mission03` · «Línea subterránea»):** kit Blender metro, montaje persistente en `Mission03.unity` + `VP_Metro` + enlace hacia Nivel 4 y ruta al Laboratorio, Play Mode completo y validación cooperativa en dos clientes antes de la build de entrega.

---

## 8. Entregables producidos en Fase 2A y Hitos B, C, D y E (CERRADO 2026-12-02)

- **Hito E cerrado en Blender + Unity (`MISSION03-01/02/03` + `CAMERA-WALL-GUARD-01`, 2026-11-28 a 2026-12-02, [MISSION03-01](../Tests/MISSION03-01.md)):** biblioteca modular subterránea `SubwayMetro_Kit` (`Tools/Art/build_subway_metro_kit.py` -> `ArtSource/Environment/SubwayMetro_Kit.blend` -> `18` FBX mid-poly con azulejos triplanares `2048 px`, tren héroe articulado y puertas corredizas animables; `18/18` QA `0` errores) + `VP_Subway.asset`. Escena persistente `Mission03.unity` (`3` sectores / `3` aguantes `60/80/95 s`, `SubwayTrainSequence.cs`, `Mission03_Intro/Outro.playable`, portada `LineaSubterranea.png`, paso directo `Mission02 -> Mission03`), más corrección de escaleras/pendientes en sprint (`PlayerMotor.cs`/`PlayerPresentation.cs`), retirada de muro fantasma en `Gate1` y puerta de garaje en `Gate3`, sellado de `17` muros `Subway_WallTile`, HUD `CanvasScaler.Expand` centrado en los `3` niveles y blindaje global anti-pantalla negra en `ShoulderCamera.cs` Opción A (`1.401/1.401` frames con `0` solapamientos en `Mission01/02/03`). Continúa en [MISSION04-PLAN](MISSION04-PLAN.md).
- **Hito D cerrado en Blender + Unity (2026-11-25, [CAMPAIGN-ENV-01-D](../Tests/CAMPAIGN-ENV-01-D.md)):** biblioteca modular urbana propia `CityStreets_Kit` (`Tools/Art/build_city_streets_kit.py` -> `ArtSource/Environment/CityStreets_Kit.blend` -> `14` FBX en `Game/Assets/_Project/Art/Environment/City/` + `2` atlas PBR `2048 × 2048` en `EnvironmentWearLit.shader` + placas opacas `METRO · LÍNEA NORTE` y `PASAJE COMERCIAL`; `14/14` QA `0` errores). Escena persistente `Mission02.unity` en L/S (`3` sectores, `VP_City.asset`, lluvia con oclusión interior `320 -> 0 -> 320`, cierres físicos + muros respaldo `6.5 m`, `NavMesh` `29/29` spawns y ruta completa, `Mission02_Intro.playable`, `Mission02_Outro.playable` y portada `AvenidaCortada.png` enlazada en `MainMenu`/`MissionLoading`). Validada en Play Mode completo desde `MainMenu` (`10` infectados activos a `104.4 FPS`, checkpoint Normal, recompensas y `0` errores propios en Console).
- **Hito C cerrado en Unity (2026-11-25, [CAMPAIGN-ENV-01-C](../Tests/CAMPAIGN-ENV-01-C.md)):** `MissionCatalog.cs`, `MissionDirector.cs` reutilizable con planos orientables para mapas L/S, `MissionLaunch.cs`, `LobbyRoom.cs` (`[Networked] SelectedMission`), `LobbyMenu.cs`, `FrontEnd.cs`, `CinematicPresenter.cs`, `SessionPresenter.cs`, `MissionAudio.cs`, `MainMenu.unity`, `MissionLoading.unity` y `Mission02.unity` en Build Settings. Validado en Play Mode (`Mission02` individual + Host cooperativo `HITOCM02` + regresión `Mission01`, `0` errores propios).
- **Hito B cerrado en Unity (2026-11-25, [CAMPAIGN-ENV-01-B](../Tests/CAMPAIGN-ENV-01-B.md)):** `Mission01.unity` actualizado con retiro del arco verde de `04_Evacuation`, salida diegética iluminada en ámbar sobre la persiana real, `EnvironmentWearLit.shader` en `24` materiales + `M_IndustrialProps_Atlas.mat`, `Global Volume -> VP_Industrial.asset` con `renderPostProcessing = true`, `PF_StormRain.prefab` (`StormRainRig.cs`, oclusión bajo techo), los `9` props héroe (`4` contenedores focales sustituidos en patio), `NavMesh` reconstruido (`29/29` spawns válidos) e `Intro.playable` de `8.6 s` en 2 planos con `Hero_InsertionHeli` y `CinematicPresenter` saltable. Play Mode real validado (`166–167 FPS`, `0` errores propios).

- **Shader URP 17.5.0:** `Game/Assets/_Project/Art/Materials/EnvironmentWearLit.shader` (`LineaDeRuptura/EnvironmentWearLit`, ruptura macro triplanar en world-space, suciedad/humedad en zócalo, lluvia/charcos reflectantes y mezcla de Vertex Color `R=desgaste, G=musgo, B=esporas` ignorando vértices blancos sin pintar). Pendiente de importación y compilación al abrir Unity.
- **Perfil URP Volume:** `Game/Assets/Settings/VP_Industrial.asset` (Tonemapping ACES, Bloom contenido `threshold=1.0 intensity=0.3`, ColorAdjustments `contrast=14 saturation=-8`, SplitToning sombras azul-acero / luces ámbar y Vignette `0.24`). Pendiente de enlazar al `Volume` global de `Mission01.unity`.
- **Helicóptero héroe (`ArtSource/Environment/Hero_InsertionHeli.blend`):** `Tools/Art/build_insertion_heli.py`, `9.668` triángulos totales en `4` partes animables (`Heli_Fuselage` `7.780`, `Heli_MainRotor` `1.212`, `Heli_TailRotor` `188`, `Heli_Searchlight` `488`), `2` materiales (`M_HeroHeli_Body` + `M_HeroHeli_Glass`), `5` mapas PBR `2048 × 2048` Cycles CPU (`BaseColor`, `Normal`, `MetallicSmoothness`, `AO`, `Emission`). `qa_check.py --profile game`: `pass: true`, `0` errores (`0` z-fighting, `0` floating, `0` enclosed, `ground_z = 0.0`). Exportado a `Game/Assets/_Project/Art/Environment/Industrial/Hero_InsertionHeli.fbx` (`888,6 KB`).
- **Kit industrial (`ArtSource/Environment/IndustrialProps_Kit.blend`):** `Tools/Art/build_industrial_props.py`, `9` props héroe (`Prop_ShippingContainer_Hero` `7.344`, `Prop_DieselGenerator` `6.112`, `Prop_JerseyBarrier` `964`, `Prop_HazardDrum` `892`, `Prop_CargoPallet_Crates` `4.348`, `Prop_JunctionBox_Cables` `1.128`, `Prop_EmergencyBeacon` `1.088`, `Prop_SafetySign` `1.152`, `Prop_FungalFractureSkirt` `468`), atlas compartido PBR `2048 × 2048` (`5` mapas) + Vertex Color `Col`. `qa_check.py --profile game`: `9/9 pass: true`, `0` errores. Exportados los `9` `.fbx` en `Game/Assets/_Project/Art/Environment/Industrial/Prop_*.fbx`.
- **Evidencia visual Blender:** `Docs/Tests/Evidence/CAMPAIGN-ENV-01/Hero_InsertionHeli_beauty.png`, `Hero_InsertionHeli_material.png`, `IndustrialProps_Kit_beauty.png`.
