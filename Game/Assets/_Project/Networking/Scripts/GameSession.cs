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
        private readonly System.Collections.Generic.Dictionary<PlayerRef, PlayerCarryover> carryover = new();
        private int spawnedCount;
        private bool leaving;
        private bool destroying;
        private OperatorClass soloClass;
        private string observedReceipt;
        public int MissionReward { get; private set; }
        public int ResultBalance { get; private set; }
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
            var carryRunner = LobbyTravel.Runner != null && LobbyTravel.Runner.IsRunning
                ? LobbyTravel.Runner
                : FindAnyObjectByType<NetworkRunner>();
            if (carryRunner != null && carryRunner.IsRunning)
            {
                runner = carryRunner;
                HardDifficulty = LobbyTravel.Hard;
                InitialSlot = LobbyTravel.InitialSlot;
                soloClass = ClassProfile.Selected;
                foreach (var member in LobbyTravel.Members) members[member.Key] = member.Value;
                foreach (var carry in LobbyTravel.Carryover) carryover[carry.Key] = carry.Value;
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

        public void RecordResult(OperatorClass selection, int points, string receipt)
        {
            if (string.IsNullOrEmpty(receipt) || observedReceipt == receipt) return;
            observedReceipt = receipt;
            MissionReward = ClassProfile.AwardResult(selection, points, receipt);
            ResultBalance = ClassProfile.Credits(selection);
        }

        public async Task StartSession(GameMode mode, string room)
        {
            if (Busy || runner != null) return;
            Busy = true;
            Status = "Conectando...";
            try
            {
                runner = Instantiate(runnerPrefab);
                DontDestroyOnLoad(runner.gameObject);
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
                if (spawnPoint != null) input.SetInitialLook(spawnPoint.eulerAngles.y, 6f);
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
            if (spawnPoint != null) input.SetInitialLook(spawnPoint.eulerAngles.y, 6f);
            input.Capture(true);
        }

        public async Task Leave()
        {
            if (Busy) return;
            Busy = true;
            leaving = true;
            input.Capture(false);
            if (runner != null)
            {
                var oldObj = runner.gameObject;
                await runner.Shutdown();
                if (oldObj != null) Destroy(oldObj);
            }
            runner = null;
            LobbyTravel.Clear();
            Busy = false;
            Status = "Sesión cerrada";
            SceneManager.LoadScene("MainMenu");
        }

        private void CollectInput(NetworkRunner source, NetworkInput networkInput) => networkInput.Set(input.Read());

        private void PlayerJoined(NetworkRunner source, PlayerRef player)
        {
            if (!source.IsServer || source.TryGetPlayerObject(player, out _)) return;
            bool hasClass = members.TryGetValue(player, out var member);
            var selection = source.GameMode == GameMode.Single ? (hasClass ? member.Class : soloClass) : member.Class;
            // Use sequential join slot instead of OperatorClass so duplicate classes never spawn overlapping.
            int slot = spawnedCount++;
            int lateral = slot == 0 ? 0 : (slot % 2 == 1 ? 1 : -1) * ((slot + 1) / 2);
            var candidate = spawnPoint.position + spawnPoint.right * (lateral * 1.15f);
            var position = UnityEngine.AI.NavMesh.SamplePosition(candidate, out var navHit, 1.8f, UnityEngine.AI.NavMesh.AllAreas)
                ? navHit.position : candidate;
            int level = hasClass ? member.ClassLevel : player == source.LocalPlayer ? ClassProfile.Level(selection) : 0;
            string displayName = hasClass && !string.IsNullOrWhiteSpace(member.Name.ToString())
                ? member.Name.ToString()
                : player == source.LocalPlayer ? ClassProfile.PlayerName : $"Jugador {player.PlayerId}";
            int defaultMedkits = selection == OperatorClass.Medic && level > 0 ? 1 : 0;
            var obj = source.Spawn(playerPrefab, position, spawnPoint.rotation, player, (_, spawned) =>
            {
                var pm = spawned.GetComponent<PlayerMotor>();
                pm.Operator = selection;
                pm.ClassLevel = level;
                pm.DisplayName = ClassProfile.SanitizeName(displayName);
                var vitals = spawned.GetComponent<Combat.PlayerVitals>();
                vitals.Medkits = defaultMedkits;
                vitals.MissionStartMedkits = defaultMedkits;
            });
            var grenades = obj.GetComponent<Combat.GrenadeAbility>();
            grenades.Initialize(level);
            source.SetPlayerObject(player, obj);
            if (carryover.TryGetValue(player, out var carried) && carried.HasWeapons)
            {
                // Preserve weapons, ammo and health across chained missions while resetting per-mission class abilities
                // (Grenadier starting grenades, Technician field ammo crates, Medic starting medkit floor).
                var combat = obj.GetComponent<Combat.PlayerCombat>();
                combat.ApplyMissionCarryover(carried.Loadout, combat.InitialCrates);
                var vitals = obj.GetComponent<Combat.PlayerVitals>();
                float carriedHp = carried.Health > 0f ? Mathf.Clamp(carried.Health, 1f, 100f) : 100f;
                vitals.Health = carriedHp;
                vitals.MissionStartHealth = carriedHp;
                int refreshedMedkits = Mathf.Max(carried.Medkits, defaultMedkits);
                vitals.Medkits = refreshedMedkits;
                vitals.MissionStartMedkits = refreshedMedkits;
            }
            else if (player == source.LocalPlayer && selection != OperatorClass.Scout)
            {
                obj.GetComponent<Combat.PlayerCombat>().EquippedSlot = InitialSlot;
            }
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
