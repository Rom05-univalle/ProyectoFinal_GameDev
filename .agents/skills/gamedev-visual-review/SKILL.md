---
name: gamedev-visual-review
description: Define y revisa dirección visual de pantallas y HUD de Unity. Usar antes de crear interfaces o al evaluar legibilidad, jerarquía, coherencia y estados.
---

Consulta GDD y referencias aceptadas. La sala inicial es un menú con personajes visibles; el refugio jugable es ampliación. No conviertas referencias a World War Z, Fortnite o terror en una decisión automática de estética final.

## Propuesta visual

Define objetivo, acción principal, información necesaria y estados de la pantalla solicitada. Si falta dirección presenta una propuesta revisable de composición, tipografía, paleta y espaciado. Conserva decisiones aceptadas en documentación y recursos compartidos, sin diseñar un sistema completo para un arreglo pequeño.

Usa ui para detectar el framework y la skill especializada correspondiente. Instalar guías de uGUI y UI Toolkit no decide mezclarlos. Mantén jerarquías, assets y referencias serializadas; evita reconstruir UI en runtime para suplir edición.

## Comprobación renderizada

Revisa Game View a la resolución objetivo y otra relación de aspecto pertinente. Comprueba español con textos largos, contraste sobre el juego, jerarquía, alineación, áreas seguras y solapamientos. No evalúes únicamente código o jerarquía.

Revisa estados normal, foco/hover, pulsado, deshabilitado, carga, vacío y error cuando correspondan. Navegación y selección necesitan feedback visible; el color no será la única señal. El HUD cooperativo distingue jugador local, compañeros, objetivo y amenazas sin saturar.

Para pantallas de red incluye esperando, listo y fallo/retorno según alcance. Ofrece acciones útiles al jugador y conserva diagnóstico técnico fuera del flujo de producto.

Entrega captura del resultado y hallazgos corregidos o pendientes. Separa verificación técnica de aprobación visual humana. No uses emojis ni decoración para suplir iconografía diseñada.
