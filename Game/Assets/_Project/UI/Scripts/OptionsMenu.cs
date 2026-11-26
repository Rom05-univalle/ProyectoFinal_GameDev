using UnityEngine;
using UnityEngine.Audio;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class OptionsMenu : MonoBehaviour
    {
        [SerializeField] private Button audioTab, cameraTab, back;
        [SerializeField] private GameObject audioPage, cameraPage;
        [SerializeField] private Slider[] volumes;
        [SerializeField] private Text[] values;
        [SerializeField] private Slider sensitivity;
        [SerializeField] private Toggle invert;
        [SerializeField] private AudioMixer mixer;
        private GameObject previousFocus;
        private static readonly string[] Channels = { "MasterVolume", "MusicAmbienceVolume", "SFXVolume", "UIVolume" };
        private const string Key = "campaign.options.";
        public static float LookScale { get; private set; } = 1;
        public static bool InvertY { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ReadCamera()
        {
            LookScale = PlayerPrefs.GetFloat(Key + "sensitivity", 1);
            InvertY = PlayerPrefs.GetInt(Key + "invert") == 1;
        }

        public static void ApplySavedAudio(AudioMixer target)
        {
            foreach (var channel in Channels)
                if (PlayerPrefs.HasKey(Key + channel)) target.SetFloat(channel, PlayerPrefs.GetFloat(Key + channel));
        }

        private void Awake()
        {
            audioTab.onClick.AddListener(() => Category(true));
            cameraTab.onClick.AddListener(() => Category(false));
            back.onClick.AddListener(Close);
            for (int i = 0; i < volumes.Length; i++)
            {
                int index = i;
                volumes[i].onValueChanged.AddListener(v => SetVolume(index, v));
            }
            sensitivity.onValueChanged.AddListener(v =>
            {
                LookScale = v;
                values[4].text = v.ToString("0.0") + "×";
                PlayerPrefs.SetFloat(Key + "sensitivity", v);
            });
            invert.onValueChanged.AddListener(on => { InvertY = on; PlayerPrefs.SetInt(Key + "invert", on ? 1 : 0); });
        }

        public void Open()
        {
            bool pointerOpened = Mouse.current?.leftButton.wasReleasedThisFrame == true;
            previousFocus = pointerOpened ? null : EventSystem.current?.currentSelectedGameObject;
            gameObject.SetActive(true);
            Category(true);
            for (int i = 0; i < volumes.Length; i++)
            {
                mixer.GetFloat(Channels[i], out float db);
                float v = db <= -80 ? 0 : Mathf.Pow(10, db / 20f);
                volumes[i].SetValueWithoutNotify(v);
                values[i].text = Mathf.RoundToInt(v * 100) + " %";
            }
            sensitivity.SetValueWithoutNotify(LookScale);
            values[4].text = LookScale.ToString("0.0") + "×";
            invert.SetIsOnWithoutNotify(InvertY);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void Update()
        {
            var events = EventSystem.current;
            if (events == null || events.currentSelectedGameObject != null ||
                !(events.currentInputModule is InputSystemUIInputModule module)) return;
            if (module.move?.action?.WasPerformedThisFrame() == true)
                events.SetSelectedGameObject((audioPage.activeSelf ? audioTab : cameraTab).gameObject);
        }

        public void Close()
        {
            PlayerPrefs.Save();
            gameObject.SetActive(false);
            EventSystem.current?.SetSelectedGameObject(previousFocus);
        }

        private void Category(bool audio)
        {
            audioPage.SetActive(audio);
            cameraPage.SetActive(!audio);
            Selectable first = audio ? volumes[0] : sensitivity;
            Selectable tab = audio ? audioTab : cameraTab;
            SetNavigation(back, tab, tab);
            SetNavigation(audioTab, back, first, null, cameraTab);
            SetNavigation(cameraTab, back, first, audioTab, null);
            if (audio)
            {
                for (int i = 0; i < volumes.Length; i++)
                    SetNavigation(volumes[i], i == 0 ? tab : volumes[i - 1],
                        i + 1 == volumes.Length ? back : volumes[i + 1]);
            }
            else
            {
                SetNavigation(sensitivity, tab, invert);
                SetNavigation(invert, sensitivity, back);
            }
        }

        // Keep controller focus inside the overlay while the menu behind it is still visible.
        private static void SetNavigation(Selectable control, Selectable up, Selectable down,
            Selectable left = null, Selectable right = null)
        {
            control.navigation = new Navigation
            {
                mode = Navigation.Mode.Explicit, selectOnUp = up, selectOnDown = down,
                selectOnLeft = left, selectOnRight = right
            };
        }

        private void SetVolume(int index, float value)
        {
            float db = value <= 0 ? -80 : Mathf.Log10(value) * 20f;
            mixer.SetFloat(Channels[index], db);
            PlayerPrefs.SetFloat(Key + Channels[index], db);
            values[index].text = Mathf.RoundToInt(value * 100) + " %";
        }
    }
}
