# MVP-REVIEW-02 - Revisión de Antigravity y contraste de Codex

Fecha: 2026-11-05. Revisor externo: Antigravity, Sonnet 5.5 según entrega del autor. La revisión original fue de lectura, sin MCP, ejecución ni cambios. Codex contrasta los hallazgos con configuración y pruebas; no se equiparan hipótesis a fallos reproducidos.

| Punto | Contraste y acción |
| --- | --- |
| 1. Reintento de cliente rechazado | Intencional: SessionPresenter deshabilita reintentar en cliente y conserva salida al menú. Se documenta el motivo en RPC_Retry. La política cooperativa definitiva sigue pendiente. |
| 2. Oleada reiniciada tras checkpoint | Coincide con reiniciar enemigos y objetivo de la etapa, acordado por el autor. Se conserva inventario/recursos de llegada, no el progreso de la defensa. No es un guardado de cada enemigo. |
| 3. Lista local ante migración | Riesgo real si se añade migración de anfitrión. Ese sistema no está implementado; no se anuncia continuidad tras perder host. |
| 4. NavMeshAgent ausente | EnemyAgent exige NavMeshAgent y el prefab utilizado lo contiene. Riesgo de configuración futura, no fallo reproducido con el asset actual. |
| 5. Gate sin asignar | Referencia de Mission01 asignada. Se prueba la puerta en esa escena; no se añaden silencios para ocultar una escena mal configurada. |
| 6. Remaining antes de Spawned | Consumidor actual SessionPresenter comprueba Object.IsValid antes de leerlo. Mantener ese contrato en consumidores futuros. |
| 7. Doble Leave | No hay await entre Busy=false y LoadScene. No se confirmó ventana de segundo clic. Salida/nueva sesión comprobadas en Single. |
| 8. Error de inicio ocultado | Corregido: Shutdown respeta Busy durante inicio/salida y no recarga durante el fallo. Client contra sala inexistente produjo No se pudo iniciar: GameNotFound, Busy=false, Runner=null; mensaje conservado. |
| 9. Motor nulo | Prefab Player incluye PlayerMotor y NetworkCharacterController. No se reprodujo defecto con su configuración real. |
| 10. Salud inicial de proxy | Hipótesis de transición de réplica, no prueba de fallo. Requiere observar dos procesos; no se altera salud autoritativa para taparlo. |
| 11. Pickup duplicado | El propio análisis confirma que Ready=false impide segunda recogida en autoridad. Retraso cosmético de réplica no equivale a duplicación. |
| 12. Excepción entre entrega/despawn | Riesgo hipotético; no se encontró excepción concreta. No se añade transacción o catch que oculte causas sin reproducirlas. |

Además de esta revisión, el stack del usuario confirmó un fallo distinto: SessionPresenter leía Label/IsMedkit de pickups antes de Spawned o después de Despawned. WorldPickup y consumidores ahora guardan su ciclo de vida con Ready. Regresión dirigida registrada en MVP-FIX-01.md.

La revisión externa cubría código de misión/sesión/salud/pickups. El controlador, nuevas animaciones, retargeting y assets posteriores reciben autorrevisión de Codex; no se atribuyen a Sonnet.
