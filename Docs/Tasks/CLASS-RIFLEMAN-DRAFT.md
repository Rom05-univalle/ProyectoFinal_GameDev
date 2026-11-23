# CLASS-RIFLEMAN-DRAFT · Borrador de clase Fusilero (habilidades y arte)

Actualizado el 2026-11-23. Plaza (`Technician = 2`) y arte final (`ART-RF-02`) ya integrados en `main`; queda abierta únicamente la sección 2 (borrador de 4 niveles de habilidades de Fusilero) antes de programar mejoras dentro del árbol completo de las cuatro clases. Relacionado con `CLASS-01A` y [CLASS-PROGRESSION-01](CLASS-PROGRESSION-01.md).

## 1. Plaza en el elenco (confirmada e integrada)

El elenco conserva los cuatro índices persistidos de `OperatorClass` (`0..3`) para no romper `PlayerPrefs` ni `LobbyRoom`:

| Índice | Estado actual en `main` | Referencia |
| --- | --- | --- |
| `0` (`Combatant`) | **Granadero** (jugable, renovado PBR `+Z`, granada 4 niveles) | [ART-GR-03](../Tests/ART-GR-03.md) · [GR-ABILITY-01](../Tests/GR-ABILITY-01.md) |
| `1` (`Medic`) | **Médico / Ugeer** (jugable, remodelado integral PBR `+Z`) | [ART-UG-06](../Tests/ART-UG-06.md) · [ART-UG-05](../Tests/ART-UG-05.md) |
| `2` (`Technician`) | **Fusilero** (confirmado y jugable, renovado PBR +Z) | [ART-RF-02](../Tests/ART-RF-02.md) |
| `3` (`Scout`) | **Bombero** (confirmado y jugable, renovado PBR +Z) | [ART-FF-03](../Tests/ART-FF-03.md) |

Queda abierto solo si Fusilero tendrá un nombre propio adicional al título de clase (como Ugeer para Médico).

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

## 3. Arte y producción Blender (completado en `ART-RF-01` y renovado en `ART-RF-02`)

El arte final de Fusilero se implementó y renovó bajo el estándar de [CHARACTER_PIPELINE](../CHARACTER_PIPELINE.md) (`Rifleman_Sculpt.blend`, `Rifleman.blend`, `Tools/Art/rifleman_sculpt.py`, `rifleman_boot.py`, `export_rifleman.py`, PBR `2048 × 2048`, botas reales, pesos 360° en cintura, rig `+Z`, `RiflemanAvatar` 51 huesos con `Chest -> Chest`, `Visual Rifleman` desempaquetado en `Player.prefab` y `macheteGuardLift = 45`). Ver evidencia completa en [ART-RF-02](../Tests/ART-RF-02.md).
