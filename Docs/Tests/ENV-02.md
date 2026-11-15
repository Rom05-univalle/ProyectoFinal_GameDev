# ENV-02 · Variedad industrial y presión de infectados

2026-11-14, America/La_Paz. ART-01A / UI-01 / MIS-AV-01A. Base `03697fc`. Unity 6000.5.6f1, Coplay MCP y Blender 5.2.3.

## Implementado

- Mission01 añade retornos opacos sobre los cierres del perímetro en las transiciones a galería, patio y evacuación. Los dinteles tapan el espacio superior de los portones de galería y despacho. El acceso usa ladrillo, ventanas enmarcadas, palés con cajas y bidones y un generador. La galería combina revoco, esmalte verde y cerchas expuestas. Tres divisores bajos abren la vista hacia la otra mitad de la sala.
- El patio combina cuatro pinturas envejecidas, módulos cortos, dos pilas y variantes de refrigeración y tanque. La grúa tiene escaleras, descansos, carro, poleas, cables y un gancho curvo con pestillo. El follaje se concentra en muros, esquinas y zócalos. Las fuentes editables y materiales están en [ASSETS](../ASSETS.md).
- Resultados abre en estado normal tras éxito o derrota. El foco aparece con navegación explícita. El anfitrión conserva la opción de reintentar, y cada cliente puede volver al inicio.
- La autoridad de Fusion conserva el primer tramo de entrada en calma. A partir de ahí intenta generar refuerzos en cada etapa activa, con ventanas más intensas en las defensas. Cada candidato necesita NavMesh, ruta completa hacia un jugador vivo y 9 m de separación respecto a todos los jugadores vivos. Se filtra visibilidad y proximidad de otros infectados. Si falta una entrada válida, vuelve a buscar tras 1,5 s. El cupo cuenta cuerpos en su breve animación de caída antes de despawn.

| Presión | Criterio del equipo | Trayecto: cupo / grupo / pausa | Defensa: cupo / grupo / pausa |
| --- | --- | --- | --- |
| Reducida | Algún jugador caído o un vivo con ≤35 de salud | 2 / 1 / 12 s | 5 / 2 / 7 s |
| Normal | Salud mínima entre 35 y 75, sin caídos | 3 / 1 / 9 s | 8 / 3 / 5 s |
| Alta | Todos vivos con ≥75 | 4 / 2 / 7 s | 10 / 3 / 4 s |

Un cupo reducido frena los refuerzos nuevos y deja que los infectados presentes sigan actuando. Los tiempos de misión y reglas de checkpoint conservan su comportamiento.

## Verificado

- Blender. La fuente de ServiceWorks contiene 35 mallas y 59.592 triángulos, incluidos módulos que Unity coloca por separado. Se verificaron escala unitaria, aristas manifold, degeneraciones y orientación por volumen firmado relativo a cada isla, sin fallos en esas métricas. El comprobador general marca islas separadas y caras casi coplanares en vegetación y uniones. Las piezas se montan por sectores en Mission01 y las UV se solapan deliberadamente para usar mapas repetibles. Se revisaron cuatro ángulos de las dos variantes de carga y el ensamblaje final en Unity. El MCP de Blender no pudo conectar y se usó el ejecutable Blender 5.2.3 en segundo plano.
- Play Mode. Entrada desde MainMenu, Campaña individual, Nivel 1 e Iniciar misión. Con estados preparados de victoria y derrota, ambos botones de repetición se mostraron en su color normal y EventSystem quedó sin selección al abrir. Un movimiento con el mando virtual movió el foco a una opción.
- Cierres. 90 de 90 rayos a tres offsets y cinco alturas por lado detectaron malla opaca, y otros 90 de 90 detectaron colisión de escena en los mismos puntos. El eje de la ruta tuvo suelo en 177 de 177 puntos. Las capturas se tomaron con cámara colocada durante Play Mode.
- Presión. Con posiciones y etapas preparadas, las seis etapas de tránsito dieron grupos de dos con 100 de salud y uno con 30. Las tres defensas dieron tres y dos respectivamente. Se desactivó de forma temporal el recorte de portones para esta matriz y se restauró al finalizar. Con obstáculos activos y temporizadores de oleada adelantados, el acceso generó 14 infectados en siete ventanas y la primera defensa 30 en diez; se despejaron los enemigos entre ventanas para aislar la continuidad.
- Cooperativo dirigido. El anfitrión en Play Mode y el cliente Windows temporal conectaron a la misma sala. Con los dos al pie de la primera compuerta, una ventana de defensa generó 3 infectados y pausa de 4 s con ambos a 100. Con el anfitrión a 100 y el cliente a 30 o caído, generó 2 y pausa de 7 s en ambos casos. Se restauró la salud del cliente tras la prueba.
- Console de Play Mode devolvió cero errores y la compilación Windows temporal para la prueba cooperativa devolvió cero errores. La prueba cooperativa midió la simulación del anfitrión con el cliente conectado.

[Acceso](Evidence/ENV-02/acceso.png) · [Galería](Evidence/ENV-02/galeria.png) · [Encuentro lateral](Evidence/ENV-02/encuentro-galeria.png) · [Patio](Evidence/ENV-02/patio.png) · [Grúa](Evidence/ENV-02/grua.png)

## Pendiente

Jugar de principio a fin y medir FPS y duración en el equipo del autor. Revisar la lectura visual desde su recorrido y ajustar la presión percibida en pausa, curación y combate real. El muestreo físico cubre los puntos indicados.
