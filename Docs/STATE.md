# Estado actual

Actualizado: 2026-10-28, America/La_Paz. Hito activo: H0, diseño y preparación.

## Qué existe

GDD v0.1, checklists, reglas de agentes, guía de instalación/continuación, registro de herramientas, banco de ideas y exportador mantenido a PDF. El repositorio privado fue creado en GitHub: https://github.com/Rom05-univalle/ProyectoFinal_GameDev.

No existe todavía proyecto Unity en `Game/`; no hay gameplay implementado. No se instalaron MCP, Photon ni skills en un proyecto durante esta entrega. Primera entrega publicada en main: commit 703b31e; coincidencia local/remoto comprobada mediante Git. Las correcciones documentales posteriores se identifican en el historial. La laptop aún no se ha clonado ni verificado.

## Confirmado por el autor

- Windows y Unity 6 en versión fija ya instalada en ambos equipos.
- 3D multiplayer; producto completo con animación, UI cuidada y game feel.
- Sin infinite runner; contenido para al menos un día, criterio académico pendiente.
- Un desarrollador humano con Codex y Antigravity, entre laptop y PC.
- Priorizar humanoides y ciclo de objetivo, riesgo opcional, extracción y mejoras.
- Preferencia por Zona de Recuperación y Último Turno; aceptación de la dirección combinada como propuesta inicial.
- Memoria compartida en documentos/Git para continuar entre agentes y equipos.
- Reglas: sin scripts desechables de setup, comentarios puntuales, sin logs rutinarios ni colores decorativos; validar antes de commit y después prueba humana.
- Solicitud actual: GDD para docente y agentes, checklists, setup y repositorio GitHub con el nombre de la carpeta.

## Diseño propuesto, no aprobado detalle por detalle

GDD v0.1 propone tercera persona, 2-4 jugadores, suspense industrial, Host Mode, sectores delimitados y separación de operador/especialidad/equipo. Los valores de duración, economía, reanimación y alcance son bases por validar. No implementarlos todos por el solo hecho de estar escritos.

## Evidencia técnica

- Git 2.53.0.windows.2 y LFS 3.7.1 disponibles en PC.
- Instalación local de Unity detectada en la carpeta de editor 6000.5.6f1. Falta comprobar laptop y registrar ProjectVersion.txt al crear el proyecto.
- GitHub: cuenta Rom05-univalle; repositorio privado creado usando autenticación existente de Git.
- Esta entrega solo modifica documentación y herramientas de documentación. Compilación de Unity y Play Mode no aplican.
- GDD exportado a PDF de 16 páginas, renderizado y revisado; enlaces locales y exportador comprobados. Evidencia en Docs/Tests/DOC-001.md.

## Siguiente paso

1. Autor revisa GDD, sobre todo cámara, primera misión, extracción y alcance.
2. Acordar con docente rúbrica, fecha y definición de duración.
3. Crear con Hub el proyecto Universal 3D (URP) dentro de `Game/`, siguiendo SETUP.md.
4. Registrar versión del proyecto, comprobar consola y primera build.
5. Configurar Coplay MCP y evaluar skills; después comenzar H1 con dos clientes.

## Al retomar

Leer AGENTS y la checklist del hito activo; comprobar rama, cambios locales y remoto antes de editar. Consultar GDD como fuente de diseño. Cerrar cada tarea con evidencias técnicas, prueba humana pendiente y siguiente paso. No asumir sincronización con laptop por haber creado un repositorio o un commit local.
