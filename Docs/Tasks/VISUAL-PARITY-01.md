# VISUAL-PARITY-01 · Plan pendiente para elevar el acabado visual general al nivel de las explosiones

- **Estado:** pendiente de aprobación y priorización por el autor (backlog técnico).
- **Fecha:** 2026-12-03.
- **Motivo:** durante la prueba jugable de `GAME-FEEL-02` el autor confirmó que las explosiones de granada (`MegaExplosionFx` / `GrenadeMegaBurst`) se ven muy realistas e impresionantes, dejando al descubierto la brecha visual respecto al resto de entornos, materiales, iluminación y personajes. Este documento detalla mejoras concretas y ordenadas por impacto visual/rendimiento para cerrar esa brecha sin comprometer los FPS en cooperativo.

---

## 1. Diagnóstico de la brecha visual

Por qué la explosión luce más cinematográfica que el entorno y los personajes:
1. **Rango dinámico y bloom reales:** los VFX de explosión trabajan en valores HDR (`> 1.0`) que activan el `Bloom` de URP y emiten luz dinámica cálida que rebota en el entorno, mientras la mayoría de superficies del mapa tienen contraste plano y poca respuesta especular diferenciada.
2. **Riqueza de frecuencias y detalle orgánico:** las capas de humo, fuego y chispas combinan múltiples escalas de ruido turbulento; en contraste, varias rocas/montañas del fondo (`Mission04`), fachadas y props conservan sombreado facetado o bloques limpios con poca ruptura de silueta y suciedad ambiental.
3. **Atmósfera y profundidad:** la niebla lineal y el cielo uniforme aplanan la profundidad entre primer plano, zona de combate y horizonte.

---

## 2. Bloques propuestos (ordenados por impacto visual vs coste)

### Bloque A · Iluminación, atmósfera y post-procesado por misión (mayor impacto inmediato, bajo coste)
- **Niebla atmosférica con altura y gradiente de horizonte:** reemplazar niebla uniforme por un contraste claro entre plano cercano (nítido), plano medio (bruma húmeda) y montañas/edificios lejanos (siluetas azuladas o ámbar según capítulo), usando perfiles dedicados (`VP_Industrial`, `VP_City`, `VP_Subway`, `VP_Mission04`).
- **Skyboxes HDRI / cúpulas de cielo con nubes reales:** sustituir degradados lisos por cielos nublados/tormentosos con dirección solar coherente y reflejos ambientales reales en `Lighting -> Environment Reflections` (`Reflection Probes` por sector).
- **Calibración de luces locales y sombras:** reforzar contraste entre luz fría ambiental (tormenta/amanecer/metro) y focos cálidos diegéticos (farolas, reflectores, vagones, paneles) con `Light Cookies` sutiles o conos volumétricos falsos (mallas translúcidas suaves de polvo/haz de luz) sin activar volumetría pesada.
- **Post-procesado afinado:** ajustar `Color Adjustments` (contraste y curva de medios tonos), `Lift/Gamma/Gain` para sombras ricas sin empastar, `Bloom` con umbral equilibrado (`0.95–1.05`) para faros/fuego/balizas y `SSAO` más limpio en uniones suelo-muro.

### Bloque B · Materiales PBR, rugosidad y respuesta húmeda de superficies
- **Contraste real de `Roughness` / `Smoothness`:** separar claramente hormigón seco mate (`0.12–0.22`), charcos y pavimento mojado reflectante (`0.78–0.92`), metal pintado desgastado (`0.45–0.65`) y goma/tela (`0.08–0.18`) para que tanto el sol como los fogonazos y explosiones produzcan reflejos creíbles.
- **Detail Normal y suciedad de contacto (decals ambientales persistentes):** añadir manchas de humedad, grietas, óxido bajo barandas, marcas de neumáticos, basura/escombros planos y desgaste en bordes de andenes y muros (en URP se puede evaluar habilitar `DecalRendererFeature` en `PC_Renderer.asset` o usar láminas `ZOffset` agrupadas por sector).
- **Suavizado de siluetas lejanas en `Mission04`:** sustituir o subdividir/re-esculpir los picos montañosos facetados (`flat-shaded`) y árboles cónicos muy geométricos del fondo del cañón por siluetas rocosas y vegetación más orgánicas con normal maps nítidos.

### Bloque C · Integración de personajes, armas e infectados con la luz del mundo
- **Materiales de armas de fuego y cuerpo a cuerpo:** subir el acabado PBR de `Pistol`, `Rifle`, `Machete`, `Bat` y `Axe` (metal cepillado, polímero rugoso, desgastes en aristas, aceite/arañazos en hoja) para que en primer plano sobre el hombro se lean sólidos y tácticos.
- **Piel, ropa y respuesta a impactos en infectados y operadores:** refinar mapas de `Smoothness` y `Ambient Occlusion` en los 4 operadores e infectados para evitar aspecto plástico/brillante bajo luces fuertes; añadir luz de borde sutil (rim) ligada al entorno y variación tonal de suciedad en hordas.
- **Sombra de contacto y polvo bajo pies:** asegurar proyección limpia de sombras en `Main Light` (`Shadow Cascades = 4`, bias calibrado sin `peter-panning`) y leves partículas de polvo/salpicadura de agua al correr o caer.

### Bloque D · Ambiente vivo y coherencia de VFX en toda la escena
- **Partículas ambientales de bajo coste:** añadir neblina baja a ras de suelo en viaducto/metro, motas de polvo iluminadas bajo focos, chispas ocasionales en cuadros eléctricos dañados, vapor saliendo de alcantarillas/tuberías y hojas o ceniza arrastradas por el viento.
- **Coherencia entre impacto y entorno:** humo fino persistente al disparar varias ráfagas, astillas/polvo de hormigón al impactar muros (`CombatImpact.Surface`), casquillos que reflejen la luz del entorno y marcas de sangre/chamuscado mejor integradas con la rugosidad del pavimento.

---

## 3. Presupuesto y orden sugerido de ejecución

1. **Pase 1 (Rápido, impacto global en las 4 misiones):** `Reflection Probes` + cielos/niebla + `VP_*` color grading + calibración de `Roughness`/charcos en `EnvironmentWearLit.shader`.
2. **Pase 2 (Escenario prioritario `Mission04` y `Mission01`):** suavizado de montañas/pinos lejanos en `Mission04`, luces con haces suaves, decals de suciedad/escombros y vapor/polvo ambiental.
3. **Pase 3 (Primer plano de cámara):** upgrade PBR de las `5` armas en mano y ajuste de `Smoothness`/`AO` en operadores e infectados.
4. **Criterio de aceptación técnico:** mantener `>= 90 FPS` promedio con `12+` infectados activos y una detonación de granada en el equipo de referencia, `0` errores en Console y sin romper Opción A ni legibilidad del HUD.
