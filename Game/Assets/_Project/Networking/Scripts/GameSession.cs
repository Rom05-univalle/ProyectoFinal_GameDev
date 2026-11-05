using System.Threading.Tasks;
using Fusion;
using LineaDeRuptura.Player;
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
        private bool leaving;
        private bool destroying;
        public bool Busy { get; private set; }
        public string Status { get; private set; } = "Elige una partida";
        public NetworkRunner Runner => runner;
        public bool HardDifficulty { get; set; }
        public int InitialSlot { get; set; }
        public PlayerMotor LocalPlayer => runner != null && runner.IsRunning &&
            runner.TryGetPlayerObject(runner.LocalPlayer, out var obj) && obj != null && obj.IsValid ? obj.GetComponent<PlayerMotor>() : null;

        private async void Start()
        {
            string mode = null;
            string room = "AbrirPaso";
            foreach (var argument in System.Environment.GetCommandLineArgs())
            {
                if (argument.StartsWith("--mvp-mode=")) mode = argument.Substring(11);
                if (argument.StartsWith("--mvp-room=")) room = argument.Substring(11);
            }
            if (mode == "solo") await StartSession(GameMode.Single, room);
            else if (mode == "host") await StartSession(GameMode.Host, room);
            else if (mode == "client") await StartSession(GameMode.Client, room);
        }

        public async Task StartSession(GameMode mode, string room)
        {
            if (Busy || runner != null) return;
            Busy = true;
            Status = "Conectando...";
            try
            {
                runner = Instantiate(runnerPrefab);
                runner.ProvideInput = true;
                var events = runner.GetComponent<NetworkEvents>();
                events.OnInput.AddListener(CollectInput);
                events.PlayerJoined.AddListener(PlayerJoined);
                events.PlayerLeft.AddListener(PlayerLeft);
                events.OnShutdown.AddListener(Shutdown);
                var scenes = new NetworkSceneInfo();
                scenes.AddSceneRef(SceneRef.FromIndex(SceneManager.GetActiveScene().buildIndex));
                var result = await runner.StartGame(new StartGameArgs
                {
                    GameMode = mode,
                    SessionName = string.IsNullOrWhiteSpace(room) ? "AbrirPaso" : room.Trim(),
                    PlayerCount = 2,
                    Scene = scenes,
                    SceneManager = runner.GetComponent<NetworkSceneManagerDefault>()
                });
                if (!result.Ok)
                {
                    Status = "No se pudo iniciar: " + result.ShutdownReason;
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
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        private void CollectInput(NetworkRunner source, NetworkInput networkInput) => networkInput.Set(input.Read());

        private void PlayerJoined(NetworkRunner source, PlayerRef player)
        {
            if (!source.IsServer) return;
            var position = spawnPoint.position + Vector3.right * ((player.RawEncoded % 2) * 1.2f);
            var obj = source.Spawn(playerPrefab, position, Quaternion.identity, player);
            source.SetPlayerObject(player, obj);
            if (player == source.LocalPlayer) obj.GetComponent<Combat.PlayerCombat>().EquippedSlot = InitialSlot;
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
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        private void OnDestroy() => destroying = true;
    }
}
