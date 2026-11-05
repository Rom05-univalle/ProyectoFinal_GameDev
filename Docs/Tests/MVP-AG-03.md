# MVP-AG-03 - Revisión visual de locomoción enemiga y agarre de fusil

Fecha: 2026-11-05.
Responsable: Antigravity (apoyo).
Modelo efectivo: Gemini 3.8 Flash High.
Entorno: Unity 6000.5.6f1, Fusion 2.1.3 Build 2390, Coplay 10.3.0.
IDs relacionados: ANIM-01B, AI-01A, CAM-01A, GEAR-01A.

## 1. Verificación visual y funcional

### A. Locomoción y ciclo de estados del infectado (InfectedGameplay / EnemyPresentation)
- **Persecución (Walk):** `EnemyPresentation` amortigua la velocidad entre ticks de red con ventana de 0.20 s (`movingUntil = Time.time + 0.2f`). El infectado mantiene el ciclo de pasos de `Walk_Loop` de manera continua sin reiniciar la mezcla ni parpadear a Idle en los frames intermedios de render. Muestreo runtime confirmó avance de `normalizedTime` continuo a lo largo de ciclos completos (medido hasta 5.39 sin reinicio).
- **Parada e Idle:** Al aproximarse a distancia de ataque (< 1.8 m), `NavMeshAgent.isStopped = true`. Transcurridos 0.20 s de inactividad de movimiento, la presentación realiza un crossfade limpio de 0.15 s hacia `Idle` (`Idle_Loop`), permaneciendo estable sin temblores.
- **Ataque (Melee):** Al activarse la ventana de ataque, transiciona a `Melee` con `AttackSerial`. Entre ataques sucesivos (cadencia de 1.5 s), alterna ordenadamente entre `Melee` e `Idle`.
- **Muerte (Down):** Con daño letal (`Health <= 0`), la comprobación de `!enemy.Alive` tiene prioridad absoluta, transicionando inmediatamente al estado `Down` con clip `Death01`. El modelo cae y descansa a ras del suelo sin hundimientos ni flotación.
- **Alcance respetado:** No se añadió carrera enemiga; el infectado permanece lento conforme al diseño del GDD.

### B. Agarre del fusil y orientación de muñeca (Player / WeaponGrip)
- **Reposo / Portación de fusil:** Con el fusil equipado, la capa superior `WeaponPose` (layer 1) ejecuta el estado `Aim` (`Pistol_Aim_Neutral`). `WeaponGrip` aplica peso posicional 1 a la mano izquierda hacia el transform `LeftHandForegrip` del prefab `Player.prefab`. La distancia medida entre el hueso `LeftHand` y el punto de agarre es de 0.0336 m (desfase anatómico natural entre pivote articular de muñeca y centro de la palma).
- **Orientación de muñeca:** `SetIKRotationWeight(AvatarIKGoal.LeftHand, 0)` conserva la rotación natural retargeteada del clip. La muñeca se mantiene alineada con el antebrazo (`LeftLowerArm`) sin torsión artificial, quiebres ni inversión forzada de ejes.
- **Apuntado (Aim):** Al apuntar, la orientación y posicionamiento de ambas manos se mantienen estables, activando el peso de `SetLookAt` sin desfasar el agarre del guardamano.
- **Cambio de arma:** Al alternar al machete (slot 1), la capa superior cambia a `SwordHold` (`Sword_Idle`) y el peso de IK cae limpiamente a 0. Al volver al fusil (slot 0), la mano izquierda reengancha de inmediato con suavidad en `LeftHandForegrip`, restaurando posición y pose sin saltos visuales ni torsión.

## 2. Diagnóstico de rutas permitidas
- `EnemyPresentation.cs`: Funcionamiento correcto según aceptación. No requiere cambios.
- `WeaponGrip.cs`: Orientación preservada y colocación de palma conforme a especificación. No requiere cambios.
- `Player.prefab` (`LeftHandForegrip`): Coordenadas locales `{x: 0, y: 0.005, z: 0.05}` y rotación alinean la palma con la geometría del fusil. No requiere modificaciones.
- `InfectedGameplay.controller`: Estados `Idle`, `Walk`, `Melee`, `Down` y velocidades configuradas operan correctamente con los crossfades gobernados por código.

## 3. Lo observado y lo no comprobado
- **Observado:** Pruebas en Play Mode en Unity 6000.5.6f1 con sesión Single iniciada y validada; inspección de capturas visuales de perfil, frente y tres cuartos; sondeo de matrices de transformación ósea y parámetros de Animator; consola limpia de excepciones de gameplay (cero errores C#).
- **No comprobado:** Sesión de red con dos clientes simultáneos (el ejecutable compilado existente es previo a las dos correcciones); prueba jugable humana prolongada de ergonomía/sensación de apuntado con periféricos físicos.

## 4. Propuesta de siguiente incremento (Opciones / UI)
A partir de los pendientes identificados en `Docs/MVP_RESUME.md`, se propone abordar como siguiente paso acotado:
- **Ajustes esenciales de control y audio en menú de pausa y principal:**
  1. Slider y persistencia local de sensibilidad de ratón (consumida por `LocalInputReader.sensitivity`).
  2. Toggle de inversión de eje Y para la cámara sobre el hombro (`ShoulderCamera`).
  3. Control básico de volumen maestro/efectos para disparos y golpes de machete.
- *Nota:* Esta propuesta queda a revisión de Codex y el autor; no se implementa en esta tarea conforme a AGENTS.md regla 16.
