"""Decode CC0 human grunts, master neural combat callouts, and synthesize upgraded heavy combat SFX.

Run with Blender 5.2 LTS (uses bundled aud + numpy):
  blender -b --factory-startup --python-exit-code 1 -P Tools/Audio/master_combat_audio.py
To regenerate only the four female combat voices, pass
  -- --female-only <path/to/FEMALE_Gruntwork_1.mp3>
"""
import argparse
import math
import struct
import sys
import wave
from pathlib import Path
import aud
import numpy as np

RATE = 32000
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "Tools" / "Audio" / ".cache"
CC0_DIR = CACHE / "cc0"
TTS_DIR = CACHE / "tts"
CLIPS_DIR = REPO / "Game" / "Assets" / "_Project" / "Audio" / "Clips"


def save_wav_mono(name: str, samples: np.ndarray, peak: float = 0.88):
    path = CLIPS_DIR / f"{name}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.asarray(samples, dtype=np.float32)
    if x.size == 0:
        raise RuntimeError(f"Empty audio buffer for {name}")
    # Short fade-in/out to prevent clicks
    fi = min(int(RATE * 0.004), x.size // 4)
    fo = min(int(RATE * 0.025), x.size // 3)
    if fi > 1:
        x[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 1:
        x[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    m = float(np.max(np.abs(x)))
    if m > 1e-6:
        x = x * (peak / m)
    pcm = np.clip(x * 32767.0, -32767, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setparams((1, 2, RATE, pcm.size, "NONE", "not compressed"))
        wf.writeframes(pcm.tobytes())
    print(f"AUDIO {name}.wav ({pcm.size / RATE:.2f}s, {path.stat().st_size} bytes)")


def load_audio_mono(path: Path) -> np.ndarray:
    """Decode any MP3/OGG/WAV via Blender's native aud (FFmpeg) to 32 kHz mono float32."""
    snd = aud.Sound(str(path))
    snd = snd.resample(RATE, True).rechannel(1)
    data = snd.data()
    arr = np.asarray(data, dtype=np.float32)
    if arr.ndim == 2:
        arr = arr.mean(axis=1)
    return arr


def trim_silence(x: np.ndarray, thresh: float = 0.018, pad_s: float = 0.035) -> np.ndarray:
    m = float(np.max(np.abs(x)))
    if m < 1e-6:
        return x
    idx = np.where(np.abs(x) > m * thresh)[0]
    if idx.size == 0:
        return x
    pad = int(RATE * pad_s)
    i0 = max(0, int(idx[0]) - pad)
    i1 = min(x.size, int(idx[-1]) + pad)
    return x[i0:i1].copy()


def one_pole_lp(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Fast vectorized FFT lowpass (zero-phase/clean) for 32 kHz signals."""
    n = x.size
    freqs = np.fft.rfftfreq(n, 1.0 / RATE)
    H = 1.0 / np.sqrt(1.0 + (freqs / max(1.0, cutoff_hz)) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * H, n=n).astype(np.float32)


def bandpass_fft(x: np.ndarray, low_hz: float, high_hz: float) -> np.ndarray:
    n = x.size
    freqs = np.fft.rfftfreq(n, 1.0 / RATE)
    hp = 1.0 / np.sqrt(1.0 + (max(1.0, low_hz) / np.maximum(freqs, 0.1)) ** 4)
    lp = 1.0 / np.sqrt(1.0 + (freqs / max(1.0, high_hz)) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * hp * lp, n=n).astype(np.float32)


def add_room_echo(x: np.ndarray, taps, tail_s: float = 0.25) -> np.ndarray:
    out = np.zeros(x.size + int(RATE * tail_s), dtype=np.float32)
    out[:x.size] += x
    for sec, gain in taps:
        d = int(sec * RATE)
        if d < out.size:
            end = min(out.size, d + x.size)
            out[d:end] += x[:end - d] * gain
    return out


def master_human_voice(raw: np.ndarray, gritty: bool = True, peak: float = 0.86) -> np.ndarray:
    x = trim_silence(raw, thresh=0.02, pad_s=0.03)
    if x.size < int(RATE * 0.08):
        return x
    # Remove sub-105Hz rumble, boost urgent combat vocal clarity (1.8-4.5 kHz)
    clean = bandpass_fft(x, 105.0, 7800.0)
    presence = bandpass_fft(x, 1800.0, 4400.0)
    x = clean + presence * 0.34
    # Normalize RMS slightly before soft grit saturation so shouts feel urgent & compressed
    rms = float(np.sqrt(np.mean(x * x)) + 1e-6)
    x = x / (rms * 3.8)
    if gritty:
        x = np.tanh(x * 1.45)
    else:
        x = np.tanh(x * 1.15)
    # Subtle urban/industrial combat reflection so voices sit naturally inside the world
    x = add_room_echo(x, ((0.021, 0.14), (0.049, -0.09), (0.092, 0.06)), tail_s=0.14)
    return x


def segment_events(x: np.ndarray, min_gap_s: float = 0.18, min_len_s: float = 0.12):
    """Split a multi-grunt recording into distinct vocalizations by RMS energy."""
    win = int(RATE * 0.025)
    sq = x * x
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.sqrt(np.convolve(sq, kernel, mode="same"))
    thresh = float(np.max(env)) * 0.085
    active = env > thresh

    segments = []
    i = 0
    n = active.size
    gap_n = int(RATE * min_gap_s)
    min_n = int(RATE * min_len_s)
    while i < n:
        if active[i]:
            start = i
            last_on = i
            while i < n and (active[i] or (i - last_on) < gap_n):
                if active[i]:
                    last_on = i
                i += 1
            end = min(n, last_on + int(RATE * 0.04))
            start = max(0, start - int(RATE * 0.02))
            if end - start >= min_n:
                segments.append(x[start:end].copy())
        else:
            i += 1
    return segments


def process_cc0_human_grunts():
    # 1. Male CC0 grunts (OpenGameArt: 'Grunts - Male Death and Pain')
    male_wav = CC0_DIR / "male_grunts.wav"
    if male_wav.exists():
        raw = load_audio_mono(male_wav)
        segs = segment_events(raw, min_gap_s=0.22, min_len_s=0.14)
        print(f"Found {len(segs)} male CC0 vocal segments")
        # Sort by duration: short crisp grunts for pain hits, longer intense groan for downed!
        by_len = sorted(segs, key=lambda a: a.size)
        short_hits = [s for s in by_len if 0.16 * RATE <= s.size <= 0.72 * RATE]
        long_downs = [s for s in by_len if s.size > 0.68 * RATE]
        if len(short_hits) < 3:
            short_hits = by_len[:3]
        if not long_downs:
            long_downs = [by_len[-1]]
        for idx in range(3):
            clip = master_human_voice(short_hits[idx % len(short_hits)], gritty=True)
            save_wav_mono(f"VoicePainMale{idx + 1}", clip, peak=0.88)
        save_wav_mono("VoiceDownMale1", master_human_voice(long_downs[-1], gritty=True), peak=0.90)


def process_female_grunts(source: Path):
    # Female Gruntwork - 1 by PlumpDev, OpenGameArt, CC BY-SA 4.0.
    raw = load_audio_mono(source)
    takes = (
        ("VoicePainFemale1", 5.226, 5.587),
        ("VoicePainFemale2", 6.285, 6.618),
        ("VoicePainFemale3", 34.765, 35.016),
        ("VoiceDownFemale1", 7.306, 7.826),
    )
    if raw.size < int(max(end for _, _, end in takes) * RATE):
        raise ValueError("Expected the full Female Gruntwork - 1 recording.")
    for name, start, end in takes:
        take = raw[round(start * RATE):round(end * RATE)]
        dry = bandpass_fft(take, 95, 9500)
        rms = float(np.sqrt(np.mean(dry * dry)))
        if rms < 1e-6:
            raise ValueError(f"No audible recording in the window for {name}.")
        target_rms = .20 if name.startswith("VoiceDown") else .18
        peak = min(.92, target_rms * float(np.max(np.abs(dry))) / rms)
        save_wav_mono(name, dry, peak=peak)


def process_neural_callouts():
    if not TTS_DIR.exists():
        return
    for mp3 in sorted(TTS_DIR.glob("*.mp3")):
        raw = load_audio_mono(mp3)
        mastered = master_human_voice(raw, gritty=True)
        save_wav_mono(mp3.stem, mastered, peak=0.86)


def synth_bombona_explosion():
    """Massive propane gas-tank / bombona detonation (2.8s): supersonic crack + seismic sub-bass + fuel roar + shrapnel debris + echo."""
    rng = np.random.default_rng(4207)
    n = int(RATE * 2.85)
    t = np.arange(n, dtype=np.float32) / RATE
    white = rng.uniform(-1.0, 1.0, n).astype(np.float32)

    # 1. Blinding instant supersonic shock crack (0..80ms)
    crack_env = np.minimum(1.0, t / 0.0025) * np.exp(-t / 0.042)
    crack = bandpass_fft(white, 450.0, 11500.0) * crack_env * 2.8

    # 2. Monstrous seismic sub-bass drop (115 Hz -> 26 Hz) + heavy sub rumble (28..160 Hz)
    freq_sweep = 26.0 + 96.0 * np.exp(-t / 0.14)
    phase = 2.0 * math.pi * np.cumsum(freq_sweep) / RATE
    sub_tone = np.sin(phase) * np.minimum(1.0, t / 0.006) * np.exp(-t / 0.58) * 1.95
    sub_noise = bandpass_fft(rng.uniform(-1.0, 1.0, n).astype(np.float32), 28.0, 165.0)
    sub_noise *= np.minimum(1.0, t / 0.015) * np.exp(-t / 0.62) * 3.4

    # 3. Roaring propane fuel-fireball whoosh (swells at 0.04..0.28s, rolls out to 1.6s!)
    roar_t = np.maximum(0.0, t - 0.018)
    roar_env = np.minimum(1.0, roar_t / 0.09) * np.exp(-roar_t / 0.68)
    roar = bandpass_fft(rng.uniform(-1.0, 1.0, n).astype(np.float32), 140.0, 2100.0) * roar_env * 2.2

    # 4. Violent metallic gas-canister rupture + 30 raining shrapnel & concrete debris hits
    debris = np.zeros(n, dtype=np.float32)
    for _ in range(32):
        at = float(rng.uniform(0.05, 1.95))
        idx = int(at * RATE)
        dur = int(RATE * rng.uniform(0.018, 0.085))
        if idx + dur >= n:
            continue
        dt_arr = np.arange(dur, dtype=np.float32) / RATE
        grain = rng.uniform(-1.0, 1.0, dur).astype(np.float32)
        grain = bandpass_fft(grain, float(rng.uniform(700, 2400)), float(rng.uniform(4500, 11000)))
        env = np.exp(-dt_arr / float(rng.uniform(0.008, 0.028)))
        debris[idx:idx + dur] += grain * env * float(rng.uniform(0.28, 0.85)) * math.exp(-at * 0.75)

    # Combine & add concrete canyon reflections + warm aggressive saturation
    mix = crack + sub_tone + sub_noise + roar + debris
    mix = add_room_echo(mix, ((0.065, 0.34), (0.145, -0.26), (0.275, 0.21), (0.46, -0.14), (0.72, 0.10)), tail_s=0.35)[:n]
    mix = np.tanh(mix * 1.45)
    save_wav_mono("GrenadeBurst", mix, peak=0.96)


def synth_headshot_and_melee():
    rng = np.random.default_rng(7711)

    # 1. Headshot: unmistakable wet visceral skull-crunch + crisp bone snap + arterial splat
    n = int(RATE * 0.38)
    t = np.arange(n, dtype=np.float32) / RATE
    w1 = rng.uniform(-1.0, 1.0, n).astype(np.float32)
    snap = bandpass_fft(w1, 1400.0, 6800.0) * np.minimum(1.0, t / 0.002) * np.exp(-t / 0.028) * 2.4
    crunch_t = np.maximum(0.0, t - 0.012)
    crunch = bandpass_fft(rng.uniform(-1.0, 1.0, n).astype(np.float32), 620.0, 3400.0)
    crunch *= np.minimum(1.0, crunch_t / 0.005) * np.exp(-crunch_t / 0.055) * (0.65 + 0.35 * np.sin(2 * math.pi * 68 * t)) * 1.9
    wet_pop = np.sin(2.0 * math.pi * (240.0 * np.exp(-t / 0.04) + 65.0) * t) * np.exp(-t / 0.052) * 1.15
    splat_t = np.maximum(0.0, t - 0.025)
    splat = bandpass_fft(rng.uniform(-1.0, 1.0, n).astype(np.float32), 260.0, 1850.0) * np.exp(-splat_t / 0.085) * 1.25
    head = np.tanh((snap + crunch + wet_pop + splat) * 1.35)
    save_wav_mono("Headshot", head, peak=0.92)

    # 2. MeleeSlashHit: heavy slicing wet flesh tear + bone thud
    n2 = int(RATE * 0.36)
    t2 = np.arange(n2, dtype=np.float32) / RATE
    tear = bandpass_fft(rng.uniform(-1.0, 1.0, n2).astype(np.float32), 780.0, 5200.0) * np.minimum(1.0, t2 / 0.006) * np.exp(-t2 / 0.072) * 1.95
    thud = np.sin(2.0 * math.pi * (155.0 * np.exp(-t2 / 0.05) + 48.0) * t2) * np.exp(-t2 / 0.085) * 1.5
    wet = bandpass_fft(rng.uniform(-1.0, 1.0, n2).astype(np.float32), 180.0, 1600.0) * np.minimum(1.0, t2 / 0.01) * np.exp(-t2 / 0.11) * 1.4
    slash = np.tanh((tear + thud + wet) * 1.35)
    save_wav_mono("MeleeSlashHit", slash, peak=0.90)

    # 3. GrenadeBounce: realistic heavy steel canister clank on concrete
    n3 = int(RATE * 0.28)
    t3 = np.arange(n3, dtype=np.float32) / RATE
    clank = (
        np.sin(2 * math.pi * 845 * t3) * np.exp(-t3 / 0.055) * 0.75 +
        np.sin(2 * math.pi * 1590 * t3) * np.exp(-t3 / 0.042) * 0.52 +
        np.sin(2 * math.pi * 2740 * t3) * np.exp(-t3 / 0.024) * 0.35 +
        bandpass_fft(rng.uniform(-1.0, 1.0, n3).astype(np.float32), 1200.0, 7500.0) * np.exp(-t3 / 0.016) * 1.4
    )
    save_wav_mono("GrenadeBounce", np.tanh(clank * 1.3), peak=0.78)

    # 4. Tactical Ping SFX: crisp modern military HUD ticks (not cheesy synth tones)
    n4 = int(RATE * 0.22)
    t4 = np.arange(n4, dtype=np.float32) / RATE
    p1 = np.sin(2 * math.pi * 1180 * t4) * np.exp(-t4 / 0.022)
    t4b = np.maximum(0.0, t4 - 0.062)
    p2 = (t4 >= 0.062).astype(np.float32) * np.sin(2 * math.pi * 1560 * t4b) * np.exp(-t4b / 0.036)
    click = bandpass_fft(rng.uniform(-1.0, 1.0, n4).astype(np.float32), 2000.0, 7000.0) * np.exp(-t4 / 0.008) * 0.35
    save_wav_mono("PingEnemy", np.tanh((p1 * 0.75 + p2 * 0.95 + click) * 1.15), peak=0.72)

    n5 = int(RATE * 0.18)
    t5 = np.arange(n5, dtype=np.float32) / RATE
    loc = np.sin(2 * math.pi * 980 * t5) * np.exp(-t5 / 0.032) * 0.85
    loc += bandpass_fft(rng.uniform(-1.0, 1.0, n5).astype(np.float32), 1800.0, 6000.0) * np.exp(-t5 / 0.007) * 0.3
    save_wav_mono("PingLocation", np.tanh(loc * 1.1), peak=0.68)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--female-only", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.female_only:
        process_female_grunts(args.female_only)
        return
    process_cc0_human_grunts()
    female = CACHE / "FEMALE_Gruntwork_1.mp3"
    if female.exists():
        process_female_grunts(female)
    process_neural_callouts()
    synth_bombona_explosion()
    synth_headshot_and_melee()
    print("ALL combat voices and upgraded SFX mastered cleanly.")


if __name__ == "__main__":
    main()
