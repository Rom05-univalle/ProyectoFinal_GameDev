using System.Threading.Tasks;
using Fusion;
using LineaDeRuptura.Player;
using LineaDeRuptura.Progression;
using LineaDeRuptura.UI;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace LineaDeRuptura.Networking
{
    public sealed class GameSession : MonoBehaviour
    {
        [SerializeField] private NetworkRunner runnerPrefab;
        [SerializeField] private NetworkObject playerPrefab;
        [SerializeField] private LocalInputReader input;
        [SerializeField] private Transform spawnPoint;
        private NetworkRunner runner;
        private NetworkEvents events;
        private readonly System.Collections.Generic.Dictionary<PlayerRef, LobbyMember> members = new();
        private bool leaving;
        private bool destroying;
        private OperatorClass soloClass;
        private string observedReceipt;
        public int MissionReward { get; private set; }
        public int StartingMedkits { get; private set; }
        public bool Busy { get; private set; }
        public string Status { get; private set; } = "Elige una partida";
        public NetworkRunner Runner => runner;
        public bool HardDifficulty { get; set; }
        public int InitialSlot { get; set; }
        public PlayerMotor LocalPlayer => runner != null && runner.IsRunning &&
            runner.TryGetPlayerObject(runner.LocalPlayer, out var obj) && obj != null && obj.IsValid ? obj.GetComponent<PlayerMotor>() : null;

        private void Awake() => HardDifficulty = LobbyTravel.Hard;

        private async void Start()
        {
            if (LobbyTravel.Runner != null && LobbyTravel.Runner.IsRunning)
            {
                runner = LobbyTravel.Runner;
                HardDifficulty = LobbyTravel.Hard;
                InitialSlot = LobbyTravel.InitialSlot;
                foreach (var member in LobbyTravel.Members) members.Add(member.Key, member.Value);
                LobbyTravel.Clear();
                BindRunner();
                StartCoroutine(EnterFromLobby());
                return;
            }
            if ((MissionLaunch.Pending ?? MissionLaunch.FromCommandLine()) is { } request)
            {
                MissionLaunch.Pending = null;
                HardDifficulty = request.Hard;
                InitialSlot = request.InitialSlot;
                soloClass = request.Operator;
                StartingMedkits = request.Mode == GameMode.Single && soloClass == OperatorClass.Medic &&
                    ClassProfile.HasMedicalKit ? 1 : 0;
                await StartSession(request.Mode, request.Room);
                if (runner == null)
                {
                    MissionLaunch.Notice = Status;
                    SceneManager.LoadScene("MainMenu");
                }
                return;
            }
            SceneManager.LoadScene("MainMenu");
        }

        public void RecordSuccess(OperatorClass selection, bool hard, string receipt)
        {
            if (string.IsNullOrEmpty(receipt) || observedReceipt == receipt) return;
            observedReceipt = receipt;
            MissionReward = ClassProfile.AwardSuccess(selection, hard, receipt);
        }

        public async Task StartSession(GameMode mode, string room)
        {
            if (Busy || runner != null) return;
            Busy = true;
            Status = "Conectando...";
            try
            {
                runner = Instantiate(runnerPrefab);
                BindRunner();
                var scenes = new NetworkSceneInfo();
                scenes.AddSceneRef(SceneRef.FromIndex(SceneManager.GetActiveScene().buildIndex));
                var result = await runner.StartGame(new StartGameArgs
                {
                    GameMode = mode,
                    SessionName = string.IsNullOrWhiteSpace(room) ? "AbrirPaso" : room.Trim(),
                    PlayerCount = LobbyRoom.Capacity,
                    Scene = scenes,
                    SceneManager = runner.GetComponent<NetworkSceneManagerDefault>()
                });
                if (!result.Ok)
                {
                    Status = result.ShutdownReason == ShutdownReason.GameNotFound
                        ? "Sala no encontrada. Revisa el código e inténtalo de nuevo."
                        : "No se pudo iniciar la sesión (" + result.ShutdownReason + ").";
                    if (runner != null) Destroy(runner.gameObject);
                    runner = null;
                    return;
                }
                Status = mode == GameMode.Single ? "Partida individual" : "Sala " + room;
                input.Capture(true);
            }
            catch (System.Exception exception)
            {
                Status = "Error de sesión: " + exception.Message;
                if (runner != null) Destroy(runner.gameObject);
                runner = null;
                Debug.LogError(Status);
            }
            finally { Busy = false; }
        }

        private void BindRunner()
        {
            runner.ProvideInput = true;
            events = runner.GetComponent<NetworkEvents>();
            events.OnInput.AddListener(CollectInput);
            events.PlayerJoined.AddListener(PlayerJoined);
            events.PlayerLeft.AddListener(PlayerLeft);
            events.OnShutdown.AddListener(Shutdown);
        }

        private System.Collections.IEnumerator EnterFromLobby()
        {
            yield return null;
            while (runner != null && runner.IsRunning && runner.SceneManager.IsBusy) yield return null;
            if (runner == null || !runner.IsRunning) yield break;
            if (runner.IsServer)
                foreach (var player in runner.ActivePlayers) PlayerJoined(runner, player);
            Status = "Sala " + runner.SessionInfo.Name;
            input.Capture(true);
        }

        public async Task Leave()
        {
            if (Busy) return;
            Busy = true;
            leaving = true;
            input.Capture(false);
            if (runner != null) await runner.Shutdown();
            runner = null;
            Busy = false;
            Status = "Sesión cerrada";
            SceneManager.LoadScene("MainMenu");
        }

        private void CollectInput(NetworkRunner source, NetworkInput networkInput) => networkInput.Set(input.Read());

        private void PlayerJoined(NetworkRunner source, PlayerRef player)
        {
            if (!source.IsServer || source.TryGetPlayerObject(player, out _)) return;
            bool hasClass = members.TryGetValue(player, out var member);
            var selection = source.GameMode == GameMode.Single ? soloClass : member.Class;
            int offset = hasClass ? (int)selection : player.RawEncoded % LobbyRoom.Capacity;
            if (offset >= 2) offset = 1 - offset;
            var position = spawnPoint.position + Vector3.right * (offset * 1.2f);
            var obj = source.Spawn(playerPrefab, position, Quaternion.identity, player, (_, spawned) =>
            {
                spawned.GetComponent<PlayerMotor>().Operator = selection;
                if (StartingMedkits > 0) spawned.GetComponent<Combat.PlayerVitals>().Medkits = StartingMedkits;
            });
            int grenadierLevel = hasClass ? member.GrenadierLevel :
                player == source.LocalPlayer ? ClassProfile.GrenadierLevel : 0;
            obj.GetComponent<Combat.GrenadeAbility>().Initialize(grenadierLevel);
            source.SetPlayerObject(player, obj);
            if (player == source.LocalPlayer && selection != OperatorClass.Scout)
                obj.GetComponent<Combat.PlayerCombat>().EquippedSlot = InitialSlot;
        }

        private void PlayerLeft(NetworkRunner source, PlayerRef player)
        {
            if (source.IsServer && source.TryGetPlayerObject(player, out var obj)) source.Despawn(obj);
        }

        private void Shutdown(NetworkRunner source, ShutdownReason reason)
        {
            input.Capture(false);
            if (!Busy) Status = "Sesión finalizada: " + reason;
            if (runner == source) runner = null;
            if (!Busy && !leaving && !destroying && Application.isPlaying) StartCoroutine(ReloadAfterShutdown());
        }

        private System.Collections.IEnumerator ReloadAfterShutdown()
        {
            yield return null;
            MissionLaunch.Notice = Status;
            SceneManager.LoadScene("MainMenu");
        }

        private void OnDestroy()
        {
            destroying = true;
            if (events == null) return;
            events.OnInput.RemoveListener(CollectInput);
            events.PlayerJoined.RemoveListener(PlayerJoined);
            events.PlayerLeft.RemoveListener(PlayerLeft);
            events.OnShutdown.RemoveListener(Shutdown);
        }
    }
}
