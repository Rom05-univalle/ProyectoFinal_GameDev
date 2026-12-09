# Ataques del infectado común

9 de diciembre de 2026. AI-01A y ANIM-01A.

Se retiraron `AttackCross` y `AttackJab` de `InfectedGameplay` y de la selección de `EnemyPresentation`. Se conservaron el zarpazo original `Melee`, su versión espejada `MeleeMirror` y la embestida descendente `AttackLunge`. El orden sigue siendo determinista por infectado. Los tres estados usan clips humanoides sin bucle y con el desplazamiento gobernado por navegación.

En Unity 6000.5.6f1 se revisaron cinco poses por ataque antes y después. Los clips retirados levantaban la guardia de boxeo y lanzaban puñetazos rectos. Se comprobó el Avatar del prefab y se observó el gesto de los tres ataques que quedaron.

En Play Mode, un infectado apareció sobre el NavMesh de «Abrir paso» a 2,7 m del jugador. Persiguió al jugador, ejecutó los tres estados y regresó a reposo tras cada uno. Los tres impactos descontaron 12 de salud cada uno, de 100 a 64. La consola tuvo los avisos previos `NoSubscription` y el aviso del NavMesh de la captura aislada en MainMenu. En la prueba de misión no hubo errores de Animator.

Para la prueba humana, deja acercarse a un infectado con espacio para tres golpes consecutivos en «Abrir paso». Repite durante una oleada para ver la alternancia entre varios infectados.
