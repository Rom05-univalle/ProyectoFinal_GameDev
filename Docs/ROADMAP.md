# Calendario y alcance hasta la entrega

Fecha de elaboración: 2026-10-28. Entrega final confirmada: martes 1 de diciembre de 2026. Revisiones confirmadas: martes y jueves. Dedicación humana orientativa: unas diez horas semanales o más según disponibilidad; aproximadamente cinco semanas de trabajo. Las fechas intermedias son objetivos propuestos, no una promesa de contenido sin validación.

## Principio de trabajo

Conseguir una ruta jugable de inicio a resultado pronto, incluso con geometría y presentación provisionales. Ampliar sobre una base comprobada. El tiempo de generar código con IA no reemplaza prueba humana, assets, integración ni depuración de red.

## Objetivos para revisiones

Actualizado al 2026-12-02 (`067ce6f`): ya están integrados y validados en Play Mode los cuatro operadores con árboles de 4 niveles (`CHAR-POLISH-01`, `CLASS-PROGRESSION-02`), el paquete cooperativo (`COOP-FEEDBACK-01/02`, recarga automática, build coop validada en 2 procesos el 26/11), los **tres primeros capítulos jugables encadenados** (`Mission01` «Abrir paso», `Mission02` «Avenida cortada», `Mission03` «Línea subterránea`), la estabilización física de escaleras/pendientes (`MISSION03-03`) y el blindaje global anti-pantalla negra en cámara Opción A (`CAMERA-WALL-GUARD-01`). Siguiente bloque activo: diseñar y producir el **Nivel 4 (`Mission04`)** continuando desde la salida del tren subterráneo rumbo al Laboratorio, antes de cerrar pruebas humanas/cooperativas en `2+` clientes y generar la nueva build Windows x64. [Estado](STATE.md) · [Plan Nivel 4](Tasks/MISSION04-PLAN.md) · [Guía de prueba](MVP_RESUME.md).

| Fecha | Objetivo propuesto | Evidencia mínima |
| --- | --- | --- |
| Jueves 29 de octubre | Revisión GDD, briefing y entorno inicial | Decisiones abiertas anotadas, entorno preparado con evidencia y revisión de compatibilidad Fusion pendiente |
| Martes 3 de noviembre | Base de control y conexión | Dos clientes y cámara normal/apuntado; estado real de locomoción |
| Jueves 5 de noviembre | Primera ruta jugable en geometría provisional | Iniciar una misión pequeña, cumplir una etapa y llegar a resultado |
| Martes 10 de noviembre | Acción y cooperación | Estado de combate, cuerpo a cuerpo y ayuda; sin fingir acciones completas |
| Jueves 12 de noviembre | Primera misión repetible y evaluable | Flujo completo de éxito/fracaso y lista de problemas de respuesta |
| Martes 17 de noviembre | Variedad y progreso | Segundo flujo de objetivos compatible y primera mejora persistente |
| Jueves 19 de noviembre | Presentación e historia | UI/animación/audio del contenido existente y narrativa del alcance acordado |
| Martes 24 de noviembre | Cierre de funciones y revisión de rúbrica | Decidir recortes explícitos, medir contenido y preparar demostración |
| Jueves 26 de noviembre | Candidata de entrega | Build Windows probada entre equipos, errores pendientes priorizados |
| Martes 1 de diciembre | Entrega final | Ejecutable, GDD coherente, créditos/licencias y evidencia de pruebas |

El objetivo del 5 de noviembre es una primera ruta jugable, no toda la lista de funciones terminada. Agachado, salto y esquiva permanecen incluidos en el alcance inicial del controlador; su terminación debe comprobarse y registrarse individualmente, sin ocultar retrasos.

## Límites y recortes explícitos

El GDD describe un objetivo amplio. Antes de producir varios mapas de campaña y variantes de misión y múltiples árboles de perks, medir el esfuerzo de una misión completa y acordar la selección final. Una misión pequeña pulida no demuestra por sí sola contenido para un día: resolver la rúbrica con el docente cuanto antes.

Si el avance no sostiene el objetivo, proponer recortar cantidad de mapas, variantes de armas, ventajas, diálogos o efectos. Mantener la identidad aceptada: cámara, movilidad, cooperación, campaña de avance/aguante, checkpoints, perks y respuesta. No retirar requisitos confirmados silenciosamente ni añadir refugio jugable, bots aliados o sistemas de supervivencia por interés aislado.

Reservar del 24 de noviembre en adelante principalmente para correcciones, pruebas y entrega. Registrar cualquier excepción y su coste. Historia breve con inicio/cierre y algunas escenas básicas confirmada. Jugar solo es requisito; bots aliados por evaluar. Personajes con especialidad propia y checkpoints normales/reinicio difícil en recorridos confirmados; perks concretos aún abiertos.

Preparación técnica y recomendaciones de paquetes: PREDEVELOPMENT.md. No adelantar instalaciones para completar una fecha del calendario.
