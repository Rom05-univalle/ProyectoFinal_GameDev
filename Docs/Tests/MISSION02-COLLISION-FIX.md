# MISSION02-COLLISION-FIX — Eliminación de muros invisibles y atascos entre autos, farolas y fachadas

- **Fecha:** 28 de noviembre de 2026
- **Escenas actualizadas:** `Game/Assets/_Project/Scenes/Mission02.unity` y `Game/Assets/_Project/Scenes/Mission01.unity`
- **Causa raíz detectada:**
  1. **Farolas (`City_StreetLamp`, `9` en `Mission02`, `3` en `Mission01`):** su `BoxCollider` cubría el brazo aéreo (`2.24 m` de ancho, desplazado `-0.88 m`), creando un muro invisible de `1.80 m` a ras del suelo entre acera y calzada que bloqueaba huecos visibles junto a autos.
  2. **Semáforos (`City_TrafficLight`, `2` en `Mission02`):** su `BoxCollider` cubría el brazo horizontal superior (`3.66 m` de ancho, desplazado `-1.57 m`), generando una barrera invisible de `3.18 m` sobre la calzada y la acera junto al autobús bloqueando la avenida.
  3. **Fachadas (`City_Facade_Apartment` y `City_Facade_Shopfront`, `33` en `Mission02`):** sus `BoxCollider` incluían cornisas, balcones y toldos superiores (`0.94–1.14 m` por delante de la pared de planta baja), reduciendo drásticamente el ancho útil de las aceras.
  4. **Vehículos y volúmenes `AntiClimbVolume` (`8` en `Mission02`, `3` en `Mission01`):** los `BoxCollider` incluían el ancho de espejos y los `AntiClimbVolume` añadían `+0.16 m` horizontales extra a la altura del torso (`y >= 0.85 m`), generando bordes invisibles alrededor de cada vehículo.
  5. **3 puntos estrechos físicos en `Mission02`:** `Ave_Blockade_Bus <-> Ave_Traffic_W` (`0.73 m`), `Plaza_Sedan2 <-> Plaza_LampE2` (`0.96 m`) y el hueco falso detrás de la marquesina `Ave_BusStop_W <-> Ave_W_04` (`0.41 m`).

## Correcciones aplicadas

- **Farolas (`City_StreetLamp`):** `BoxCollider` ajustado solo al poste real (`0.34 × 6.18 × 0.34 m`, centro `(0, 3.09, 0)`) + `NavMeshModifierVolume` de poste (`0.42 × 2.50 × 0.42 m`, `Not Walkable`).
- **Semáforos (`City_TrafficLight`):** `BoxCollider` ajustado solo al poste real (`0.44 × 5.70 × 0.50 m`, centro `(0, 2.85, 0.04)`) + `NavMeshModifierVolume` (`0.52 × 2.50 × 0.58 m`).
- **Fachadas (`Mission02`):** `BoxCollider` recortado a la pared de planta baja (`size.z = 3.33 m` en `Apartment`, `3.36 m` en `Shopfront`), devolviendo `~1.0 m` completo de acera transitable sin toldos ni balcones invisibles.
- **Vehículos + `AntiClimbVolume` (`Mission02` y `Mission01`):**
  - `City_CarSedan`: cuerpo `1.92 × 1.42 × 4.62 m`; `AntiClimbVolume` al ras interior `1.88 × 3.10 × 4.58 m` desde `y = 1.00 m`.
  - `City_CargoVan`: cuerpo `2.16 × 2.41 × 5.46 m`; `AntiClimbVolume` `2.12 × 3.00 × 5.42 m` desde `y = 1.10 m`.
  - `City_TransitBus`: cuerpo `2.66 × 3.18 × 10.40 m`; `AntiClimbVolume` `2.62 × 3.00 × 10.36 m` desde `y = 1.20 m`.
  - `NavMeshModifierVolume` (`Not Walkable`) ajustado a la carrocería en todos los vehículos (incluidos los 4 sedanes de `Mission02`).
- **Ajustes de posición en `Mission02`:**
  - `Ave_Traffic_W` movido `1.4 m` al sur (`Z = 48.00`): holgura con `Ave_Blockade_Bus` pasa de `0.73 m` a **`2.07 m`**.
  - `Plaza_Sedan2` desplazado ligeramente (`(46.20, 0.12, 90.10)`): holgura con `Plaza_LampE2` pasa de `0.96 m` a **`1.83 m`**.
  - `Ave_BusStop_W` apoyada al ras contra la fachada (`X = -7.15`): holgura trasera `0.00 m` (elimina el hueco falso de `0.41 m` y amplía la acera frontal).
- **Rehorneado de `NavMeshSurface`** en `Mission02.unity` y `Mission01.unity`.

## Validación ejecutada

- Auditoría geométrica de holguras borde a borde en `Mission02.unity`: **`0` puntos estrechos (`0.05–1.05 m`)** en toda la escena; todos los pasos entre autos, farolas, semáforos y fachadas tienen **`>= 1.83 m`** (cápsula de jugador = `0.61 m`, escalón acera = `0.08 m << 0.25 m` `stepOffset`).
- `NavMesh` de `Mission02.unity`: **`42/42`** anclas válidas (`29/29` spawns de infectados + `13/13` estaciones/armas/botiquines), `PathComplete` en todos los corredores revisados.
- Barridos reales `Physics.CapsuleCast` (`radio = 0.30 m`) en Play Mode en `Mission02` (`0` errores en Console):
  - Pasos libres en `Ave_Sedan_02 <-> Ave_LampW_1`, `Ave_LampW_1 <-> Ave_W_04`, `Ave_Van_01 <-> Ave_LampE_1`, `Ave_LampE_1 <-> Ave_E_03`, `Ave_Blockade_Bus <-> Ave_Traffic_W`, `Plaza_Sedan1 <-> Plaza_LampW1` y `Plaza_Sedan2 <-> Plaza_LampE2`.
  - `AntiClimbVolume` confirmado activo sobre `Ave_Sedan_01` (`Layer 2` detiene saltos a `y = 2.2 m` sin sobresalir lateralmente).
- Evidencia visual en Play Mode:
  - [M2Fix_01_AvenueSedanLamp.png](Evidence/CAMPAIGN-ENV-01/M2Fix_01_AvenueSedanLamp.png)
  - [M2Fix_02_PlazaSedanLamp.png](Evidence/CAMPAIGN-ENV-01/M2Fix_02_PlazaSedanLamp.png)
