# CLASS-RIFLEMAN-DRAFT · Borrador de clase Fusilero (habilidades y arte)

Actualizado el 2026-11-19. Documento borrador independiente para no interferir con los archivos de documentación que Codex actualiza en paralelo. Relacionado con `CLASS-01A` y [CLASS-PROGRESSION-01](CLASS-PROGRESSION-01.md).

## 1. Plaza en el elenco (por confirmar)

El elenco conserva los cuatro índices persistidos de `OperatorClass` (`0..3`) para no romper `PlayerPrefs` ni `LobbyRoom`:

| Índice | Estado actual | Propuesta |
| --- | --- | --- |
| `0` (`Combatant`) | Granadero (jugable) | Sin cambios |
| `1` (`Medic`) | Médico / Ugeer (jugable) | Sin cambios |
| `2` (`Technician`) | Plaza provisional (maniquí gris) | Candidata principal para **Fusilero** (o intercambiar con `3` si la 4.ª clase encaja mejor en `2`) |
| `3` (`Scout`) | Plaza provisional (maniquí gris) | Pendiente de definir la 4.ª clase |

Confirmación pendiente del autor: elegir si **Fusilero** ocupa el índice `2` (`Technician`) o `3` (`Scout`), y si tendrá nombre propio además del título de clase (como Ugeer para Médico).

## 2. Borrador de habilidades y progresión (4 niveles)

Ideas base aportadas por el autor: iniciar con fusil (habilidad de mayor calibre), mayor reserva o caja de munición portátil, recarga más rápida y mejor apuntado/zoom.

| Nivel | Coste prov. | Mejora propuesta | Efecto de gameplay (solo y cooperativo) |
| --- | ---: | --- | --- |
| Base (N0) | — | Equipamiento estándar | Pistola y machete iniciales, recarga estándar (`2.1 s` fusil / `1.4 s` pistola), zoom normal de cámara y reserva base. |
| 1 | 300 | **Recarga rápida** | Reduce el tiempo de recarga de armas de fuego en un `25%–30%` (p. ej. fusil `2.1 s -> 1.55 s`, pistola `1.4 s -> 1.05 s`) y ajusta `ReloadRate` en el Animator. |
| 2 | 400 | **Puntería firme / Zoom mejorado** | Al apuntar (`Aim`), acerca más el FOV sobre el hombro y mejora la respuesta de apuntado (opción abierta: ligero bono de daño a la cabeza o mayor cadencia/alineación más rápida). |
| 3 | 600 | **Reserva de campaña** | Aumenta la munición máxima transportable (`+50%` de reserva) y/o concede una caja de munición portátil adicional al iniciar (`FieldCrates` +1, o más usos por caja para apoyar al equipo). |
| 4 | 1000 | **Fusil de dotación** | Empieza cada misión ya equipado con el fusil Tier 2 en el espacio 1 (conservando el machete en el espacio 2), sin depender de recogerlo en el mapa. |

### Decisiones abiertas antes de programar
1. **Orden y equilibrio:** confirmar si el orden `N1 Recarga -> N2 Zoom/Apuntado -> N3 Munición/Caja -> N4 Inicio con fusil` refleja la curva buscada.
2. **Caja de munición portátil (`G`):** actualmente todos los operadores empiezan con `1` caja de campaña (`PlayerCombat.FieldCrates = 1`). Decidir si el resto baja a `0` (como ocurrió con los botiquines para Médico) o si el resto conserva `1` y Fusilero N3 sube a `2` cajas (o mayor reserva + 2 cajas).
3. **Bono de apuntado en N2:** confirmar si es solo mayor zoom de cámara (FOV más cerrado en `ShoulderCamera`) o si también suma un bono ligero de precisión/daño en disparos a la cabeza.
4. **Reintentos y checkpoints:** en normal restaurar instantánea del checkpoint; en difícil o reinicio completo restaurar el fusil inicial (si N4) y la reserva/cajas iniciales.

## 3. Borrador de dirección visual y producción Blender (`ART-RF-01`)

Basado en la referencia visual aportada por el autor, adaptado al estilo PBR semirrealista estilizado de *Línea de Ruptura* y a las lecciones de `ART-UG-03`, `ART-GR-01` y `ART-GR-02`.

### Identidad visual y silueta
- **Complexión y estatura:** hombre robusto, corpulento y musculoso (~`1.86–1.88 m`, hombros más anchos que Granadero y silueta claramente distinta a Ugeer y Granadero incluso de espaldas).
- **Cabeza y rostro:** cabeza rapada/calva con cráneo limpio, piel bronceada/morena, perilla corta discreta y gafas tácticas oscuras rectangulares envolventes. Cuello anatómico continuo hacia la camiseta interior, sin salientes de nuca ni cuellos rígidos que deformen mal.
- **Indumentaria principal:** camiseta deportiva desgastada estilo jersey negro carbón con franjas rojas carmesí atenuadas, bordes blanco roto y número `12` cuarteado en pecho y espalda, sobre camiseta interior blanca de cuello redondo.
- **Brazos y manos:** antebrazos descubiertos con tatuajes tribales polinesios en tinta negra oscura, reloj metálico grueso en muñeca izquierda y manos descubiertas (contraste visual frente a los guantes de Granadero y Ugeer).
- **Equipo de Fusilero (lectura de rol sin tapar retícula):**
  - Cinturón táctico robusto con **dos portacargadores dobles de fusil 5.56 mm** en cadera izquierda (apoya la lectura de recarga rápida), funda con cuchillo táctico en cadera derecha y cadena corta compacta sujeta al bolsillo izquierdo (sin física colgante).
  - **Mochila/bolsa táctica de munición compacta** en la zona media-baja de la espalda (sin sobresalir por encima de los hombros ni invadir el hombro derecho al apuntar), con cargadores de repuesto visibles y estética de caja de munición portátil.
  - Pantalón cargo caqui/arena reforzado en rodillas y botas tácticas oscuras apoyadas en `Z = 0.0000 m`.

### Restricciones técnicas obligatorias para Blender y Unity
- **Fuente editable y script:** `ArtSource/Characters/Rifleman/Rifleman.blend` + generador reproducible `Tools/Art/build_rifleman.py`, exportando `Game/Assets/_Project/Art/Characters/Rifleman/Rifleman.fbx` y atlas PBR `2048 × 2048` en Cycles (`M_Rifleman_Body.mat`, 1 solo material URP/Lit).
- **Esqueleto y Avatar Humanoid:** 52 huesos compatibles con `MannequinGameplay.controller`, mapeo explícito de `Chest -> Chest` en `HumanDescription`, escala `[1, 1, 1]`, máximo 4 influencias normalizadas por vértice y pesos continuos en deltoides/hombros.
- **Cámara y poses (`ART-UG-03` / `ART-GR-01`):**
  - Hombro derecho y parte superior de la espalda despejados para no tapar la retícula al apuntar ni atravesar la culata del fusil.
  - Validar `WeaponGrip` con los 5 equipos (`Pistol`, `Rifle`, `Machete`, `Bat`, `Botiquín en mano`), contacto palmar en guardamanos de fusil, `CrouchCentered` con ambas botas planas en el suelo y golpes en capa superior (`MeleeUpper` / `BatSwingUpper`).
- **QA Blender obligatorio:** ejecutar `.agents/skills/blender-asset-qa/scripts/qa_check.py --profile game` (`0` errores, `0` z-fighting, `0` islas flotantes, `0` n-gons, `ground_z = 0.0`).

### Hojas de referencia generadas
- `ArtSource/Characters/Rifleman/References/Rifleman_Turnaround_Ortho.jpg`
- `ArtSource/Characters/Rifleman/References/Rifleman_Front3Q_Detail.jpg`
- `ArtSource/Characters/Rifleman/References/Rifleman_Back3Q_Gear.jpg`
