# SET-02 - Coincidencia de versión de Unity y módulos entre PC y laptop

Fecha: 2026-10-28. Agente: Antigravity (laptop) / Codex (PC). Estado: validado.

## Evidencia comprobada

- Archivo del proyecto `Game/ProjectSettings/ProjectVersion.txt`:
  - `m_EditorVersion: 6000.5.6f1`
  - `m_EditorVersionWithRevision: 6000.5.6f1 (0e0577a1a2ac)`
- Ejecutable instalado en laptop (`C:\Program Files\Unity\Hub\Editor\6000.5.6f1\Editor\Unity.exe`):
  - `ProductVersion`: `6000.5.6f1_0e0577a1a2ac`
  - `FileVersion`: `6000.5.6.918903`
  - Coincide exactamente en versión y revisión con el editor registrado en la PC.
- Módulos de plataforma (`Data/PlaybackEngines`) en laptop:
  - `windowsstandalonesupport` instalado con variaciones `win64_player_nondevelopment_mono`, `win64_player_development_mono`, `win32_player_nondevelopment_mono` y `win32_player_development_mono`.
  - No está instalado `windowsstandalonesupport` con variaciones IL2CPP en ninguno de los dos equipos; ambos equipos comparten el backend `Mono` para `StandaloneWindows64`.
- Hardware y entorno gráfico en laptop (según logs de Unity Editor y Player):
  - Windows 11 Core 64-bit (`10.0.22621`), 16159 MB RAM.
  - GPU: NVIDIA GeForce RTX 3050 6GB Laptop GPU, Direct3D 12 (`shader level 5.0`).
- Paquetes verificados al abrir `Game/` en laptop:
  - `com.unity.render-pipelines.universal` `17.5.0`
  - `com.unity.inputsystem` `1.20.0`
  - `com.coplaydev.unity-mcp` `10.3.0` (`da7b9ae4aeeb`)

## Resultado

Ambos equipos disponen exactamente de Unity `6000.5.6f1 (0e0577a1a2ac)` y soporte Windows Standalone Mono compatible con la configuración del proyecto.
