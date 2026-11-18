# CLASS-PROGRESSION-01 · Monedas y niveles de personaje

2026-11-17. PROG-01A, ECON-01A, SAVE-01A y CLASS-01A. Diseño vigente en GDD.md, apartados 6.2 y 8.

## Decisión del autor

Cada personaje recibe sus propias monedas al jugar misiones con él. Los niveles se compran en orden y cada compra desbloquea una habilidad o mejora. La dificultad difícil concede más monedas. No existe XP ni subida de nivel automática.

Como ejemplos de balance inicial el autor indicó 300, 400, 600 y 1000 monedas para cuatro niveles y 100–150 monedas por misión normal. Los importes definitivos y la recompensa al fallar quedan abiertos.

## Implementación actual

ClassProfile guarda créditos y la compra de Reserva de emergencia de Médico en PlayerPrefs por índice de clase. Un éxito individual concede 100 créditos, con independencia de dificultad. GameSession impide repetir el pago del mismo resultado mientras SoloReward sea mayor que cero. Un reintento reinicia esa marca para la nueva tentativa. Faltan niveles secuenciales, catálogo de habilidades y recompensa cooperativa.

Granadero conserva Combatant = 0 y Médico conserva Medic = 1. La migración debe mantener saldos y la compra previa de Médico.

## Propuesta de habilidades pendiente de aprobación

| Clase | Nivel 1 | Nivel 2 | Nivel 3 | Nivel 4 |
| --- | --- | --- | --- | --- |
| Granadero | Granada de fragmentación con daño y empuje | Una carga adicional | Mayor área de empuje | Recibir una carga al completar una defensa, hasta el límite |
| Médico | Usar botiquín sobre sí mismo o un aliado cercano | Reserva de emergencia, un botiquín inicial | Curación más rápida | Más salud restaurada por botiquín |
| Técnica | Barricada desplegable que retrasa infectados | Mayor resistencia de barricada | Colocación más rápida | Una carga adicional |
| Explorador | Pulso que marca amenazas y recursos próximos | Marcas más duraderas | Mayor radio | Menor tiempo de reutilización |

Toda clase debe completar la misión en solitario. Granadas, cura a aliados, barricadas y pulso son funcionalidades propuestas. Las granadas del modelo del Granadero siguen siendo utilería.

## Primer incremento propuesto

1. Cuatro niveles secuenciales, costes visibles, saldo por personaje y compra única.
2. Recompensa sugerida de 150 monedas en normal y 225 en difícil. Mantener cero al fallar en el primer incremento, sujeto a confirmación del autor.
3. Guardado versionado con migración, escritura recuperable y tratamiento de datos inválidos. El Médico que ya compró Reserva de emergencia conserva el efecto y recibe el nivel equivalente sin pagar otra vez.
4. Catálogo de Granadero y Médico con efectos funcionales aceptados. No cobrar por efectos que todavía no existen.
5. Resultados, compra, checkpoint, reinicio difícil, doble cobro, cierre/reapertura y verificación host/cliente.

El pago se liquida una vez por tentativa. Un identificador y recibo persistente deben impedir doble cobro al repetir resultados o reiniciar el juego.
