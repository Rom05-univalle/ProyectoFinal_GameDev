"""Fetch verified CC0 human pain/grunt packs and generate urgent combat voice callouts via edge-tts.

Outputs raw audio files into Tools/Audio/.cache/ for decoding and DSP mastering
by Tools/Audio/master_combat_audio.py (run inside Blender 5.2 Python with aud + numpy).

CC0 Sources (recorded in Docs/ASSETS.md):
  - OpenGameArt: 'Grunts - Male Death and Pain' (CC0)
    https://opengameart.org/content/grunts-male-death-and-pain
  - OpenGameArt: 'Female RPG Voice Starter Pack' by Cici Fyre (CC0)
    https://opengameart.org/content/female-rpg-voice-starter-pack
"""
import asyncio
import urllib.request
import zipfile
from pathlib import Path
import edge_tts

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "Tools" / "Audio" / ".cache"
CC0_DIR = CACHE / "cc0"
TTS_DIR = CACHE / "tts"

CC0_URLS = {
    "male_grunts.wav": "https://opengameart.org/sites/default/files/death%20pain%20grunts.wav",
    "female_rpg_pack.zip": "https://opengameart.org/sites/default/files/RPG%20Voice%20Starter%20Pack.zip",
}

# Urgent short tactical combat lines (male operators vs female Medic/Ugeer)
CALLOUTS = {
    # Rally / movement / hype
    "VoiceRallyMale1": ("en-US-AndrewMultilingualNeural", "+16%", "+2Hz", "Come on! Move!"),
    "VoiceRallyMale2": ("en-US-BrianMultilingualNeural", "+15%", "+1Hz", "Let's go! Push up!"),
    "VoiceRallyMale3": ("en-US-GuyNeural", "+18%", "+2Hz", "Stay sharp! Here they come!"),
    "VoiceRallyFemale1": ("en-US-AvaMultilingualNeural", "+16%", "+3Hz", "Come on! Let's go!"),
    "VoiceRallyFemale2": ("en-US-JennyNeural", "+18%", "+2Hz", "Move up! Stay together!"),
    "VoiceRallyFemale3": ("en-US-EmmaMultilingualNeural", "+15%", "+2Hz", "Get ready! Incoming!"),

    # Reloading
    "VoiceReloadMale1": ("en-US-AndrewMultilingualNeural", "+18%", "+2Hz", "Reloading!"),
    "VoiceReloadMale2": ("en-US-GuyNeural", "+18%", "+1Hz", "Cover me, reloading!"),
    "VoiceReloadFemale1": ("en-US-AvaMultilingualNeural", "+18%", "+3Hz", "Reloading!"),
    "VoiceReloadFemale2": ("en-US-JennyNeural", "+18%", "+2Hz", "Changing mag, cover me!"),

    # Grenade throw
    "VoiceGrenadeMale1": ("en-US-BrianMultilingualNeural", "+20%", "+4Hz", "Frag out!"),
    "VoiceGrenadeMale2": ("en-US-GuyNeural", "+20%", "+3Hz", "Grenade! Watch out!"),
    "VoiceGrenadeFemale1": ("en-US-AvaMultilingualNeural", "+20%", "+4Hz", "Frag out!"),
    "VoiceGrenadeFemale2": ("en-US-JennyNeural", "+20%", "+3Hz", "Grenade out, clear!"),

    # Kill / Headshot confirmation
    "VoiceKillMale1": ("en-US-AndrewMultilingualNeural", "+16%", "+2Hz", "Got one!"),
    "VoiceKillMale2": ("en-US-GuyNeural", "+18%", "+3Hz", "Headshot!"),
    "VoiceKillMale3": ("en-US-BrianMultilingualNeural", "+16%", "+1Hz", "Target down!"),
    "VoiceKillFemale1": ("en-US-AvaMultilingualNeural", "+16%", "+3Hz", "Got one!"),
    "VoiceKillFemale2": ("en-US-EmmaMultilingualNeural", "+18%", "+3Hz", "Clean headshot!"),
    "VoiceKillFemale3": ("en-US-JennyNeural", "+16%", "+2Hz", "Hostile down!"),

    # Tactical Ping / Mark
    "VoicePingMale1": ("en-US-AndrewMultilingualNeural", "+18%", "+3Hz", "Infected, over there!"),
    "VoicePingMale2": ("en-US-GuyNeural", "+18%", "+2Hz", "Over here!"),
    "VoicePingMale3": ("en-US-BrianMultilingualNeural", "+18%", "+2Hz", "Target spotted!"),
    "VoicePingFemale1": ("en-US-AvaMultilingualNeural", "+18%", "+3Hz", "Infected spotted!"),
    "VoicePingFemale2": ("en-US-JennyNeural", "+18%", "+2Hz", "Over here! Look!"),
    "VoicePingFemale3": ("en-US-EmmaMultilingualNeural", "+18%", "+3Hz", "Eyes on target!"),

    # Healing
    "VoiceHealMale1": ("en-US-AndrewMultilingualNeural", "+14%", "+0Hz", "Patching up!"),
    "VoiceHealMale2": ("en-US-BrianMultilingualNeural", "+14%", "+0Hz", "Healing, cover me!"),
    "VoiceHealFemale1": ("en-US-AvaMultilingualNeural", "+14%", "+1Hz", "Patching up!"),
    "VoiceHealFemale2": ("en-US-JennyNeural", "+14%", "+1Hz", "Hold still, healing!"),

    # Extra urgent hit callouts (mixed alongside raw CC0 pain grunts!)
    "VoicePainMale4": ("en-US-GuyNeural", "+24%", "+4Hz", "Ah! I'm hit!"),
    "VoicePainFemale4": ("en-US-JennyNeural", "+24%", "+5Hz", "Ah! Watch it!"),
    "VoiceDownMale2": ("en-US-BrianMultilingualNeural", "+16%", "-2Hz", "Argh! I'm down! Help!"),
    "VoiceDownFemale2": ("en-US-AvaMultilingualNeural", "+16%", "+0Hz", "Ah! I'm down! Need help!"),
}


def download_cc0():
    CC0_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in CC0_URLS.items():
        dst = CC0_DIR / fname
        if not dst.exists() or dst.stat().st_size == 0:
            print(f"Downloading CC0 {fname}...")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=20).read()
            dst.write_bytes(data)
            print(f"  Saved {dst.name} ({len(data)} bytes)")
    zpath = CC0_DIR / "female_rpg_pack.zip"
    extract_dir = CC0_DIR / "female_rpg_pack"
    if zpath.exists() and not extract_dir.exists():
        extract_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(extract_dir)
        files = sorted(p.relative_to(extract_dir).as_posix() for p in extract_dir.rglob("*") if p.is_file())
        print(f"Extracted female CC0 pack ({len(files)} files):", files[:20])


async def generate_tts():
    TTS_DIR.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(2)

    async def synth_one(name, voice, rate, pitch, text):
        out = TTS_DIR / f"{name}.mp3"
        if out.exists() and out.stat().st_size > 1000:
            return
        async with sem:
            for attempt in range(4):
                try:
                    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
                    await comm.save(str(out))
                    print(f"TTS OK: {name}.mp3 ({out.stat().st_size} bytes)")
                    await asyncio.sleep(0.18)
                    return
                except Exception as exc:
                    if attempt == 3:
                        raise
                    await asyncio.sleep(0.8 * (attempt + 1))

    tasks = [synth_one(k, *v) for k, v in CALLOUTS.items()]
    await asyncio.gather(*tasks)


def main():
    download_cc0()
    asyncio.run(generate_tts())
    print("All raw CC0 human grunts and neural combat callouts ready.")


if __name__ == "__main__":
    main()
