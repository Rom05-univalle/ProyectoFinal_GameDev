using System;
using System.Threading.Tasks;
using Fusion;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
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

        private static readonly string[] ClassNames = { "Granadero", "Médico", "Fusilero", "Bombero" };
        private NetworkRunner runner;
        private NetworkEvents events;
        private MissionLaunch.Request request;
        private bool busy;
        private bool missionSynced;
        private string notice;
        public Button FirstAction => ready.interactable ? ready : leave;

        private void Awake()
        {
            for (int index = 0; index < classes.Length; index++)
            {
                var selection = (OperatorClass)index;
                classes[index].onClick.AddListener(() => room.RPC_Select(selection));
            }
            ready.onClick.AddListener(ToggleReady);
            launch.onClick.AddListener(() => room.Launch(request.Hard, request.InitialSlot));
            leave.onClick.AddListener(Leave);
        }

        public async Task Open(MissionLaunch.Request launchRequest)
        {
            if (busy || runner != null) return;
            request = launchRequest;
            missionSynced = false;
            busy = true;
            notice = "Conectando…";
            heading.text = "Sala  /  " + request.Room;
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
                missionSynced = true;
            }
            if (missionLabel != null)
            {
                var displayMission = connected ? room.SelectedMission : request.Mission;
                missionLabel.text = MissionCatalog.Get(displayMission).LobbyHeader;
                int idx = (int)displayMission;
                if (missionArt != null && missionCovers != null && idx >= 0 && idx < missionCovers.Length && missionCovers[idx] != null)
                    missionArt.texture = missionCovers[idx];
            }
            leave.interactable = !busy && !starting;
            ready.interactable = listed && !starting;
            launch.gameObject.SetActive(request.Mode == GameMode.Host);
            launch.interactable = host && room.CanLaunch;
            ready.GetComponentInChildren<Text>().text = listed && local.Ready ? "Cancelar listo" : "Marcar listo";
            status.text = starting ? "Iniciando misión…" : !listed ? notice :
                host && room.CanLaunch ? "El equipo está listo." :
                listed && local.Ready ? "Esperando al equipo y al anfitrión." :
                "Selecciona tu clase y marca listo.";

            int seat = 0;
            if (connected)
                foreach (var member in room.Members)
                {
                    bool you = member.Key == runner.LocalPlayer;
                    var label = you ? "Tú" : $"Jugador {member.Key.PlayerId}";
                    seats[seat++].text = $"{label}   ·   {ClassNames[(int)member.Value.Class]}   ·   " +
                        (member.Value.Ready ? "Listo" : "Preparando");
                }
            while (seat < seats.Length) seats[seat++].text = "Plaza libre";

            for (int index = 0; index < classes.Length; index++)
            {
                var selection = (OperatorClass)index;
                bool available = listed && room.Available(selection, runner.LocalPlayer);
                bool selected = listed && local.Class == selection;
                classes[index].interactable = available && !selected && !starting;
                classes[index].GetComponentInChildren<Text>().text = ClassNames[index] +
                    (selected ? "  ·  Tu clase" : listed && !available ? "  ·  Ocupada" : "");
            }
        }

        private void ToggleReady()
        {
            if (RoomReady && room.Members.TryGet(runner.LocalPlayer, out var local))
                room.RPC_SetReady(!local.Ready, Progression.ClassProfile.Level(local.Class));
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
                // A new session needs the scene's original Fusion object after shutdown.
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
