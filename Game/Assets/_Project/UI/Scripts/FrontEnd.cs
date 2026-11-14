using Fusion;
using LineaDeRuptura.Audio;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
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

        private void Awake()
        {
            status.text = MissionLaunch.Notice;
            if (!string.IsNullOrWhiteSpace(MissionLaunch.Notice)) GameAudio.PlayUi(AudioCue.Error);
            MissionLaunch.Notice = "";
            ShowHome();
        }

        private void OnEnable()
        {
            solo.onClick.AddListener(PrepareSolo);
            cooperative.onClick.AddListener(PrepareCooperative);
            back.onClick.AddListener(ShowHome);
            launch.onClick.AddListener(LaunchPreparedMission);
            join.onClick.AddListener(JoinMission);
            quit.onClick.AddListener(Application.Quit);
        }

        private void OnDisable()
        {
            solo.onClick.RemoveListener(PrepareSolo);
            cooperative.onClick.RemoveListener(PrepareCooperative);
            back.onClick.RemoveListener(ShowHome);
            launch.onClick.RemoveListener(LaunchPreparedMission);
            join.onClick.RemoveListener(JoinMission);
            quit.onClick.RemoveListener(Application.Quit);
        }

        private void PrepareSolo() => Prepare(false);
        private void PrepareCooperative() => Prepare(true);
        private void LaunchPreparedMission() => Launch(online ? GameMode.Host : GameMode.Single);
        private void JoinMission() => Launch(GameMode.Client);

        private void ShowHome()
        {
            home.SetActive(true);
            preparation.SetActive(false);
            mode.text = "PERFIL LOCAL   |   MENÚ PRINCIPAL";
            EventSystem.current?.SetSelectedGameObject(solo.gameObject);
        }

        private void Prepare(bool network)
        {
            online = network;
            status.text = "";
            home.SetActive(false);
            preparation.SetActive(true);
            roomFields.SetActive(network);
            launch.GetComponentInChildren<Text>().text = network ? "CREAR SALA Y JUGAR" : "INICIAR MISIÓN";
            mode.text = network ? "COOPERATIVO   |   SALA POR CÓDIGO" : "INDIVIDUAL   |   PERFIL LOCAL";
            EventSystem.current?.SetSelectedGameObject(launch.gameObject);
        }

        private void Update()
        {
            if (preparation.activeSelf && Keyboard.current?.escapeKey.wasPressedThisFrame == true)
            {
                GameAudio.PlayUi(AudioCue.Back);
                ShowHome();
            }
        }

        private void Start()
        {
            if (MissionLaunch.FromCommandLine() is { } request)
            {
                MissionLaunch.Pending = request;
                SceneManager.LoadScene("MissionLoading");
            }
        }

        private void Launch(GameMode gameMode)
        {
            MissionLaunch.Pending = new MissionLaunch.Request(gameMode, room.text, hard.isOn, startMachete.isOn ? 1 : 0);
            SceneManager.LoadScene("MissionLoading");
        }
    }
}
