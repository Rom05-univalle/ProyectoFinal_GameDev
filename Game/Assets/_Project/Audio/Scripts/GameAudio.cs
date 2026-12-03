using UnityEngine;
using UnityEngine.SceneManagement;

namespace LineaDeRuptura.Audio
{
    [DefaultExecutionOrder(-100)]
    public sealed class GameAudio : MonoBehaviour
    {
        private const float FadeTime = 1.25f;
        private const int EnemyVoiceLimit = 5;

        [SerializeField] private SoundBank bank;
        [SerializeField] private AudioSource menuBed;
        [SerializeField] private AudioSource missionBed;
        [SerializeField] private AudioSource defenseBed;
        [SerializeField] private AudioSource[] worldVoices;
        [SerializeField] private AudioSource[] interfaceVoices;
        private static GameAudio instance;
        private bool[] enemyVoices;
        private float menuTarget;
        private float missionTarget;
        private float defenseTarget;
        private float loadingTarget;
        private float nextHover;
        private float duckUntil;
        private float musicGain = 1f;

        public static bool Ready => instance != null;

        private void OnEnable()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }

            instance = this;
            DontDestroyOnLoad(gameObject);
            enemyVoices = new bool[worldVoices.Length];
            SceneManager.activeSceneChanged += OnSceneChanged;
            OnSceneChanged(default, SceneManager.GetActiveScene());
        }

        private void Start()
        {
            if (instance == this && menuBed.outputAudioMixerGroup != null)
                UI.OptionsMenu.ApplySavedAudio(menuBed.outputAudioMixerGroup.audioMixer);
        }

        private void OnDisable()
        {
            SceneManager.activeSceneChanged -= OnSceneChanged;
            if (instance == this) instance = null;
        }

        private void OnSceneChanged(Scene previous, Scene next)
        {
            bool loading = next.name == "MissionLoading";
            bool mission = false;
            for (int i = 0; i < Missions.MissionCatalog.Count; i++)
            {
                var entry = Missions.MissionCatalog.GetAt(i);
                if (entry.Playable && entry.SceneName == next.name) { mission = true; break; }
            }
            menuTarget = mission ? 0 : loading ? 0.54f : 0.72f;
            missionTarget = mission ? 0.48f : 0;
            loadingTarget = loading ? 0.19f : 0;
            defenseTarget = 0;
            foreach (var voice in worldVoices) voice.Stop();
        }

        private void Update()
        {
            musicGain = Mathf.MoveTowards(musicGain, Time.unscaledTime < duckUntil ? .75f : 1f,
                Time.unscaledDeltaTime * (Time.unscaledTime < duckUntil ? 5f : 1.4f));
            Fade(menuBed, menuTarget * musicGain);
            Fade(missionBed, missionTarget * musicGain);
            Fade(defenseBed, Mathf.Max(loadingTarget, defenseTarget) * musicGain);
        }

        private static void Fade(AudioSource source, float target)
        {
            source.volume = Mathf.MoveTowards(source.volume, target, Time.unscaledDeltaTime / FadeTime);
            if (target > 0 && !source.isPlaying) source.Play();
            if (source.volume == 0 && target == 0 && source.isPlaying) source.Stop();
        }

        public static void SetDefense(bool active)
        {
            if (Ready) instance.defenseTarget = active ? 0.54f : 0;
        }

        public static void PlayUi(AudioCue cue)
        {
            if (!Ready) return;
            if (cue == AudioCue.Hover)
            {
                if (Time.unscaledTime < instance.nextHover) return;
                instance.nextHover = Time.unscaledTime + 0.16f;
            }

            instance.Play(instance.interfaceVoices, cue, Vector3.zero, false);
        }

        public static void PlayWorld(AudioCue cue, Vector3 position, bool enemy = false)
        {
            if (Ready) instance.Play(instance.worldVoices, cue, position, enemy);
        }

        private void Play(AudioSource[] sources, AudioCue cue, Vector3 position, bool enemy)
        {
            bool world = sources == worldVoices;
            int free = -1;
            int activeEnemies = 0;
            int enemyVoice = -1;
            for (int index = 0; index < sources.Length; index++)
            {
                if (!sources[index].isPlaying)
                {
                    if (free < 0) free = index;
                }
                else if (world && enemyVoices[index])
                {
                    activeEnemies++;
                    enemyVoice = index;
                }
            }
            if (free < 0 && cue is (AudioCue.Pistol or AudioCue.Rifle or AudioCue.GrenadeBurst or
                AudioCue.Headshot or AudioCue.MeleeSlashHit or AudioCue.VoicePainMale or AudioCue.VoicePainFemale or
                AudioCue.VoiceDownMale or AudioCue.VoiceDownFemale))
                free = enemyVoice;
            if (free < 0 || (enemy && activeEnemies >= EnemyVoiceLimit) ||
                !bank.TrySample(cue, out var clip, out var volume, out var pitch)) return;

            var source = sources[free];
            if (world)
            {
                enemyVoices[free] = enemy;
                source.transform.position = position;
            }
            if (cue == AudioCue.GrenadeBurst) duckUntil = Time.unscaledTime + 0.85f;
            else if (cue == AudioCue.Pistol || cue == AudioCue.Rifle)
                duckUntil = Mathf.Max(duckUntil, Time.unscaledTime + 0.14f);
            else if (cue >= AudioCue.VoicePainMale)
                duckUntil = Mathf.Max(duckUntil, Time.unscaledTime + 0.45f);
            source.clip = clip;
            source.volume = cue == AudioCue.Hover ? volume * 0.55f : volume;
            source.pitch = pitch;
            source.Play();
        }
    }
}
