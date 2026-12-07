using System;
using System.Threading.Tasks;
using Fusion;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Progression;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class LobbyMenu : MonoBehaviour
    {
        [SerializeField] private NetworkRunner runnerPrefab;
        [SerializeField] private LobbyRoom room;
        [SerializeField] private Text heading;
        [SerializeField] private Text missionLabel;
        [SerializeField] private RawImage missionArt;
        [SerializeField] private Texture[] missionCovers;
        [SerializeField] private Text status;
        [SerializeField] private Text[] seats;
        [SerializeField] private Button[] classes;
        [SerializeField] private Button ready;
        [SerializeField] private Button launch;
        [SerializeField] private Button leave;
        [SerializeField] private Button openClassesButton;
        [Header("Host Mission & Difficulty Controls")]
        [SerializeField] private Button missionOneButton;
        [SerializeField] private Button missionTwoButton;
        [SerializeField] private Button missionThreeButton;
        [SerializeField] private Button missionFourButton;
        [SerializeField] private Button missionFiveButton;
        [SerializeField] private Button normalDifficultyButton;
        [SerializeField] private Button hardDifficultyButton;
        [SerializeField] private Text difficultyInfo;

        private static readonly string[] ClassNames = { "Granadero", "Médico", "Fusilero", "Bombero" };
        private static readonly Color ActiveChoiceBg = new Color(0.62f, 0.16f, 0.22f, 0.96f);
        private static readonly Color InactiveChoiceBg = new Color(0.14f, 0.16f, 0.19f, 0.92f);
        private static readonly Color ClassNormalBg = new Color(0.145f, 0.169f, 0.184f, 1f);
        private static readonly Color ClassSelectedBg = new Color(0.56f, 0.16f, 0.21f, 1f);
        private NetworkRunner runner;
        private NetworkEvents events;
        private MissionLaunch.Request request;
        private bool busy;
        private bool missionSynced;
        private bool profileSynced;
        private string notice;
        public OperatorClass LocalClass { get; private set; } = OperatorClass.Combatant;
        public event Action OpenClassesRequested;
        public Button FirstAction => ready.interactable ? ready : leave;

        private void Awake()
        {
            for (int index = 0; index < classes.Length; index++)
            {
                var selection = (OperatorClass)index;
                classes[index].onClick.AddListener(() => SelectClass(selection));
            }
            ready.onClick.AddListener(ToggleReady);
            launch.onClick.AddListener(() => room.Launch(0));
            leave.onClick.AddListener(Leave);
            if (openClassesButton == null)
            {
                var found = transform.Find("LobbyClassesButton");
                if (found != null) openClassesButton = found.GetComponent<Button>();
            }
            if (openClassesButton != null)
                openClassesButton.onClick.AddListener(() => { if (RoomReady && !room.Launching) OpenClassesRequested?.Invoke(); });
            if (missionOneButton != null)
                missionOneButton.onClick.AddListener(() => SetHostMission(MissionId.Mission01_AbrirPaso));
            if (missionTwoButton != null)
                missionTwoButton.onClick.AddListener(() => SetHostMission(MissionId.Mission02_AvenidaCortada));
            if (missionThreeButton != null)
                missionThreeButton.onClick.AddListener(() => SetHostMission(MissionId.Mission03_LineaSubterranea));
            if (missionFourButton != null)
                missionFourButton.onClick.AddListener(() => SetHostMission(MissionId.Mission04_ViaductoRoto));
            if (missionFiveButton != null)
                missionFiveButton.onClick.AddListener(() => SetHostMission(MissionId.Mission05_NucleoLaboratorio));
            if (normalDifficultyButton != null)
                normalDifficultyButton.onClick.AddListener(() => SetHostDifficulty(false));
            if (hardDifficultyButton != null)
                hardDifficultyButton.onClick.AddListener(() => SetHostDifficulty(true));
        }

        private void SelectClass(OperatorClass selection)
        {
            if (!RoomReady) return;
            LocalClass = selection;
            room.RPC_Select(selection, ClassProfile.Level(selection), ClassProfile.PlayerName);
        }

        public void SelectClassFromMenu(OperatorClass selection)
        {
            if (!RoomReady || room.Launching) return;
            LocalClass = selection;
            room.RPC_Select(selection, ClassProfile.Level(selection), ClassProfile.PlayerName);
        }

        public void SyncLocalProfile()
        {
            if (!RoomReady || room.Launching) return;
            if (room.Members.TryGet(runner.LocalPlayer, out var local))
            {
                LocalClass = local.Class;
                room.RPC_SetProfile(ClassProfile.PlayerName, ClassProfile.Level(local.Class));
            }
        }

        private void SetHostMission(MissionId mission)
        {
            if (RoomReady && runner.IsServer) room.SetMission(mission);
        }

        private void SetHostDifficulty(bool hard)
        {
            if (RoomReady && runner.IsServer) room.SetDifficulty(hard);
        }

        public async Task Open(MissionLaunch.Request launchRequest)
        {
            if (busy || runner != null) return;
            request = launchRequest;
            missionSynced = false;
            profileSynced = false;
            busy = true;
            notice = "Conectando…";
            heading.text = "SALA  /  " + request.Room;
            if (missionLabel != null)
                missionLabel.text = MissionCatalog.Get(request.Mission).LobbyHeader;
            gameObject.SetActive(true);
            try
            {
                runner = Instantiate(runnerPrefab);
                DontDestroyOnLoad(runner.gameObject);
                events = runner.GetComponent<NetworkEvents>();
                events.OnShutdown.AddListener(Disconnected);
                events.OnConnectRequest.AddListener(CheckJoin);

                var scene = new NetworkSceneInfo();
                scene.AddSceneRef(SceneRef.FromIndex(SceneManager.GetActiveScene().buildIndex));
                var result = await runner.StartGame(new StartGameArgs
                {
                    GameMode = request.Mode,
                    SessionName = request.Room,
                    PlayerCount = LobbyRoom.Capacity,
                    Scene = scene,
                    SceneManager = runner.GetComponent<NetworkSceneManagerDefault>(),
                    EnableClientSessionCreation = false,
                    IsVisible = false
                });
                if (!result.Ok)
                {
                    notice = ConnectionNotice(result.ShutdownReason);
                    ReleaseRunner();
                    return;
                }
                LobbyTravel.Runner = runner;
                notice = "Esperando a la sala…";
            }
            catch (Exception exception)
            {
                notice = "No se pudo conectar. Vuelve a intentarlo.";
                Debug.LogException(exception);
                ReleaseRunner();
            }
            finally { busy = false; }
        }

        public void ResumeFromMission(NetworkRunner activeRunner)
        {
            if (activeRunner == null || !activeRunner.IsRunning) return;
            runner = activeRunner;
            string roomCode = runner.SessionInfo.IsValid ? runner.SessionInfo.Name : "";
            request = new MissionLaunch.Request(
                runner.IsServer ? GameMode.Host : GameMode.Client,
                roomCode,
                LobbyTravel.Hard,
                0,
                ClassProfile.Selected,
                LobbyTravel.Mission);
            missionSynced = false;
            profileSynced = false;
            busy = false;
            notice = "Regresando a la sala…";
            heading.text = "SALA  /  " + roomCode;
            if (missionLabel != null)
                missionLabel.text = MissionCatalog.Get(request.Mission).LobbyHeader;
            events = runner.GetComponent<NetworkEvents>();
            if (events != null)
            {
                events.OnShutdown.RemoveListener(Disconnected);
                events.OnConnectRequest.RemoveListener(CheckJoin);
                events.OnShutdown.AddListener(Disconnected);
                events.OnConnectRequest.AddListener(CheckJoin);
            }
            LobbyTravel.Runner = runner;
            if (runner.IsServer && runner.SessionInfo.IsValid) runner.SessionInfo.IsOpen = true;
            gameObject.SetActive(true);
        }

        private bool RoomReady => !busy && runner != null && runner.IsRunning && room.Object != null && room.Object.IsValid;

        private static string ConnectionNotice(ShutdownReason reason) => reason switch
        {
            ShutdownReason.GameNotFound => "Sala no encontrada. Revisa el código.",
            ShutdownReason.GameClosed => "La misión ya comenzó. La sala está cerrada.",
            ShutdownReason.GameIsFull => "La sala está llena.",
            ShutdownReason.GameIdAlreadyExists => "Ya existe una sala con ese código.",
            _ => "No se pudo conectar (" + reason + ")."
        };

        private void Update()
        {
            bool connected = RoomReady;
            bool starting = connected && room.Launching;
            LobbyMember local = default;
            bool listed = connected && room.Members.TryGet(runner.LocalPlayer, out local);
            bool host = connected && runner.IsServer;
            if (host && !missionSynced && !starting)
            {
                room.SetMission(request.Mission);
                room.SetDifficulty(request.Hard);
                missionSynced = true;
            }
            if (listed && !profileSynced && !starting)
            {
                LocalClass = local.Class;
                room.RPC_SetProfile(ClassProfile.PlayerName, ClassProfile.Level(local.Class));
                profileSynced = true;
            }
            if (listed) LocalClass = local.Class;
            var displayMission = connected ? room.SelectedMission : request.Mission;
            bool displayHard = connected ? (bool)room.HardDifficulty : request.Hard;
            if (missionLabel != null)
            {
                missionLabel.text = MissionCatalog.Get(displayMission).LobbyHeader;
                int idx = (int)displayMission;
                if (missionArt != null && missionCovers != null && idx >= 0 && idx < missionCovers.Length && missionCovers[idx] != null)
                    missionArt.texture = missionCovers[idx];
            }
            UpdateHostControls(host && !starting, displayMission, displayHard);

            leave.interactable = !busy && !starting;
            if (openClassesButton != null) openClassesButton.interactable = listed && !starting;
            bool duplicateMine = listed && !room.CanSetReady(runner.LocalPlayer);
            bool anyDuplicates = connected && room.HasDuplicateClasses();
            ready.interactable = listed && !starting && (local.Ready || !duplicateMine);
            launch.gameObject.SetActive(request.Mode == GameMode.Host);
            launch.interactable = host && room.CanLaunch;
            ready.GetComponentInChildren<Text>().text = listed && local.Ready ? "Cancelar listo" : "Marcar listo";
            status.text = starting ? "Iniciando misión…" : !listed ? notice :
                duplicateMine ? "Rol repetido · elige una clase distinta antes de marcar listo." :
                anyDuplicates ? "Hay roles repetidos · cada jugador debe llevar una clase distinta." :
                host && room.CanLaunch ? "El equipo está listo." :
                listed && local.Ready ? "Esperando al equipo y al anfitrión." :
                host ? "Elige misión, dificultad, tu clase y marca listo." :
                "Elige tu clase y marca listo (el anfitrión elige misión y dificultad).";

            int seat = 0;
            if (connected)
                foreach (var member in room.Members)
                {
                    bool you = member.Key == runner.LocalPlayer;
                    string rawName = member.Value.Name.ToString();
                    string baseName = string.IsNullOrWhiteSpace(rawName) ? $"Jugador {member.Key.PlayerId}" : rawName;
                    var label = you ? baseName + " (Tú)" : baseName;
                    string lvlTag = member.Value.ClassLevel > 0 ? $" N{member.Value.ClassLevel}" : "";
                    seats[seat++].text = $"{label}   ·   {ClassNames[(int)member.Value.Class]}{lvlTag}   ·   " +
                        (member.Value.Ready ? "Listo" : "Preparando");
                }
            while (seat < seats.Length) seats[seat++].text = "Plaza libre";

            for (int index = 0; index < classes.Length; index++)
            {
                var selection = (OperatorClass)index;
                bool selected = listed && local.Class == selection;
                bool taken = listed && room.CountOf(selection, runner.LocalPlayer) > 0;
                int myLvl = ClassProfile.Level(selection);
                // Players can switch freely to swap roles, without numbering; duplicates block Ready and Launch.
                classes[index].interactable = listed && !selected && !starting;
                string suffix = selected
                    ? $"  ·  Tu clase{(myLvl > 0 ? $"  ·  N{myLvl}" : "")}"
                    : taken
                        ? "  ·  En uso"
                        : myLvl > 0 ? $"  ·  N{myLvl}" : "";
                classes[index].GetComponentInChildren<Text>().text = ClassNames[index] + suffix;
                StyleClassButton(classes[index], selected);
            }
        }

        private static void StyleClassButton(Button button, bool selected)
        {
            if (button == null) return;
            var colors = button.colors;
            colors.normalColor = selected ? ClassSelectedBg : ClassNormalBg;
            colors.disabledColor = selected ? ClassSelectedBg : new Color(0.145f, 0.169f, 0.184f, 0.55f);
            button.colors = colors;
        }

        private void UpdateHostControls(bool canEdit, MissionId currentMission, bool hard)
        {
            StyleSelector(missionOneButton, currentMission == MissionId.Mission01_AbrirPaso, canEdit);
            StyleSelector(missionTwoButton, currentMission == MissionId.Mission02_AvenidaCortada, canEdit);
            StyleSelector(missionThreeButton, currentMission == MissionId.Mission03_LineaSubterranea, canEdit);
            StyleSelector(missionFourButton, currentMission == MissionId.Mission04_ViaductoRoto, canEdit);
            StyleSelector(missionFiveButton, currentMission == MissionId.Mission05_NucleoLaboratorio, canEdit);
            StyleSelector(normalDifficultyButton, !hard, canEdit);
            StyleSelector(hardDifficultyButton, hard, canEdit);
            if (difficultyInfo != null)
            {
                string detail = hard
                    ? "DIFÍCIL: sin checkpoints; si todo el equipo cae, se reinicia desde el principio."
                    : "NORMAL: checkpoints por sector; si el equipo cae, reaparece en el último punto.";
                difficultyInfo.text = canEdit ? detail : detail + " (Elegido por el anfitrión)";
            }
        }

        private static void StyleSelector(Button button, bool selected, bool canEdit)
        {
            if (button == null) return;
            button.interactable = canEdit && !selected;
            var img = button.GetComponent<Image>();
            if (img != null) img.color = selected ? ActiveChoiceBg : InactiveChoiceBg;
            var txt = button.GetComponentInChildren<Text>(true);
            if (txt != null)
                txt.color = selected ? new Color(0.98f, 0.98f, 0.98f, 1f) : new Color(0.76f, 0.78f, 0.82f, 0.9f);
        }

        private void ToggleReady()
        {
            if (RoomReady && room.Members.TryGet(runner.LocalPlayer, out var local))
                room.RPC_SetReady(!local.Ready, ClassProfile.Level(local.Class), ClassProfile.PlayerName);
        }

        private void CheckJoin(NetworkRunner source, NetworkRunnerCallbackArgs.ConnectRequest join, byte[] token)
        {
            if (room.Object != null && room.Object.IsValid && room.Launching) join.Refuse();
            else join.Accept();
        }

        public async void Leave()
        {
            if (busy || (RoomReady && room.Launching)) return;
            busy = true;
            try
            {
                if (runner != null && runner.IsRunning) await runner.Shutdown();
            }
            finally
            {
                ReleaseRunner();
                busy = false;
                MissionLaunch.ReturningToPreparation = request;
                SceneManager.LoadScene("MainMenu");
            }
        }

        private void Disconnected(NetworkRunner source, ShutdownReason reason)
        {
            if (busy || source != runner) return;
            notice = "La sala se cerró (" + reason + ").";
            LobbyTravel.Clear();
            runner = null;
        }

        private void ReleaseRunner()
        {
            LobbyTravel.Clear();
            if (runner != null) Destroy(runner.gameObject);
            runner = null;
        }

        private void OnDestroy()
        {
            if (events == null) return;
            events.OnShutdown.RemoveListener(Disconnected);
            events.OnConnectRequest.RemoveListener(CheckJoin);
        }
    }
}
