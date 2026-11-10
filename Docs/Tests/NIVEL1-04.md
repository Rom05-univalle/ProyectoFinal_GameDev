# NIVEL1-04 · Refuerzos durante la defensa de las bombas

2026-11-10. Unity 6000.5.6f1, Play Mode individual desde MainMenu. Alcance MIS-AV-01A y AI-01A.

El límite acumulado de 24 infectados podía agotarse antes de los 105 segundos de defensa. La fase PumpHold repone refuerzos mientras corre su temporizador y hay espacio para más enemigos. Conserva el máximo simultáneo de ocho, los grupos de hasta tres y el filtro de entradas por distancia, visibilidad y NavMesh.

En una prueba dirigida, se colocó al jugador junto a la bomba B y se inició PumpHold con 30 segundos restantes y 24 enemigos ya contabilizados. Había cinco entradas elegibles. Antes de la corrección, con 22,2 segundos restantes seguía en 24 y no había infectados activos. Después aparecieron tres refuerzos a los 26 segundos restantes y se alcanzó el máximo de ocho. Al retirar los ocho con 10 segundos restantes, se observaron otros tres con 8 segundos y seis con 4 segundos restantes. Al agotarse el tiempo, la misión avanzó a Yard.

Para comprobar en una partida normal, activa la bomba B, elimina grupos durante la defensa y observa si llegan refuerzos cuando se libera espacio. La prueba técnica usó un escenario controlado en solitario, sin build. Quedan pendientes el recorrido completo del autor y el balance en cooperación.
