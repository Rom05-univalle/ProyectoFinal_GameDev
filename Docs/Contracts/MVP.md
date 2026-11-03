# MVP-03 - Contratos del primer incremento

Fecha: 2026-11-03. Responsable: Codex. Estado: contrato con implementación inicial en Mission01; validación integrada incompleta, pausa del autor. Fuente: GDD v0.3 y decisiones de las cuatro rondas. Ver fuentes Player/Networking/Combat/Missions/Equipment/UI y MVP_RESUME.md para el estado real.

## Límites

Unity 6000.5.6f1, Fusion 2.1.3 Build 2390, Coplay. Se usará un único flujo de simulación para solo y cooperativo; no crear un controlador offline paralelo. Host Mode es la propuesta técnica inicial; su cableado se verifica antes de implementar sesión. Controlador físico, predicción y APIs exactas Fusion siguen bajo responsabilidad Codex: no delegar sus implementaciones aún.

Organizar código nuevo por funcionalidad conforme gamedev-architecture: `Game/Assets/_Project/Player/Scripts/`, `Combat/Scripts/`, `Equipment/Scripts/`, `Missions/Scripts/`, `Networking/Scripts/`, `UI/`. Art/Characters y Scenes para contenido. Estas rutas sustituyen las rutas de código genéricas sugeridas en MVP_PLAN; no mover los Tests/Fusion existentes. No crear carpetas vacías ni frameworks genéricos.

## Entrada y estado

| Contrato lógico | Entrada | Resultado / propietario |
| --- | --- | --- |
| PlayerCommand | movimiento Vector2, orientación de vista, botones correr/agachar/saltar/esquivar/apuntar/disparar/recargar/interactuar/usar botiquín/cambiar espacio | Recogido solo para jugador local; adaptador Fusion bajo Codex. UI no mueve Transform. Pulsaciones se distinguen de botones mantenidos. |
| PlayerState | PlayerCommand y configuración | Posición/velocidad, postura, salud, stamina, acción actual; simulación de jugador. Cámara y animador solo consumen. |
| EquipmentState | selección de espacio 0/1 y petición de recogida por identificador | Dos espacios compartidos, EquippedSlot 0/1, WeaponId por espacio y munición. Autoridad valida cambio y recogida única. |
| MissionState | interacción validada, paso a zonas, tiempo de simulación y derrota | Stage, StageElapsed, Outcome y CheckpointId. Solo autoridad cambia etapas. |
| Presentation | instantánea de PlayerState, EquipmentState y MissionState | HUD/animación/audio/cámara locales. Sin cambiar salud, pagar ni completar misión. |

Nombres anteriores son vocabulario de contrato, no firmas compiladas ni exigencia de un bus global. No generar interfaces C# sin consumidor real. Los futuros encargos de código incluirán firmas concretas del módulo y su commit antes de asignarse; estos contratos ya permiten producir modelos y escena.

## Reglas invariantes

- Inicio pistola/machete; fusil cercano. Recogida sustituye arma equipada y deja anterior recuperable una sola vez. No tercer espacio de machete. Los modelos no contienen lógica.
- Correr, esquivar y atacar machete consumen stamina. Regenera tras pausa sin acciones consumidoras. Sin recurso, correr/esquivar se rechazan; machete permite golpe más lento/débil. Valores serializados de configuración, no decisiones incrustadas en clips.
- Esquiva corta cancela recarga y reduce parcialmente daño durante desplazamiento. Sin invulnerabilidad. Integración define y prueba interrupciones restantes antes de cerrar controlador.
- Salud modificada solo por simulación autorizada. Botiquín recogible/manual; capacidad, tiempo, cancelación y cantidad son decisiones pendientes antes del módulo de curación.
- Etapas: Advance, Hold, Exit; resultado None, Success o Failure. Activar una vez lleva a Hold; al terminar apertura lleva a Exit; llegada válida da Success. No mantener interacción ni defender integridad del mecanismo.
- Checkpoint antes de Hold. En normal: restaurar instantánea al llegar (equipo, salud, munición, stamina, botiquines y posición); enemigos/objetivos de etapa se reinician. Difícil reinicia misión. Autoridad de reset única, limpia disparos/objetos temporales que correspondan; equipo recogido se conserva según la instantánea, no según una carga inicial fija.
- Cinemáticas inicial/final sin doblaje; bloquean entrada del jugador local mientras se muestran, sin detener simulación de red. Sin árbol de perks/habilidades durante primer incremento.

## Contrato de arte para MVP-02C

Dos maniquíes humanoides grises propios: jugador y enemigo lento/resistente. Fuentes `.blend`, salida FBX, sin código Unity, sin dependencia de Unity para generar/importar. Escala métrica, vertical Z en Blender y conversión de ejes declarada al exportar; suelos a pies, escala aplicada. Personaje ~1,8 m como medida provisional de integración, no diseño final. Cuerpo con cabeza, torso, brazos/manos y piernas/pies reconocibles; silueta humana, no pila de cápsulas superpuestas.

Cada personaje con esqueleto humanoide exportable y pesos verificados; nombres/rutas de huesos estables. Separar controles y esqueleto exportado cuando corresponda. Pose neutra documentada; el futuro Avatar Humanoid se valida en Unity por Codex. No prometer compatibilidad por exportar. Clips no incluidos si no se crearon/probaron; enumerar faltantes. Un solo material gris mate inicial por personaje; enemigo distinguible por proporción/postura/silueta, sin decidir origen de infección ni arte final. Presupuesto orientativo de prueba <=15.000 triángulos por personaje; QA visual/deformación importa más que el número.

## Contrato de escena

Codex mantiene `Game/Assets/_Project/Scenes/Mission01.unity` y sus prefabs/materiales. Escena persistente construida en editor, no runtime ni mediante scripts de setup desechables. Acceso industrial con inicio seguro, primer avance, nicho de arma, checkpoint, patio de aguante/puerta y destino. Suelo continuo y colisiones simples; límites de prueba claros, espacio para salto/agachado/esquiva y cámara. Paredes, marcos, vigas/pilares, conducciones simples, materiales sobrios e iluminación que guíe ruta; sin comprar/importar entornos. Diseño semirrealista de volúmenes, sin afirmar acabado final.

Antes de scripts de gameplay, bloque de escena puede ser estático; no atribuirle puerta funcional, enemigos activos o misión implementada. No hacer depender contratos de haber terminado toda la escena.

## Verificación

Revisión documental: autoridad separada de presentación, dos ranuras consistentes, recursos/reglas aceptadas y pendientes identificados. SDK/versión instalados constan en NET-01A. Acceso Coplay comprobado hoy: health 10.3.0 e instancia Game@c9a511863acc5f62 en 6000.5.6f1 mediante protocolo HTTP; no se modificó escena ni se verificó Console/compilación. Contrato de arte revisado contra restricciones Blender del proyecto. Validación del controlador, animación, escena y red se ejecutará por tarea.
