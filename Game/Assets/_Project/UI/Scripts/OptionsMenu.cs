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
        [SerializeField] private Button audioTab, cameraTab, displayTab, back;
        [SerializeField] private GameObject audioPage, cameraPage, displayPage;
        [SerializeField] private Button[] displayModes;
        [SerializeField] private Text displayResolution;
        [SerializeField] private Slider[] volumes;
        [SerializeField] private Text[] values;
        [SerializeField] private Slider sensitivity;
        [SerializeField] private Toggle invert;
        [SerializeField] private AudioMixer mixer;
        private GameObject previousFocus;
        private Button[] tabs;
        private Page page;
        private DisplayModeOption? shownMode;
        private Vector2Int shownResolution;
        private enum Page { Audio, Camera, Display }
        private static readonly Color Slate = new Color32(43, 44, 46, 255);
        private static readonly Color Crimson = new Color32(105, 38, 50, 255);
        private static readonly Color Focus = new Color32(143, 54, 67, 255);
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
            tabs = new[] { audioTab, cameraTab, displayTab };
            for (int i = 0; i < tabs.Length; i++)
            {
                var category = (Page)i;
                tabs[i].onClick.AddListener(() => Category(category));
            }
            for (int i = 0; i < displayModes.Length; i++)
            {
                var mode = (DisplayModeOption)i;
                displayModes[i].onClick.AddListener(() =>
                {
                    DisplaySettings.SetMode(mode);
                    RefreshDisplay();
                });
            }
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
            Category(Page.Audio);
            DisplaySettings.SyncExternalMode();
            RefreshDisplay();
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
            if (page == Page.Display) RefreshDisplay();
            var events = EventSystem.current;
            if (events == null || events.currentSelectedGameObject != null ||
                !(events.currentInputModule is InputSystemUIInputModule module)) return;
            if (module.move?.action?.WasPerformedThisFrame() == true)
                events.SetSelectedGameObject(tabs[(int)page].gameObject);
        }

        public void Close()
        {
            PlayerPrefs.Save();
            gameObject.SetActive(false);
            EventSystem.current?.SetSelectedGameObject(previousFocus);
        }

        private void OnDisable() => DisplaySettings.SaveWindowSize();

        private void Category(Page category)
        {
            page = category;
            audioPage.SetActive(page == Page.Audio);
            cameraPage.SetActive(page == Page.Camera);
            displayPage.SetActive(page == Page.Display);
            Selectable first = page switch
            {
                Page.Audio => volumes[0],
                Page.Camera => sensitivity,
                _ => displayModes[0]
            };
            var tab = tabs[(int)page];
            SetNavigation(back, tab, tab);
            for (int i = 0; i < tabs.Length; i++)
            {
                Paint(tabs[i], i == (int)page);
                SetNavigation(tabs[i], back, first, i > 0 ? tabs[i - 1] : null,
                    i + 1 < tabs.Length ? tabs[i + 1] : null);
            }
            if (page == Page.Camera)
            {
                SetNavigation(sensitivity, tab, invert);
                SetNavigation(invert, sensitivity, back);
            }
            else if (page == Page.Audio)
            {
                SetRows(volumes, tab);
            }
            else
            {
                SetRows(displayModes, tab);
                RefreshDisplay();
            }
        }

        private void SetRows(Selectable[] rows, Selectable tab)
        {
            for (int i = 0; i < rows.Length; i++)
                SetNavigation(rows[i], i == 0 ? tab : rows[i - 1], i + 1 == rows.Length ? back : rows[i + 1]);
        }

        private void RefreshDisplay()
        {
            var mode = DisplaySettings.CurrentMode;
            if (shownMode != mode)
            {
                for (int i = 0; i < displayModes.Length; i++) Paint(displayModes[i], i == (int)mode);
                shownMode = mode;
            }
            var resolution = new Vector2Int(Screen.width, Screen.height);
            if (shownResolution == resolution) return;
            displayResolution.text = "Resolución actual: " + DisplaySettings.CurrentResolutionLabel();
            shownResolution = resolution;
        }

        private static void Paint(Button control, bool active)
        {
            if (QuarantineChoice.Apply(control, active)) return;
            var colors = control.colors;
            colors.normalColor = active ? Crimson : Slate;
            colors.selectedColor = active ? Focus : Crimson;
            colors.highlightedColor = active ? Focus : Crimson;
            control.colors = colors;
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
