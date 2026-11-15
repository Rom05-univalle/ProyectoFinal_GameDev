# ART-UG-02 · Silueta y montajes de Ugeer

Revisión del 2026-11-15 en Blender 5.2.3 y Unity 6000.5.6f1. Sigue la integración de [ART-UG-01](ART-UG-01.md). Se trabajó en Blender visible con MCP y en Unity Play Mode con Coplay.

## Modelo

- Pantalón continuo de cadera a tobillos. La cadera y los muslos ganaron volumen, las rodilleras se estrecharon y el contorno baja desde gemelos a puños de bota. Se modelaron pliegues, bragueta y costuras. Se replegó la piel interior para cubrir el contacto bajo el cinturón. [Piernas](Evidence/ART-UG-02/blender-piernas.png) · [Flexión](Evidence/ART-UG-02/blender-flexion.png).
- Cuello reesculpido con transición hacia trapecio, mandíbula y collar. Pelo oscuro recogido y mechones bajo el casco cubren la nuca superior. El visor retiene el tinte rojizo con mayor opacidad. [Nuca](Evidence/ART-UG-02/blender-nuca.png) · [Visor](Evidence/ART-UG-02/blender-visor.png).
- Se hornearon de nuevo Albedo, Normal, Roughness y AO a 2048 × 2048. QA de Blender con 234 piezas cerradas en el cuerpo y el equipo y una en el visor. Cero islas invertidas, aristas abiertas, caras degeneradas, UV de área cero y vértices sin pesos en la malla exportada. Máximo tres pesos por vértice. La reimportación del FBX conservó los 52 huesos, escala unitaria y 80.266 triángulos de cuerpo y equipo más 368 de visor.

## Armas

El socket heredado del maniquí dejaba la parte superior de la pistola hacia abajo en reposo y cruzaba el machete y el bate a través del cuerpo. Cada arma de Ugeer se recalibró con su mango y su geometría importada. En pistola y fusil se alineó el marcador de boca con la salida visible. La mano izquierda apoya el mango de pistola al apuntar y el guardamanos de fusil.

- En guardia, la componente vertical del eje superior de la pistola pasó de −0,824 a +0,894. Se comprobó su orientación en [perfil](Evidence/ART-UG-02/a-pistola-perfil.png) y al [apuntar](Evidence/ART-UG-02/a-pistola-apuntada-perfil.png).
- En las poses observadas, la punta del machete y la del bate quedaron orientadas hacia delante y por el lado del pulgar. [Machete en guardia](Evidence/ART-UG-02/a-machete-frente.png) · [Arco de machete](Evidence/ART-UG-02/a-machete-arco.png) · [Bate en guardia](Evidence/ART-UG-02/b-bate-perfil.png) · [Arco del bate](Evidence/ART-UG-02/b-bate-arco.png).
- Al apuntar hacia abajo a 19° en cuclillas, la culata bajó de 16,5 a 7,5 cm por encima de la raíz de la cabeza y quedó a 16,5 cm hacia un lado. La palma permaneció en el guardamanos y el producto escalar del cañón con el objetivo redondeó a 1,000. [Perfil en cuclillas](Evidence/ART-UG-02/b-fusil-cuclillas.png) · [Vista posterior](Evidence/ART-UG-02/b-fusil-cuclillas-atras.png).

## Prueba jugada

MainMenu → Campaña individual → «Abrir paso» → Clases → Médico → Equipar. Dos recorridos desde MainMenu con entradas del jugador enviadas por Coplay al lector de comandos de Fusion. Se recorrió el acceso con oleadas normales. Fusil y bate se recogieron del banco con E y el botiquín se recogió del suelo. Los impactos corresponden a infectados activos en la escena. Los fotogramas de detalle usan una cámara temporal separada en Play Mode.

| Equipo | Resultado medido | Evidencia de combate |
| --- | --- | --- |
| Pistola | Impacto en el cuerpo a 11,9 m. Cargador 12 → 11 → 12 tras recargar. | [Disparo](Evidence/ART-UG-02/a-tiro-Pistol.png) |
| Machete | Contacto en el cuerpo del infectado a 0,9 m. | [Contacto](Evidence/ART-UG-02/a-contacto-Machete.png) |
| Fusil | Recogido del banco. Impacto en el cuerpo a 11,9 m. Cargador 30 → 29 → 30 tras recargar. | [Perfil al disparar](Evidence/ART-UG-02/b-fusil-perfil.png) |
| Bate | Recogido del banco. Contacto en el cuerpo del infectado a 0,9 m. | [Contacto](Evidence/ART-UG-02/b-contacto-Bat.png) |
| Salud y botiquín | 100 → 88 con un golpe. El golpe durante la cura dejó 76 y conservó el botiquín. Una cura posterior subió de 52 a 97, el HUD marcó 97 y la barra quedó en 0,970. El inventario terminó con cero botiquines. | [Interrupción](Evidence/ART-UG-02/b-cura-interrumpida.png) |

Tras ajustar la guardia de pistola y la posición de la culata, se repitieron las tomas de las cuatro armas y el segundo recorrido con disparo de fusil en cuclillas. Impactó a 11,9 m, recargó al máximo y el bate volvió a hacer contacto. La cura interrumpida conservó el botiquín y la siguiente subió de 76 a 100 con barra completa. Console devolvió cinco entradas de suscripción de Unity AI y cero errores del juego. [Disparo en cuclillas](Evidence/ART-UG-02/bf-fusil-perfil.png) · [Recarga de pistola](Evidence/ART-UG-02/a-recarga-Pistol.png) · [Recarga de fusil](Evidence/ART-UG-02/b-recarga-Rifle.png).

Para repetir, probar pistola y machete al entrar. En otro intento, equipar la segunda ranura y recoger el bate por el lado izquierdo del banco. Rodear el banco hacia delante, escoger la primera ranura y recoger el fusil. Avanzar hasta el primer botiquín por el lado derecho del tabique y esperar la oleada. Probar cada ataque y la recarga. Usar H después de recibir daño y volver a probar tras despejar el encuentro.

Quedan la aceptación artística del autor, el deslizamiento de pies y una comprobación en cooperativo. La validación de la vida cubre daño, barra, interrupción y curación en el acceso de Mission01.
