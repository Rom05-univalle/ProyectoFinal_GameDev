using System;
using UnityEngine;

namespace LineaDeRuptura.Audio
{
    public enum AudioCue
    {
        None, Pistol, Rifle, PistolMagazineOut, PistolMagazineIn, PistolBolt,
        RifleMagazineOut, RifleMagazineIn, RifleBolt, DryFire, Machete, Bat, Flesh,
        Metal, Headshot, Walk, Run, Crouch, Roll, Jump, Land, HealStart, HealDone,
        Supply, Deploy, Pickup, Panel, Damage, Down, EnemyBreath, EnemyAlert,
        EnemyAttack, EnemyImpact, EnemyDown, Critical, Hover, Click, Confirm, Back,
        Error, Checkpoint, Success, Failure, EnemyStep, GrenadeBurst, Axe, HitConfirm, HeadConfirm,
        PingEnemy, PingLocation, MeleeSlashHit, GrenadeBounce,
        VoicePainMale, VoicePainFemale, VoiceDownMale, VoiceDownFemale,
        VoiceRallyMale, VoiceRallyFemale, VoiceReloadMale, VoiceReloadFemale,
        VoiceGrenadeMale, VoiceGrenadeFemale, VoiceKillMale, VoiceKillFemale,
        VoicePingMale, VoicePingFemale, VoiceHealMale, VoiceHealFemale
    }

    [CreateAssetMenu(menuName = "Línea de Ruptura/Sound Bank")]
    public sealed class SoundBank : ScriptableObject
    {
        [Serializable]
        private struct Entry
        {
            public AudioCue cue;
            public AudioClip[] clips;
            public Vector2 volume;
            public Vector2 pitch;
        }

        [SerializeField] private Entry[] entries = Array.Empty<Entry>();

        public bool TrySample(AudioCue cue, out AudioClip clip, out float volume, out float pitch)
        {
            clip = null;
            volume = 0;
            pitch = 1;
            foreach (var entry in entries)
            {
                if (entry.cue != cue || entry.clips == null || entry.clips.Length == 0) continue;
                clip = entry.clips[UnityEngine.Random.Range(0, entry.clips.Length)];
                volume = UnityEngine.Random.Range(entry.volume.x, entry.volume.y);
                pitch = UnityEngine.Random.Range(entry.pitch.x, entry.pitch.y);
                return clip != null;
            }
            return false;
        }
    }
}
