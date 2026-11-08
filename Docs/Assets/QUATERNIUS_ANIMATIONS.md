# Animaciones externas de prueba: Quaternius

Fecha: 2026-11-05. Autor: Quaternius, Universal Animation Library Standard. Se usan animaciones externas para corregir los clips provisionales, por solicitud del autor del proyecto. Nuestros modelos siguen derivados de las fuentes propias de Antigravity; no se presenta la biblioteca como creación propia.

Fuente/licencia oficiales: https://quaternius.itch.io/universal-animation-library y https://quaternius.com/packs/universalanimationlibrary.html . CC0, personal/educativo/comercial; texto completo conservado en ArtSource/ThirdParty/Quaternius/LICENSE.

La descarga gratuita del CDN de itch falló por certificado no confiable tanto en Python como en Windows curl. No se desactivó verificación TLS ni se compró versión Pro/Source. Se usó la distribución comunitaria declarada Standard gratuita glTF (2025-06-10) en https://github.com/J-Ponzo/gltf-universal-animation-library, commit e24c23cf2a1323488a3faa226ea7ea21f644b73e. Esa copia no es la versión más reciente del autor; procedencia separada de licencia oficial, sin prometer igualdad de hashes con la descarga actual.

Se conservaron glTF/bin originales. Tools/Art/export_animation_library.py convierte con Blender 5.2.3 y preset unity_skeletal de la skill a fuente .blend editable y FBX Humanoid. Se seleccionan 23 acciones del conjunto gratuito, no extras de pago. Unity confirma Avatar isHuman/isValid y clips isHumanMotion; loops y root motion se configuran para desplazamiento autoritativo del controlador. No se usa el modelo de Quaternius como personaje del juego.

Git LFS habilitado localmente y patrones en .gitattributes para FBX externos, bin/.blend de biblioteca y fuentes LowPoly. Para otro equipo usar git-lfs y git lfs pull antes de abrir Unity. No se hizo push durante esta preparación.

2026-11-08. Se añadió Roll al conjunto (24 acciones), con clip Humanoid de una sola ejecución y desplazamiento por el controlador. El infectado reutiliza Jog_Fwd_Loop y Sword_Attack sin arma visible como aproximaciones provisionales. Ver Tests/MVP-TUNE-01.md.

2026-11-08. Se añadieron Infected_Rush_Loop e Infected_Lunge, derivados de Sprint_Loop y Sword_Attack mediante offsets de pose en Blender. El archivo editable y FBX contienen 26 acciones. Los originales CC0 y el exportador quedan conservados. Ver Tests/NIVEL1-01.md.
