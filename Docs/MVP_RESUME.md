# Prueba jugable y continuación del MVP

Actualizado: 2026-11-05. La pausa del 3 de noviembre fue revocada por el autor. Codex controla Unity e integra. Estado: correcciones implementadas para prueba; no se declara MVP completo ni calidad visual aprobada por compilar.

## Qué está instalado

Unity 6000.5.6f1, URP 17.5.0, Fusion 2.1.3 Build 2390, Cinemachine 3.1.7 y Blender 5.2.3 ya comprobados. No repetir instalaciones. Coplay es el puente Unity. Blender MCP no estaba disponible en esta sesión; se usó el runner background de blender-core, conservando cualquier escena abierta. Git LFS inicializado localmente; ejecutar git lfs pull al sincronizar otro equipo.

## Qué está implementado

Mission01 persistente: Single/Host/Client, jugador con movilidad/stamina/cámara, dos espacios compartidos, pistola/machete iniciales, fusil intercambiable, disparo/recarga, botiquines manuales, infectado lento, NavMesh, activación única, defensa de 45 s, puerta/salida, checkpoint/resultados y cinemáticas breves subtituladas.

Correcciones del 5 de noviembre: guardia de ciclo de vida de pickups; offsets de Timeline; modelos propios facetados derivados de fuentes originales; clips CC0 de Quaternius para sustituir animación provisional; carrera separada de caminar; torso por capas, agarres y mano secundaria del fusil; muerte con altura de raíz bloqueada; impacto diferido del machete; reinicio de acciones/índice de spawns; conservación del error de inicio de sesión.

Fuentes originales de maniquíes conservadas; variantes *_LowPoly.blend editables y exportadores reutilizables en Tools/Art. Biblioteca externa, licencia y versión en Assets/QUATERNIUS_ANIMATIONS.md. El acabado low-poly de prueba no sustituye silenciosamente la dirección semirrealista final del GDD.

## Qué se comprobó

Ver Tests/MVP-FIX-01.md y su evidencia. Normal recupera instantánea al llegar: salud 73, fusil 7/41 y un botiquín. Difícil vuelve al inicio con pistola/salud 100. Éxito preparado -> nueva misión con dos enemigos y tres pickups. Abandonar -> menú -> segundo Single funcionó. Sala inexistente mantiene GameNotFound.

Muestreo por frames en sesión limpia: salto maxY=1.08447, fase aérea y aterrizaje; esquiva activa, stamina mínima72, recarga cancelada y daño reducido10->6. Caminar/correr usan estados diferentes a 3.2/5.4 m/s; carrera libera brazos de capa de apuntado. Muerte muestreada: mínimo de malla jugador 0.0058 m y enemigo 0.0084 m sobre el suelo. Estos datos no aceptan fluidez humana ni balance.

La prueba antigua de aguante completo con enemigos activos permanece en Tests/MVP-PLAY-01.md. No se repite por rutina ni se presenta como una ruta humana nueva. Los nuevos casos usan preparación/entradas simuladas; límites detallados en el registro.

Una build Windows local del gameplay está disponible en Game/Builds/MVP/LineaDeRuptura.exe: 0 errores, 500 advertencias. Arranque gráfico/intro/retorno a personaje observados; dos procesos Host/Client conectados, propiedad/movimiento/pickup del host y desconexión del cliente comprobados parcialmente. No se completó cooperación desde ambos lados. La prueba humana del ejecutable quedó al control del autor. Ver registro antes de repetir builds.

## Cómo probar

1. Abrir Game con la versión fija y Assets/_Project/Scenes/Mission01.unity. Esperar importación/compilación. Play y Jugar solo; esperar los 3.2 s de introducción.
2. WASD/ratón; Shift correr, Ctrl agacharse, Espacio salto, Alt esquiva, clic derecho apuntar/izquierdo disparar o machete; 1/2 cambiar, R recargar, E recoger/activar, H botiquín, Esc menú.
3. Fusil sobre banco derecho cerca del inicio: acercarse por un lateral, recogerlo y recuperar la pistola dejada. Dos espacios compartidos, no tres.
4. Seguir marcas naranjas, cruzar checkpoint, activar mecanismo junto a puerta, resistir y cruzar hasta salida verde. Comprobar derrota/reintento y nueva misión.
5. Revisar primero encuadre/cinemáticas, diferencia caminar/correr, esquiva, brazos/agarres, recarga/machete y muerte. Informar acción, arma, posición aproximada y resultado.

## Pendiente sin retirar requisitos

- Aceptación humana de cámara, animaciones, sensibilidad, balance, duración y dificultad. Esquiva sigue siendo desplazamiento corto provisional, sin invulnerabilidad.
- QA completo de menús/HUD a 720p/1080p, opciones de audio/sensibilidad/inversión y accesibilidad/remapeo. Clips genéricos de pistola/espada adaptados; rifle, curación y agarres requieren evaluación humana específica.
- Reanimación, sala con participantes/listos y selección completa de personajes no terminadas. Cliente no reinicia misión compartida: lo hace host; puede volver al menú. Regla cooperativa definitiva de llegada/derrota por cerrar.
- Habilidades/perks/compras/progreso aplazados por el autor; siguen requisitos del juego completo. No cerrar MVP-15 por esta muestra.
- Migración de host no implementada. Prueba PC/laptop pendiente aunque se prueben dos procesos en laptop.
- Modelos de armas, escenario, audio, variedad enemiga, historia y personajes finales pendientes. El prototipo usa geometría propia provisional y animaciones externas con licencia.

## Agentes

OpenCode 20df3a4 integrado en 42e8316; pruebas de equipo19 casos/184 comprobaciones documentadas. No repetir sin cambios del módulo. Checkout hermano/rama task/mvp-equipment conservados; no abrir su Unity en paralelo.

Revisión de Antigravity/Sonnet 5.5 contrastada en Tests/MVP-REVIEW-02.md. No convertir riesgos de configuración en fallos reproducidos. Codex conserva modelado/MCP/integración. Antigravity/Gemini 3.8 Flash High: encargos pequeños sin editores; Sonnet 5.5: revisión corta difícil. OpenCode/DeepSeek High recomendado; registrar modelo efectivo. AGENTS 16: dos intentos sin evidencia nueva obligan a cambiar enfoque, sin reconstrucciones interminables.
