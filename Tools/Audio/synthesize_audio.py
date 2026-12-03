"""Render the original AUDIO-01A clips with Python's standard library."""
from array import array
from math import cos, exp, pi, sin, tanh
from pathlib import Path
from random import Random
import sys
import wave

RATE = 32000
ROOT = Path(__file__).resolve().parents[2] / "Game/Assets/_Project/Audio/Clips"
TAU = 2 * pi


def decay(duration, low, high, weight=1.0, delay=0.0):
    return (duration, low, high, weight, delay)


def noise_layer(samples, rng, duration, low, high, weight, delay):
    fast = slow = 0.0
    alpha = 1 - exp(-TAU * high / RATE)
    beta = 1 - exp(-TAU * low / RATE)
    attack = min(0.025, duration / 12)
    offset = round(delay * RATE)
    for index in range(min(len(samples) - offset, round(duration * 1.8 * RATE))):
        t = index / RATE
        white = rng.uniform(-1, 1)
        fast += alpha * (white - fast)
        slow += beta * (white - slow)
        shape = min(1, t / attack) * exp(-4.6 * t / duration)
        samples[index + offset] += (fast - slow) * shape * weight


def resonance(samples, duration, start, end, weight, delay=0.0):
    phase = 0.0
    offset = round(delay * RATE)
    for index in range(min(len(samples) - offset, round(duration * 1.8 * RATE))):
        t = index / RATE
        phase += TAU * (end + (start - end) * exp(-8 * t / duration)) / RATE
        shape = min(1, t / min(0.012, duration / 12)) * exp(-5 * t / duration)
        samples[index + offset] += sin(phase) * shape * weight


def save(name, channels, peak, loop=False):
    path = ROOT / (name + ".wav")
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = len(channels[0])
    maximum = max(abs(x) for channel in channels for x in channel)
    pcm = array("h")
    for index, frame in enumerate(zip(*channels)):
        edge = 1 if loop else min(1, (frames - 1 - index) / (RATE * 0.035))
        pcm.extend(round(32767 * peak * edge * x / maximum) for x in frame)
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path), "wb") as output:
        output.setparams((len(channels), 2, RATE, frames, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())


def effect(name, length, layers, modes=(), peak=0.6, room=0.15):
    rng = Random(name)
    samples = [0.0] * round(length * RATE)
    for layer in layers:
        noise_layer(samples, rng, *layer)
    for mode in modes:
        resonance(samples, *mode)
    dry = samples[:]
    if room:
        for seconds, gain in ((0.023, 0.29), (0.047, -0.22), (0.087, 0.16), (0.133, 0.10)):
            delay = round(seconds * RATE)
            for index in range(delay, len(samples)):
                samples[index] += dry[index - delay] * gain * room
    save(name, [[tanh(x * 1.4) for x in samples]], peak)


def weapon(name, rifle, variant):
    length = 0.54 if rifle else 0.44
    tone = (92 if rifle else 138) + variant * 5
    # Pure ballistic crack, body thump, subtle mechanical bolt click and room decay —
    # no high-frequency sinusoidal sweeps (which sounded like bird chirps in the tail).
    effect(name, length, [
        decay(0.022, 900, 7400, 1.95),
        decay(0.095 if rifle else 0.068, 110, 1750, 1.85),
        decay(0.30 if rifle else 0.20, 85, 720, 0.52, 0.022),
        decay(0.014, 1800, 5600, 0.22, 0.055 if rifle else 0.042),
        decay(0.18, 180, 980, 0.16, 0.088 if rifle else 0.064),
    ], [(0.15 if rifle else 0.095, tone * 1.85, tone * 0.72, 0.80)],
        peak=0.90 if rifle else 0.72, room=0.40 if rifle else 0.25)


def creature(name, length, root, strength, attack=False):
    rng = Random(name)
    samples = [0.0] * round(length * RATE)
    noise_layer(samples, rng, length * 1.7, 110, 2450, 1.3 * strength, 0)
    phase = 0
    for index in range(len(samples)):
        t = index / RATE
        progress = t / length
        shape = sin(pi * progress) ** (0.54 if attack else 1.15)
        flutter = 0.76 + 0.24 * sin(TAU * 19 * t) ** 2
        f = root * (1 + 0.19 * sin(TAU * (0.66 + progress * 0.55) * progress))
        phase += TAU * f / RATE
        voice = sin(phase) + 0.29 * sin(phase * 2) + 0.24 * sin(phase * 3 + sin(phase / 3))
        samples[index] = shape * flutter * (samples[index] + 0.40 * voice)
    save(name, [[tanh(x * 2.4) for x in samples]], strength)


def ambience(name, duration, tones, air, channels, peak, creaks=()):
    rng = Random(name)
    sample_count = duration * RATE
    output = []
    for channel in range(channels):
        drift = rng.uniform(-pi, pi)
        samples = []
        slow = fast = 0
        for index in range(sample_count):
            phase = TAU * index / sample_count
            cloud = 0.38 + 0.29 * sin(3 * phase + drift) + 0.17 * sin(7 * phase)
            cloud *= min(1, index / 1800, (sample_count - index - 1) / 1800)
            white = rng.uniform(-1, 1)
            fast += 0.14 * (white - fast)
            slow += 0.005 * (white - slow)
            value = air * cloud * (fast - slow)
            for frequency, weight, tremolo in tones:
                modulation = 0.71 + 0.24 * sin(tremolo * phase + drift)
                value += weight * modulation * sin(round(frequency * duration) * phase + drift)
            samples.append(value)
        for at, pitch in creaks:
            noise_layer(samples, rng, 0.65, 240, 1750, 0.085, at + channel * 0.013)
            resonance(samples, 0.87, pitch, pitch * 0.72, 0.034, at + channel * 0.013)
            resonance(samples, 0.60, pitch * 1.57, pitch * 1.13, 0.018, at + 0.09)
        output.append(samples)
    save(name, output, peak, loop=True)


def score(name, action):
    """Eight-bar cue with detuned strings, low piano and a defense ostinato."""
    beat = 0.625 if action else 0.8
    duration = 32 * beat
    chords = ((38, 45, 53), (34, 41, 50), (41, 48, 55), (36, 43, 51))
    output = []
    for side in (-1, 1):
        rng = Random(281 + side)
        samples = [0.0] * round(duration * RATE)
        for bar in range(8):
            chord = chords[bar // 2]
            onset = round(bar * 4 * beat * RATE)
            for index in range(round(4 * beat * RATE)):
                t = index / RATE
                phase = t / (4 * beat)
                swell = sin(pi * phase) ** 1.1
                value = 0
                for voice, note in enumerate(chord):
                    f = 440 * 2 ** ((note - 69) / 12)
                    p = TAU * f * t
                    value += swell * (sin(p) + .26 * sin(2.001 * p + side * .55)
                        + .11 * sin((3 + side * .004) * p)) * (.056 if voice == 0 else .029)
                samples[onset + index] += value
            if action:
                for step in range(8):
                    onset_time = (bar * 4 + step / 2) * beat
                    weight = .09 if step % 4 == 2 else .035
                    noise_layer(samples, rng, .085, 720, 5400, weight, onset_time)
                    if step in (2, 6):
                        resonance(samples, .23, 153, 83, .075, onset_time)
            else:
                at = (bar * 4 + 2.5) * beat
                bell = 440 * 2 ** ((chord[2] + 12 - 69) / 12)
                resonance(samples, .78, bell, bell * .998, .017, at)
            for pulse in ((0, 1.5, 2, 3.5) if action else (0, 2.5)):
                at = (bar * 4 + pulse) * beat
                note = chord[0] if pulse < 2 else chord[1]
                f = 440 * 2 ** ((note - 69) / 12)
                resonance(samples, .66, f, f * .999, .085, at)
                resonance(samples, .42, f * 2.002, f * 2.002, .034, at)
                if action:
                    resonance(samples, .24, 91, 44, .10, at)
                    noise_layer(samples, rng, .16, 150, 1300, .11, at)
        output.append(samples)
    save(name, output, .58 if action else .48, loop=True)


def revision():
    score("Menu", False)
    score("Defense", True)
    mission_signals()
    effect("Hover", .085, [decay(.035, 210, 1850, .7), decay(.022, 920, 4100, .3, .015)], peak=.28)
    for i in range(1, 4):
        effect(f"EnemyStep{i}", .26, [decay(.081, 95, 1550), decay(.11, 340, 3700, .62, .045)],
            [(.09, 104 + i * 7, 55, .32)], peak=.57)


def mission_signals():
    ambience("Mission", 22, [(47, .10, 1), (94, .019, 1)], 0, 2, .16,
        creaks=((4.6, 164), (13.2, 228), (19.1, 181)))
    effect("Checkpoint", .19, [decay(.029, 280, 2800, .72),
        decay(.044, 120, 1650, .86, .052)], peak=.36, room=.13)
    effect("Panel", .24, [decay(.034, 460, 4900, .88),
        decay(.066, 95, 1320, 1, .055)], peak=.47, room=.24)
    evacuation_success()


def evacuation_success():
    effect("Success", .34, [decay(.034, 510, 3900, .70),
        decay(.09, 95, 1280, 1.15, .074),
        decay(.034, 340, 2600, .35, .12)], peak=.46, room=.27)


def controls_and_shots():
    for name, pitch in (("Click", 1), ("Confirm", .91), ("Back", 1.08)):
        effect(name, .065, [decay(.018, 520 * pitch, 5300 * pitch, 1),
            decay(.025, 180, 1450, .48, .003),
            decay(.014, 850, 3500, .30, .017)], peak=.35, room=0)
    for name, heavy in (("Pistol", False), ("Rifle", True)):
        for i in range(1, 4):
            effect(f"{name}{i}", .51 if heavy else .39, [
                decay(.019, 1500 + i * 110, 13300, 2.5),
                decay(.085 if heavy else .067, 60 + i * 7, 940, 3.2),
                decay(.045, 210, 3800, .92, .004),
                decay(.33 if heavy else .25, 100, 1300, .69, .021)],
                peak=.97 if heavy else .88, room=.74)


def throat(name, length, root, peaks, vowel, breath):
    rng = Random(name)
    phase = 0
    period = root
    pulse = 0
    previous = 0
    history = [[0, 0] for _ in vowel]
    samples = []
    for index in range(round(length * RATE)):
        t = index / RATE
        phase += period / RATE
        if phase >= 1:
            phase -= 1
            period = root * (1.11 - .31 * t / length) * rng.uniform(.81, 1.18)
            pulse = rng.uniform(.38, 1.12)
        opening = min(1, phase / .19) * max(0, 1 - phase / .69)
        glottis = opening * pulse
        source = (glottis - previous) * 3.8 + rng.uniform(-1, 1) * breath
        previous = glottis
        value = 0
        for k, (frequency, width, gain) in enumerate(vowel):
            radius = exp(-pi * width / RATE)
            center = frequency * (1.04 - .17 * t / length)
            last, older = history[k]
            current = source * (1 - radius) + 2 * radius * cos(TAU * center / RATE) * last - radius**2 * older
            history[k] = [current, last]
            value += gain * current
        envelope = sum(exp(-((t / length - at) / width)**2) for at, width in peaks)
        fade = min(1, t / .026, (length - t) / .055)
        samples.append(tanh(value * 1.2) * envelope * fade)
    save(name, [samples], .45)


def pickup_and_infected():
    effect("Pickup", .21, [decay(.029, 430, 4600, .93),
        decay(.073, 120, 1420, .82, .019),
        decay(.049, 680, 3300, .52, .063)], peak=.42, room=.12)
    low = ((360, 125, 1), (910, 165, .48), (2390, 270, .18))
    open_vowel = ((590, 145, 1), (1280, 175, .54), (2550, 300, .24))
    for name, length, root, peaks, vowel, breath in (
        ("EnemyBreath1", .95, 78, ((.24, .15), (.69, .13)), low, .22),
        ("EnemyBreath2", 1.10, 67, ((.20, .13), (.68, .21)), low, .27),
        ("EnemyAlert", .78, 93, ((.29, .18), (.68, .13)), open_vowel, .17),
        ("EnemyAttack", .49, 108, ((.30, .21), (.67, .12)), open_vowel, .19),
        ("EnemyImpact", .30, 92, ((.25, .18),), open_vowel, .23),
        ("EnemyDown", .81, 62, ((.25, .21), (.59, .16)), low, .29),
    ):
        throat(name, length, root, peaks, vowel, breath)


def final_mix():
    controls_and_shots()
    pickup_and_infected()
    for name, low, high in (("Flesh", 130, 2300), ("Headshot", 230, 3900), ("Metal", 740, 6700)):
        effect(name, .23, [decay(.048, low, high, 1.3),
            decay(.088, low * .75, high * .45, .56, .015)], peak=.51)


def grenade_burst():
    effect("GrenadeBurst", 1.52, [
        decay(0.057, 240, 7800, 1.8), decay(0.37, 32, 390, 3.6, 0.005),
        decay(0.77, 78, 1400, 1.35, 0.052), decay(0.40, 280, 4400, 0.26, 0.18),
    ], [(0.58, 79, 31, 0.72, 0.007)], peak=0.84, room=0.48)


def combat_feedback():
    global RATE
    previous_rate = RATE
    RATE = 48000
    try:
        render_combat_feedback()
    finally:
        RATE = previous_rate


def render_combat_feedback():
    score("Menu", False)
    score("Defense", True)
    ambience("Mission", 22, [(47,.11,1), (70.5,.025,3), (118,.012,4)], .075, 2, .23,
        creaks=((4.6,164), (13.2,228), (19.1,181)))
    for name, length, low, high, tone in (("Walk", .20, 160, 2300, 140),
            ("Run", .25, 115, 2800, 118), ("EnemyStep", .26, 140, 1800, 95)):
        for variant in range(4 if name == "EnemyStep" else 3, 5):
            effect(f"{name}{variant}", length,
                [decay(.085, low, high), decay(.105, 780, 4400, .59, .013 * variant)],
                [(.12, tone, tone * .52, .39)], .55 if name == "Run" else .44)
    grenade_burst()
    for label, freq in (("Flesh", 140), ("Headshot", 260)):
        effect(label, .23, [decay(.043, 140, 2700, 1.25), decay(.026, 1300, 6300, .88, .016)],
            [(.14, freq, freq * .42, .65)], .70)

    effect("Axe", .41, [decay(.22, 170, 1800, 1.3), decay(.10, 760, 6400, .95, .065)],
        [(.18, 222, 79, .46, .058), (.12, 1380, 870, .11, .096)], .72)
    effect("HitConfirm", .065, [decay(.019, 980, 4200, .46)], [(.044, 840, 420, .32)], .46, 0)
    effect("HeadConfirm", .095, [decay(.021, 1700, 6300, .44)],
        [(.045, 1230, 940, .34), (.047, 1700, 1270, .21, .024)], .49, 0)
    for rifle, label in ((False, "Pistol"), (True, "Rifle")):
        for variant in range(1, 6):
            weapon(f"{label}{variant}", rifle, variant)


def main():
    for variant in (1, 2, 3):
        weapon(f"Pistol{variant}", False, variant)
        weapon(f"Rifle{variant}", True, variant)
    for label, base in (("Pistol", 920), ("Rifle", 580)):
        effect(label + "MagazineOut", 0.25, [decay(0.10, 450, 4800, 0.9),
            decay(0.055, 900, 5100, 0.55, 0.084)], [(0.10, base, base * 0.84, 0.13)])
        effect(label + "MagazineIn", 0.21, [decay(0.042, 350, 3500, 0.6),
            decay(0.087, 280, 4100, 1.2, 0.032)], [(0.10, base * 0.41, base * 0.34, 0.37, 0.032)])
        effect(label + "Bolt", 0.26, [decay(0.037, 500, 5200, 1.0),
            decay(0.070, 650, 6200, 1.7, 0.069)], [(0.12, base * 1.66, base * 1.59, 0.2, 0.069)])
    effect("DryFire", 0.12, [decay(0.04, 1000, 6500)], [(0.045, 1110, 1050, 0.17)], 0.49)
    effect("Machete", 0.31, [decay(0.18, 800, 6900, 0.8, 0.045),
        decay(0.07, 1900, 7400, 0.55, 0.11)], peak=0.47)
    effect("Bat", 0.34, [decay(0.24, 140, 1700, 1.5, 0.035),
        decay(0.13, 300, 1200, 0.8, 0.095)], [(0.14, 170, 65, 0.23, 0.06)], 0.54)
    effect("Flesh", 0.27, [decay(0.08, 160, 2100, 1.5), decay(0.05, 950, 5100, 0.8)],
        [(0.14, 155, 62, 0.63)], 0.69)
    effect("Metal", 0.34, [decay(0.057, 560, 6700, 1.7)],
        [(0.27, 798, 790, 0.26), (0.20, 1234, 1221, 0.17), (0.12, 2430, 2390, 0.11)], 0.51)
    effect("Headshot", 0.25, [decay(0.08, 250, 4000, 1.1), decay(0.046, 1900, 7100, 1.1)],
        [(0.12, 251, 106, 0.45), (0.085, 1120, 600, 0.13)], 0.65)
    for name, weight, freq, peak in (("Walk", 0.9, 140, 0.45), ("Run", 1.7, 112, 0.56),
            ("Crouch", 0.52, 166, 0.30)):
        for variant in (1, 2):
            effect(f"{name}{variant}", 0.24, [decay(0.087, 190, 1900, weight),
                decay(0.10, 780, 4700, 0.7, 0.028 + variant * 0.007)],
                [(0.11, freq + variant * 11, freq * 0.55, 0.34)], peak)
    for name, layers, frequency, peak in (
        ("Roll", [decay(0.25, 250, 2100), decay(0.18, 180, 3500, 0.7, 0.16)], 145, 0.55),
        ("Jump", [decay(0.11, 230, 2100)], 178, 0.38),
        ("Land", [decay(0.19, 170, 2850), decay(0.08, 650, 6100, 0.55, 0.04)], 145, 0.58),
        ("HealStart", [decay(0.24, 570, 6100), decay(0.12, 1500, 6900, 0.65, 0.12)], 360, 0.40),
        ("HealDone", [decay(0.12, 380, 4300), decay(0.11, 730, 5100, 0.55, 0.08)], 460, 0.42),
        ("Supply", [decay(0.1, 450, 4200), decay(0.13, 320, 4200, 1.4, 0.11)], 290, 0.55),
        ("Deploy", [decay(0.13, 280, 3400), decay(0.17, 160, 4100, 1.8, 0.12)], 135, 0.62),
        ("Pickup", [decay(0.125, 520, 4600), decay(0.062, 790, 4200, 0.8, 0.044)], 480, 0.45),
        ("Panel", [decay(0.06, 420, 4400), decay(0.16, 110, 1600, 0.9, 0.07)], 225, 0.52),
    ):
        effect(name, 0.40, layers, [(0.14, frequency, frequency * 0.61, 0.38)], peak)
    for name, length, root, peak, attack in (
        ("Damage", 0.42, 149, 0.57, True), ("Down", 0.88, 104, 0.54, True),
        ("EnemyBreath1", 1.18, 73, 0.35, False), ("EnemyBreath2", 1.43, 61, 0.37, False),
        ("EnemyAlert", 0.94, 83, 0.50, True), ("EnemyAttack", 0.64, 105, 0.60, True),
        ("EnemyImpact", 0.45, 126, 0.48, True), ("EnemyDown", 0.94, 64, 0.51, False),
    ):
        creature(name, length, root, peak, attack)
    for name, notes, peak in (
        ("Critical", [(114, 91), (131, 85)], 0.37), ("Hover", [(690, 502)], 0.27),
        ("Click", [(575, 342)], 0.43), ("Confirm", [(327, 245), (480, 325)], 0.49),
        ("Back", [(408, 318), (295, 195)], 0.44), ("Error", [(176, 156), (169, 133)], 0.46),
        ("Checkpoint", [(208, 208), (311, 294), (415, 392)], 0.49),
        ("Failure", [(207, 163), (152, 121), (89, 66), (74, 58)], 0.55),
    ):
        short = name in ("Hover", "Click", "Confirm", "Back", "Error")
        spacing = 0.095 if short else 0.26
        ring = 0.12 if short else 0.62
        effect(name, ring * 1.6 + len(notes) * spacing, [decay(0.055, 540, 3300, 0.42)],
            [(ring, start, end, 0.60 - i * 0.065, i * spacing) for i, (start, end) in enumerate(notes)], peak)
    ambience("Menu", 16, [(46, 0.15, 2), (69, 0.060, 3), (111, 0.033, 7), (148.5, 0.014, 4)], 0.36, 2, 0.45)
    ambience("Mission", 18, [(41, 0.10, 2), (59, 0.040, 3), (88, 0.026, 4), (364.5, 0.023, 6)],
        0.56, 2, 0.44, creaks=((3.8, 281), (10.4, 193), (15.6, 331)))
    ambience("Defense", 12, [(53, 0.13, 24), (99, 0.067, 12), (111, 0.046, 9), (158.25, 0.029, 6)],
        0.28, 2, 0.46)
    ambience("Pumps", 9, [(58, 0.17, 36), (116, 0.085, 18), (174, 0.037, 27), (238, 0.034, 9)],
        0.24, 1, 0.47)
    grenade_burst()
    revision()
    final_mix()
    combat_feedback()


def weapons_only():
    global RATE
    previous_rate = RATE
    RATE = 48000
    try:
        for rifle, label in ((False, "Pistol"), (True, "Rifle")):
            for variant in range(1, 6):
                weapon(f"{label}{variant}", rifle, variant)
    finally:
        RATE = previous_rate


if __name__ == "__main__":
    if sys.argv[1:] == ["--combat-feedback"]:
        combat_feedback()
    elif sys.argv[1:] == ["--weapons"]:
        weapons_only()
    elif sys.argv[1:] == ["--revision"]:
        revision()
    elif sys.argv[1:] == ["--final-mix"]:
        final_mix()
    elif sys.argv[1:] == ["--controls-and-shots"]:
        controls_and_shots()
    elif sys.argv[1:] == ["--mission-signals"]:
        mission_signals()
    elif sys.argv[1:] == ["--grenade"]:
        grenade_burst()
    elif sys.argv[1:] == ["--evacuation-success"]:
        evacuation_success()
    elif sys.argv[1:] == ["--pickup-and-infected"]:
        pickup_and_infected()
    else:
        main()
