# ART-GR-02 · Revisión de integración y progresión

2026-11-17. Base 4eeb5d5. Revisión de código, prefab, importador y evidencias de ART-GR-01.

Git comenzó limpio. Se revisaron las correcciones f84e52c, b0b88de y 4eeb5d5. El Granadero usa Combatant = 0 y su apariencia fija, Médico usa Medic = 1. Los identificadores y el saldo por clase se conservan.

Consulta nueva mediante Coplay sobre Player.prefab confirmó Avatar válido y Humanoid, Chest asignado, escala unitaria, MannequinGameplay y referencias a Pistol, Rifle, Machete, Bat y Botiquín en mano. Se inspeccionaron las capturas existentes de comparación con Ugeer, fusil apuntado, ataque de machete y nuca. Las proporciones distinguen al Granadero y no se observa la inversión de las armas de las primeras revisiones de Ugeer en esas tomas. El acabado sigue estilizado.

La entrada nueva de Clases a Mission01 no completó una prueba independiente. La conexión devolvió una consulta sin resultado y se salió de Play Mode. Las pruebas de estados y equipamiento descritas en ART-GR-01 pertenecen a la revisión anterior de Antigravity. Quedan la prueba jugada completa y el cooperativo.

Se revisó ClassProfile y GameSession. Hay créditos por clase, recompensa de 100 por éxito individual y compra persistente de Reserva de emergencia. No hay niveles ni habilidades activas de Granadero. Las granadas del modelo son utilería.

El autor confirma monedas propias de cada personaje y compra escalonada de niveles. Costes, premios por dificultad y habilidades candidatas se registran en [CLASS-PROGRESSION-01](../Tasks/CLASS-PROGRESSION-01.md).
