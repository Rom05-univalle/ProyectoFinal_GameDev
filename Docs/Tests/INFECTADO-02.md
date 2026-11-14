# INFECTADO-02 · Volumen y PBR del Infectado Común

2026-11-14, America/La_Paz. ART-01A / H4. Fuente de personaje basada en `c95ba80`, integrada en `main` sobre la unión de UI carmesí y audio en `34e99db`.

## Implementación

- Relieve de pliegues en la malla y geometría con grosor para cuellos, solapas, puños, cintura, botas y tirantes. Placas y raíces fúngicas adicionales, con ajustes de forma en pómulos, boca, manos y torso expuesto. Se conservan rig, dimensiones generales, clips y collider de cabeza de 0,185 m.
- UV únicas en un atlas para las tres variantes. Cycles horneó BaseColor, normal tangente, rugosidad y AO sobre la malla de juego con materiales procedurales. La GPU falló al compilar el kernel OptiX y los mapas se hornearon con CPU. La metalicidad es cero para estas superficies dieléctricas.
- Un material y un renderer activo por enemigo. Importación de normal OpenGL sin invertir G, con mipmaps. Shader URP con normal principal, microdetalle, oclusión, suavidad y luz rasante sutil. Se conservaron la iluminación y el postproceso de Mission01.

## Comprobaciones

- Blender 5.2.3, QA final sobre la malla exportable. Reciente 9.788 triángulos, Esporulado 10.660 y Operario 10.336. Escala unitaria, UV sin solapamiento detectado, pesos dentro de cuatro influencias, cero normales invertidas, bordes abiertos, coplanaridad o islas flotantes detectados. El informe conserva dos contactos internos de caras en Esporulado, una isla interna en Operario y el extremo inferior de la malla a −31 mm respecto al origen en reposo. Se revisaron vistas de frente, tres cuartos y espalda en el viewport.
- Unity 6000.5.6f1, instancia principal. Shader compatible y sin errores reportados. El prefab conservó Avatar Humanoid válido, collider de cabeza, tres renderers y los seis estados con clips resueltos tras reimportar el FBX.
- Play Mode desde MainMenu mediante los botones de Campaña individual e Iniciar misión. Mission01 cargó con el servicio GameAudio activo. Se colocó al jugador en la galería y se generaron ocho infectados mediante el prefab y Fusion sobre NavMesh. La misión añadió dos. Se observaron las tres variantes en Idle, Walk, Melee y MeleeMirror durante la persecución. Se usó daño controlado del EnemyAgent para observar Impact y entrada a Down. Se redujo temporalmente la escala de tiempo para revisar estados y encuadres. La cámara se movió solo durante las capturas.
- Console de la prueba mostró mensajes NoSubscription de Unity AI y ningún error de shaders, texturas, materiales ni Animator. No se generó build.

[Distancia de combate](Evidence/INFECTADO-02/combate.png) · [Plano cercano](Evidence/INFECTADO-02/detalle.png)

## Pendientes

- El acabado mejora volumen y lectura, con rasgos y manos aún estilizados de cerca y transiciones de ropa visibles. Falta la aprobación visual del autor.
- La prueba breve comprueba funcionamiento en grupo. Falta un perfil comparativo de FPS y una revisión sistemática de costuras, clipping y caída completa en todas las variantes. Impact y Down se comprobaron con daño controlado. Queda probar las rutas de disparo y machete en esta revisión y la cooperación en dos clientes.
