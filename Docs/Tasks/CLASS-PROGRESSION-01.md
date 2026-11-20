# CLASS-PROGRESSION-01 · Elenco, monedas y habilidades

Actualizado el 2026-11-19. Relacionado con CLASS-01A, PROG-01A, ECON-01A y SAVE-01A. El diseño vigente está en las secciones 6.2 y 8 del [GDD](../GDD.md).

## Próximo encargo

Definir con el autor las dos clases que faltan y las habilidades de los cuatro personajes. Primero recoger sus ideas para cada rol. Para cada habilidad, acordar qué hace, cómo se usa en solitario y en equipo, y qué cambia con cada nivel comprado. La implementación se delimita después de aprobar ese diseño.

## Elenco en la revisión actual

| Clase visible | Identificador persistido | Estado |
| --- | --- | --- |
| Granadero | `Combatant = 0` | Personaje jugable y seleccionable. El equipo con granadas en el modelo es utilería. [ART-GR-01](../Tests/ART-GR-01.md) · [ART-GR-02](../Tests/ART-GR-02.md). |
| Médico (Ugeer) | `Medic = 1` | Personaje jugable y seleccionable. Tiene «Reserva de emergencia» en el prototipo. Las habilidades definitivas quedan por definir. [ART-UG-03](../Tests/ART-UG-03.md). |
| Técnica | `Technician = 2` | Plaza seleccionable con maniquí gris. Nombre, rol, apariencia y habilidades sujetos a decisión. |
| Explorador | `Scout = 3` | Plaza seleccionable con maniquí gris. Nombre, rol, apariencia y habilidades sujetos a decisión. |

Cada clase corresponde a un personaje de apariencia fija y se reserva a un participante por sala. Toda clase debe poder completar la misión en individual. Conservar los identificadores persistidos para mantener los saldos y selecciones existentes.

## Progresión acordada

- Las misiones pagan monedas al personaje que se jugó. Su saldo se gasta en sus propias mejoras y se conserva entre sesiones. El sistema usa solo monedas. Cada nivel se compra después del anterior.
- Difícil debe pagar más que normal. Como referencia inicial, el autor planteó 100–150 por misión normal y costes de 300, 400, 600 y 1000 para cuatro niveles. Importes y recompensa al fracasar quedan por acordar.

## Granadero · propuesta del autor

Cuatro niveles comprables como punto de partida provisional. Las granadas son la habilidad base propuesta para Granadero.

| Nivel | Mejora propuesta | Por definir |
| --- | --- | --- |
| 1 | Una granada por partida o nivel. | La unidad que repone la carga. |
| 2 | Dos granadas. | Inicio y reposición de cargas. |
| 3 | Recuperar una granada aproximadamente cada dos minutos, con un máximo de tres acumuladas. | Cargas iniciales y estado del temporizador al reintentar en normal o reiniciar en difícil. |
| 4 | Pendiente. | Efecto y balance con el resto de clases. |

Para Médico revisar si «Reserva de emergencia» encaja con lo que plantee el autor. Para las plazas de Técnica y Explorador, definir primero sus roles. En la siguiente conversación se completará la tabla de los cuatro personajes con el autor.

## Prototipo que debe seguir funcionando

`ClassProfile` guarda saldo y la compra de «Reserva de emergencia» en PlayerPrefs por índice de clase. `GameSession` acredita 100 al completar «Abrir paso» en individual en cualquier dificultad y evita repetir el abono al volver a mostrar el mismo resultado durante la sesión. El fracaso da cero en el prototipo. «Reserva de emergencia» cuesta 100 y da un botiquín al iniciar en individual. Llevan su propia aceptación la compra secuencial, la recompensa cooperativa, la persistencia del recibo y los nuevos efectos. [UI-CLASS-01](../Tests/UI-CLASS-01.md).

Puntos de entrada para una futura implementación. [ClassProfile](../../Game/Assets/_Project/Progression/Scripts/ClassProfile.cs) guarda el perfil local. [GameSession](../../Game/Assets/_Project/Networking/Scripts/GameSession.cs) conecta la clase con el inicio y la recompensa individual. [PlayerPresentation](../../Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs) elige el visual del personaje.

## Criterios para el futuro incremento jugable

Tras acordar el diseño, delimitar una primera habilidad funcional y su efecto visible. Mostrar saldo, coste y efecto antes de comprar. Verificar que una misión paga una vez a la clase jugada, que la compra respeta el orden y que saldo y compra sobreviven al cierre. Preservar saldos y «Reserva de emergencia» al migrar. Verificar checkpoint y reinicio difícil según las reglas acordadas y probar host y cliente en la misma revisión si cambia el flujo cooperativo.
