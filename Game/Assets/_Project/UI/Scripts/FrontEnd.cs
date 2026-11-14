using Fusion;
using LineaDeRuptura.Audio;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class FrontEnd : MonoBehaviour
    {
        [SerializeField] private GameObject home;
        [SerializeField] private GameObject preparation;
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
            solo.onClick.AddListener(() => Prepare(false));
            cooperative.onClick.AddListener(() => Prepare(true));
            back.onClick.AddListener(ShowHome);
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
            EventSystem.current?.SetSelectedGameObject(homeSelection.gameObject);
        }

        private void Prepare(bool network)
        {
            online = network;
            homeSelection = network ? cooperative : solo;
            status.text = "";
            home.SetActive(false);
            preparation.SetActive(true);
            roomFields.SetActive(network);
            launch.GetComponentInChildren<Text>().text = network ? "CREAR SALA Y JUGAR" : "INICIAR MISIÓN";
            mode.text = network ? "COOPERATIVO" : "INDIVIDUAL";
            UpdateJoin(room.text);
            EventSystem.current?.SetSelectedGameObject(launch.gameObject);
        }

        private void UpdateJoin(string code) => join.interactable = online && !string.IsNullOrWhiteSpace(code);

        private void Update()
        {
            if (preparation.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                GameAudio.PlayUi(AudioCue.Back);
                ShowHome();
            }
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
