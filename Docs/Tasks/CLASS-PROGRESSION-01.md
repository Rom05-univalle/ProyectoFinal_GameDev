# CLASS-PROGRESSION-01 · Elenco, monedas y habilidades

## Incremento del 24 de noviembre

La implementación sustituye los valores del prototipo descrito más abajo. Precios comunes de 150/250/350/450, victoria de 200, pago parcial por etapa y cuatro nodos por operador. Véanse [el diseño vigente](../GDD.md) y [las verificaciones y pendientes](../Tests/CLASS-PROGRESSION-02.md).

Actualizado el 2026-11-23. Relacionado con CLASS-01A, PROG-01A, ECON-01A, UI-01A y SAVE-01A. El diseño vigente está en las secciones 6.2, 8 y 11 del [GDD](../GDD.md).

## Encargo previo del 23 de noviembre

Completar los árboles de habilidades definitivos de las cuatro clases (`Granadero`, `Médico`, `Fusilero` y `Bombero`), fijar precios finales y monedas por clase, y realizar una remodelación considerable de la interfaz de Clases/Mejoras, menú y opciones inspirada en los nodos circulares con icono de World War Z ([REF-09](../References/Visual/REF-09-wwz-clases.png), [REF-11](../References/Visual/REF-11-wwz-compra-perks.png), [REF-08](../References/Visual/REF-08-wwz-opciones.png); iconos y assets propios según [README visual](../References/Visual/README.md)). Antes de modificar Unity o el GDD, acordar con el autor el árbol completo de nodos, efectos solo/cooperativo, costes e ingresos por dificultad.

## Elenco antes del incremento

| Clase visible | Identificador persistido | Estado |
| --- | --- | --- |
| Granadero | `Combatant = 0` | Personaje jugable renovado con escultura PBR 2048 px, botas y rig `+Z` (`ART-GR-03`) más cuatro niveles de prueba de granada lanzable (`GR-ABILITY-01`, pagos 150 normal / 225 difícil). Árbol completo por cerrar con el autor. [ART-GR-03](../Tests/ART-GR-03.md) · [GR-ABILITY-01](../Tests/GR-ABILITY-01.md). |
| Médico (Ugeer) | `Medic = 1` | Personaje jugable remodelado integralmente desde cero con melena larga en capas, polera táctica carbón de manga corta, cuello estilizado, rostro femenino refinado, visor translúcido, botas esculpidas, PBR 2048 px y rig `+Z` (`ART-UG-06`, primera valoración visual positiva del autor). Conserva «Reserva de emergencia» en el prototipo; árbol definitivo por cerrar. [ART-UG-06](../Tests/ART-UG-06.md) · [ART-UG-05](../Tests/ART-UG-05.md). |
| Fusilero | `Technician = 2` | Personaje jugable renovado con escultura robusta PBR 2048 px, botas y rig `+Z` (`ART-RF-02`, equipo inicial pistola y machete). Borrador de 4 niveles pendiente de aprobación. [ART-RF-02](../Tests/ART-RF-02.md) · [Borrador](CLASS-RIFLEMAN-DRAFT.md). |
| Bombero | `Scout = 3` | Especialista cuerpo a cuerpo renovado con escultura PBR 2048 px, botas, rig `+Z` y hacha de rescate equipada al inicio (`ART-FF-03`). Niveles comprables pendientes. [ART-FF-03](../Tests/ART-FF-03.md) · [CLASS-FIREFIGHTER-01](CLASS-FIREFIGHTER-01.md). |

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

Para Médico revisar si «Reserva de emergencia» encaja como nivel 1 del árbol definitivo. Para Fusilero revisar el [borrador de 4 niveles](CLASS-RIFLEMAN-DRAFT.md) y para Bombero definir sus 4 niveles comprables alrededor del combate cuerpo a cuerpo y el hacha de rescate.

## Compatibilidad del perfil

`ClassProfile` conserva las claves de PlayerPrefs por índice de clase y añade el nivel del Granadero y el último recibo de misión. Al guardar una compra o resultado se escribe la ficha del personaje en una sola operación. El ciclo previo de Médico documenta la prueba de «Reserva de emergencia». [UI-CLASS-01](../Tests/UI-CLASS-01.md).

Puntos de entrada para la próxima implementación de árboles completos, economía final y rediseño UI: [ClassProfile](../../Game/Assets/_Project/Progression/Scripts/ClassProfile.cs) guarda el perfil local; [GrenadierLevels](../../Game/Assets/_Project/Progression/Scripts/GrenadierLevels.cs) sirve de base secuencial actual de 4 niveles; [ClassMenu](../../Game/Assets/_Project/UI/Scripts/ClassMenu.cs) y [FrontEnd](../../Game/Assets/_Project/UI/Scripts/FrontEnd.cs) gobiernan la UI de Clases/Mejoras y menús en `MainMenu.unity`; [GameSession](../../Game/Assets/_Project/Networking/Scripts/GameSession.cs) conecta la clase con el inicio y la recompensa individual; [PlayerPresentation](../../Game/Assets/_Project/Player/Scripts/PlayerPresentation.cs) elige el visual del personaje. Referencias visuales WWZ para nodos circulares, compra y opciones: [REF-09](../References/Visual/REF-09-wwz-clases.png) · [REF-11](../References/Visual/REF-11-wwz-compra-perks.png) · [REF-08](../References/Visual/REF-08-wwz-opciones.png).

## Criterios para el futuro incremento jugable

Tras acordar el diseño, delimitar una primera habilidad funcional y su efecto visible. Mostrar saldo, coste y efecto antes de comprar. Verificar que una misión paga una vez a la clase jugada, que la compra respeta el orden y que saldo y compra sobreviven al cierre. Preservar saldos y «Reserva de emergencia» al migrar. Verificar checkpoint y reinicio difícil según las reglas acordadas y probar host y cliente en la misma revisión si cambia el flujo cooperativo.
