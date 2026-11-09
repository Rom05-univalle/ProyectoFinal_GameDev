using Fusion;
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
            solo.onClick.AddListener(() => Prepare(false));
            cooperative.onClick.AddListener(() => Prepare(true));
            back.onClick.AddListener(() => ShowHome());
            launch.onClick.AddListener(() => Launch(online ? GameMode.Host : GameMode.Single));
            join.onClick.AddListener(() => Launch(GameMode.Client));
            quit.onClick.AddListener(Application.Quit);
            status.text = MissionLaunch.Notice;
            MissionLaunch.Notice = "";
            ShowHome();
        }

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
                ShowHome();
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
