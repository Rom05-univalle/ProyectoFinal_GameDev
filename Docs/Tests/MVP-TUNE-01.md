# MVP-TUNE-01 — Infectados, cuerpo a cuerpo y voltereta

Fecha 2026-11-08. MOV-01B, MOV-01C y ANIM-01B. Decisión del autor registrada en GDD y PDF: infectados inspirados en The Last of Us y prueba de voltereta evasiva.

El infectado persigue a 2.7 m/s frente a 1.35 m/s. Se usa Jog_Fwd_Loop y un barrido amplio derivado de Sword_Attack sin arma en el enemigo. Ambos son clips provisionales. Se ajustó el inicio del ataque a 1.65 m y se alargó su preparación a 0.55 s. Un impacto del machete cancela la preparación y mantiene al menos 0.65 s antes del siguiente ataque. El jugador todavía puede recibir daño si el infectado conecta primero.

El fusil conserva la capa superior de agarre y el IK de mano izquierda al correr. Alt activa Roll terrestre de 0.55 s con movimiento del controlador y colisión normal. Se mantiene el coste de resistencia, la protección parcial y la cancelación de recarga. Se conserva la geometría y colisión de las franjas. La presentación ignora pérdidas de contacto que duran menos de 0.10 s y no elevan el cuerpo más de 0.12 m.

Comprobación breve en Unity 6000.5.6f1 vía Coplay. Compilación completada. Ambos infectados usaron Jog_Fwd_Loop con speed 2.7. Con preparación controlada, un golpe dentro de alcance redujo la salud enemiga en 30 y desactivó WindupTimer. Carrera de z=19 a z=24.465 por la ruta con ocho BoxCollider RouteMark activos: Run con capa de arma, sin Land en la muestra. El estado Dodge reprodujo Roll. Unity importó Roll como Humanoid y los controllers conservaron todas sus referencias. Blender reimportó 24 acciones. Se regeneró el PDF y se revisó la página del registro de decisiones.

Sin build por petición del autor. La comprobación fue Single con posiciones y entrada preparadas. Pendiente revisión visual del contacto de ambas manos, silueta de voltereta y barrido, balance del cuerpo a cuerpo y comprobación cooperativa. El ejecutable previo no incluye estos cambios. Probar Mission01 en Play: cruzar una franja, correr con fusil, pulsar Alt y golpear durante la preparación de un infectado. ProjectSettings.asset tenía un cambio local previo que queda fuera del commit.
