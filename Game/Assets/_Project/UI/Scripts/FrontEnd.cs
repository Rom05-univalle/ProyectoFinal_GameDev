using Fusion;
using LineaDeRuptura.Audio;
using LineaDeRuptura.Progression;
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
        [SerializeField] private LobbyMenu lobby;
        [SerializeField] private GameObject cover;
        [SerializeField] private ClassMenu classes;
        [SerializeField] private Button homeClasses;
        [SerializeField] private Button operationClasses;
        [SerializeField] private Button preparationClasses;
        [SerializeField] private Text activeClass;
        [SerializeField] private Text operationMode;
        [SerializeField] private OptionsMenu options;
        [SerializeField] private Button openOptions;
        private bool online;
        private bool launching;
        private Button homeSelection;
        private GameObject classReturn;

        private void Awake()
        {
            solo.onClick.AddListener(() => SelectCampaign(false));
            cooperative.onClick.AddListener(() => SelectCampaign(true));
            availableLevel.onClick.AddListener(Prepare);
            levelBack.onClick.AddListener(ShowHome);
            back.onClick.AddListener(ShowLevels);
            launch.onClick.AddListener(() => Launch(online ? GameMode.Host : GameMode.Single));
            join.onClick.AddListener(() => Launch(GameMode.Client));
            openOptions.onClick.AddListener(options.Open);
            quit.onClick.AddListener(Quit);
            homeClasses.onClick.AddListener(() => OpenClasses(home));
            operationClasses.onClick.AddListener(() => OpenClasses(levelSelection));
            preparationClasses.onClick.AddListener(() => OpenClasses(preparation));
            classes.Back += CloseClasses;
            hard.onValueChanged.AddListener(_ => UpdateDifficulty());
            room.onValueChanged.AddListener(UpdateJoin);
            status.text = MissionLaunch.Notice;
            if (!string.IsNullOrWhiteSpace(MissionLaunch.Notice)) GameAudio.PlayUi(AudioCue.Error);
            MissionLaunch.Notice = null;
            homeSelection = solo;
        }

        private void Start()
        {
            if (MissionLaunch.ReturningToPreparation is { } previous)
            {
                MissionLaunch.ReturningToPreparation = null;
                online = true;
                room.text = previous.Room;
                hard.isOn = previous.Hard;
                startMachete.isOn = previous.InitialSlot == 1;
                Prepare();
                return;
            }
            if (MissionLaunch.FromCommandLine() is { } request)
            {
                if (request.Mode == GameMode.Single) BeginLoading(request);
                else OpenLobby(request);
                return;
            }
            ShowHome();
        }

        private void ShowHome()
        {
            cover.SetActive(true);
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
            cover.SetActive(false);
            home.SetActive(false);
            preparation.SetActive(false);
            levelSelection.SetActive(true);
            operationMode.text = online ? "COOPERATIVO" : "INDIVIDUAL";
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void Prepare()
        {
            cover.SetActive(false);
            home.SetActive(false);
            levelSelection.SetActive(false);
            preparation.SetActive(true);
            roomFields.SetActive(online);
            UpdateDifficulty();
            launch.GetComponentInChildren<Text>().text = online ? "CREAR SALA" : "INICIAR MISIÓN";
            mode.text = online ? "COOPERATIVO" : "INDIVIDUAL";
            activeClass.text = online ? "La clase se elige en la sala." : "Clase equipada  /  " + ClassProfile.Label(ClassProfile.Selected);
            UpdateJoin(room.text);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void UpdateDifficulty()
        {
            var label = hard.GetComponentInChildren<Text>();
            if (label != null) label.text = hard.isOn ? "Difícil · Reinicio completo" : "Normal · Con checkpoint";
        }

        private void UpdateJoin(string code)
        {
            bool hasCode = !string.IsNullOrWhiteSpace(code);
            join.interactable = online && hasCode;
            launch.interactable = !online || hasCode;
        }

        private void Update()
        {
            if (options.gameObject.activeSelf)
            {
                if (Keyboard.current?.escapeKey.wasPressedThisFrame == true) options.Close();
                return;
            }
            if (classes.gameObject.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                classes.GoBack();
                return;
            }
            if (lobby.gameObject.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                lobby.Leave();
                return;
            }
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

            var first = classes.gameObject.activeSelf ? classes.FirstAction :
                lobby.gameObject.activeSelf ? lobby.FirstAction :
                preparation.activeSelf ? (launch.interactable ? launch : back) :
                levelSelection.activeSelf ? availableLevel : homeSelection;
            events.SetSelectedGameObject(first.gameObject);
        }

        private void OpenClasses(GameObject from)
        {
            classReturn = from;
            from.SetActive(false);
            cover.SetActive(false);
            classes.gameObject.SetActive(true);
            EventSystem.current?.SetSelectedGameObject(null);
        }

        private void CloseClasses()
        {
            classes.gameObject.SetActive(false);
            if (classReturn == preparation) Prepare();
            else if (classReturn == levelSelection) ShowLevels();
            else ShowHome();
        }

        private void Launch(GameMode gameMode)
        {
            if (gameMode != GameMode.Single && string.IsNullOrWhiteSpace(room.text)) return;
            var request = new MissionLaunch.Request(gameMode, room.text.Trim(), hard.isOn,
                startMachete.isOn ? 1 : 0, ClassProfile.Selected);
            if (gameMode == GameMode.Single) BeginLoading(request);
            else OpenLobby(request);
        }

        private async void OpenLobby(MissionLaunch.Request request)
        {
            online = true;
            cover.SetActive(false);
            home.SetActive(false);
            levelSelection.SetActive(false);
            preparation.SetActive(false);
            EventSystem.current?.SetSelectedGameObject(null);
            await lobby.Open(request);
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
