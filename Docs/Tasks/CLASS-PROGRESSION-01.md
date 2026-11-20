# CLASS-PROGRESSION-01 · Elenco, monedas y habilidades

Actualizado el 2026-11-19. Relacionado con CLASS-01A, PROG-01A, ECON-01A y SAVE-01A. El diseño vigente está en las secciones 6.2 y 8 del [GDD](../GDD.md).

## Próximo encargo

Definir con el autor las dos clases que faltan y las habilidades de los cuatro personajes. Primero recoger sus ideas para cada rol. Para cada habilidad, acordar qué hace, cómo se usa en solitario y en equipo, y qué cambia con cada nivel comprado. La implementación se delimita después de aprobar ese diseño.

## Elenco en la revisión actual

| Clase visible | Identificador persistido | Estado |
| --- | --- | --- |
| Granadero | `Combatant = 0` | Personaje jugable con granada lanzable y cuatro niveles de prueba. [ART-GR-01](../Tests/ART-GR-01.md) · [GR-ABILITY-01](../Tests/GR-ABILITY-01.md). |
| Médico (Ugeer) | `Medic = 1` | Personaje jugable y seleccionable. Tiene «Reserva de emergencia» en el prototipo. Las habilidades definitivas quedan por definir. [ART-UG-03](../Tests/ART-UG-03.md). |
| Fusilero | `Technician = 2` | Personaje jugable con apariencia propia (`Visual Rifleman`, equipo inicial pistola y machete). Borrador de habilidades pendiente de aprobación. [ART-RF-01](../Tests/ART-RF-01.md) · [Borrador](CLASS-RIFLEMAN-DRAFT.md). |
| Bombero | `Scout = 3` | Especialista cuerpo a cuerpo. Primera prueba jugable con apariencia propia (`Visual Firefighter`), pistola y hacha de rescate equipada. [ART-FF-01](../Tests/ART-FF-01.md) · [CLASS-FIREFIGHTER-01](CLASS-FIREFIGHTER-01.md). |

Cada clase corresponde a un personaje de apariencia fija y se reserva a un participante por sala. Toda clase debe poder completar la misión en individual. Conservar los identificadores persistidos para mantener los saldos y selecciones existentes.

## Progresión acordada

- Las misiones pagan monedas al personaje que se jugó. Su saldo se gasta en sus propias mejoras y se conserva entre sesiones. El sistema usa solo monedas. Cada nivel se compra después del anterior.
- Difícil debe pagar más que normal. Como referencia inicial, el autor planteó 100–150 por misión normal y costes de 300, 400, 600 y 1000 para cuatro niveles. Importes y recompensa al fracasar quedan por acordar.

## Granadero · primer incremento jugable

Cuatro niveles comprables para probar en «Abrir paso». En nivel 0 se puede jugar con el equipo común. El nivel 1 abre la habilidad.

| Nivel | Coste | Efecto que se prueba |
| --- | --- | --- |
| 1 | 300 | Una granada al comienzo de la misión. |
| 2 | 400 | Dos al comienzo. |
| 3 | 600 | Empieza con dos. Repone una cada 120 s hasta tres. |
| 4 | 1000 | La explosión interrumpe a los infectados que sobreviven. |

Mantén Q para preparar y ver el arco. Suelta Q para ejecutar el lanzamiento. La explosión comprueba distancia y cobertura y afecta a los infectados. El checkpoint normal restaura las cargas y el tiempo restante guardados. Difícil repone el equipo inicial del nivel comprado. Los premios de prueba son 150 monedas en normal, 225 en difícil y cero por derrota. El saldo y la compra pertenecen al personaje jugado.

Para Médico revisar si «Reserva de emergencia» encaja con lo que plantee el autor. Para las plazas de Técnica y Explorador, definir primero sus roles. En la siguiente conversación se completará la tabla de los cuatro personajes con el autor.

## Compatibilidad del perfil

`ClassProfile` conserva las claves de PlayerPrefs por índice de clase y añade el nivel del Granadero y el último recibo de misión. Al guardar una compra o resultado se escribe la ficha del personaje en una sola operación. El ciclo previo de Médico documenta la prueba de «Reserva de emergencia». [UI-CLASS-01](../Tests/UI-CLASS-01.md).

Puntos de entrada para una futura implementación. [ClassProfile](../../Game/Assets/_Project/Progression/Scripts/ClassProfile.cs) guarda el perfil local. [GameSession](../../Game/Assets/_Project/Networking/Scripts/GameSession.cs) conecta la clase con el inicio y la recompensa individual. [PlayerPresentation](../../Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs) elige el visual del personaje.

## Criterios para el futuro incremento jugable

Tras acordar el diseño, delimitar una primera habilidad funcional y su efecto visible. Mostrar saldo, coste y efecto antes de comprar. Verificar que una misión paga una vez a la clase jugada, que la compra respeta el orden y que saldo y compra sobreviven al cierre. Preservar saldos y «Reserva de emergencia» al migrar. Verificar checkpoint y reinicio difícil según las reglas acordadas y probar host y cliente en la misma revisión si cambia el flujo cooperativo.
