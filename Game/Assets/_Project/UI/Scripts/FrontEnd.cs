using Fusion;
using LineaDeRuptura.Audio;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class FrontEnd : MonoBehaviour
    {
        [SerializeField] private GameObject home;
        [SerializeField] private GameObject preparation;
        [SerializeField] private GameObject levelSelection;
        [SerializeField] private Button availableLevel;
        [SerializeField] private Button levelBack;
        [SerializeField] private GameObject roomFields;
        [SerializeField] private Text mode;
        [SerializeField] private Text status;
        [SerializeField] private InputField room;
        [SerializeField] private Toggle hard;
        [SerializeField] private Toggle startMachete;
        [SerializeField] private Button solo;
        [SerializeField] private Button cooperative;
        [SerializeField] private Button back;
        [SerializeField] private Button launch;
        [SerializeField] private Button join;
        [SerializeField] private Button quit;
        private bool online;
        private bool launching;
        private Button homeSelection;

        private void Awake()
        {
            solo.onClick.AddListener(() => SelectCampaign(false));
            cooperative.onClick.AddListener(() => SelectCampaign(true));
            availableLevel.onClick.AddListener(Prepare);
            levelBack.onClick.AddListener(ShowHome);
            back.onClick.AddListener(ShowLevels);
            launch.onClick.AddListener(() => Launch(online ? GameMode.Host : GameMode.Single));
            join.onClick.AddListener(() => Launch(GameMode.Client));
            quit.onClick.AddListener(Quit);
            room.onValueChanged.AddListener(UpdateJoin);
            status.text = MissionLaunch.Notice;
            if (!string.IsNullOrWhiteSpace(MissionLaunch.Notice)) GameAudio.PlayUi(AudioCue.Error);
            MissionLaunch.Notice = null;
            homeSelection = solo;
        }

        private void Start()
        {
            if (MissionLaunch.FromCommandLine() is { } request)
            {
                BeginLoading(request);
                return;
            }
            ShowHome();
        }

        private void ShowHome()
        {
            home.SetActive(true);
            preparation.SetActive(false);
            levelSelection.SetActive(false);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void SelectCampaign(bool network)
        {
            online = network;
            homeSelection = network ? cooperative : solo;
            status.text = "";
            ShowLevels();
        }

        private void ShowLevels()
        {
            home.SetActive(false);
            preparation.SetActive(false);
            levelSelection.SetActive(true);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void Prepare()
        {
            home.SetActive(false);
            levelSelection.SetActive(false);
            preparation.SetActive(true);
            roomFields.SetActive(online);
            launch.GetComponentInChildren<Text>().text = online ? "CREAR SALA Y JUGAR" : "INICIAR MISIÓN";
            mode.text = online ? "COOPERATIVO" : "INDIVIDUAL";
            UpdateJoin(room.text);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void UpdateJoin(string code) => join.interactable = online && !string.IsNullOrWhiteSpace(code);

        private void Update()
        {
            if ((preparation.activeSelf || levelSelection.activeSelf) &&
                Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                GameAudio.PlayUi(AudioCue.Back);
                if (preparation.activeSelf) ShowLevels();
                else ShowHome();
                return;
            }
            var events = EventSystem.current;
            if (launching || events == null || events.currentSelectedGameObject != null ||
                !(events.currentInputModule is InputSystemUIInputModule inputModule)) return;
            var move = inputModule.move?.action;
            if (move == null || !move.WasPerformedThisFrame() || move.ReadValue<Vector2>().sqrMagnitude < 0.16f)
                return;

            var first = preparation.activeSelf ? launch : levelSelection.activeSelf ? availableLevel : homeSelection;
            events.SetSelectedGameObject(first.gameObject);
        }

        private void Launch(GameMode gameMode)
        {
            if (gameMode == GameMode.Client && !join.interactable) return;
            BeginLoading(new MissionLaunch.Request(gameMode, room.text.Trim(), hard.isOn, startMachete.isOn ? 1 : 0));
        }

        private void BeginLoading(MissionLaunch.Request request)
        {
            if (launching) return;
            launching = true;
            MissionLaunch.Pending = request;
            SceneManager.LoadScene("MissionLoading");
        }

        private static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
