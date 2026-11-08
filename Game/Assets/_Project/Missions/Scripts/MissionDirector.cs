using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public enum MissionStage { Advance, Hold, Exit, Success, Failure }

    public sealed class MissionDirector : NetworkBehaviour
    {
        [SerializeField] private NetworkObject enemyPrefab;
        [SerializeField] private NetworkObject pickupPrefab;
        [SerializeField] private Transform[] enemySpawns;
        [SerializeField] private Transform weaponPoint;
        [SerializeField] private Transform[] medkitPoints;
        [SerializeField] private Transform mechanism;
        [SerializeField] private Transform destination;
        [SerializeField] private Transform checkpoint;
        [SerializeField] private Transform gate;
        [SerializeField] private float holdDuration = 45;
        [Networked] public MissionStage Stage { get; set; }
        [Networked] public TickTimer HoldTimer { get; set; }
        [Networked] private TickTimer WaveTimer { get; set; }
        [Networked] public NetworkBool CheckpointActive { get; set; }
        [Networked] public NetworkBool HardDifficulty { get; set; }
        private Vector3 closedGatePosition;
        private readonly List<NetworkObject> enemies = new List<NetworkObject>();
        private readonly Dictionary<PlayerRef, CheckpointSnapshot> snapshots = new Dictionary<PlayerRef, CheckpointSnapshot>();
        private readonly List<PickupSnapshot> checkpointPickups = new List<PickupSnapshot>();
        private int spawnIndex;
        private int waveCount;
        private int entranceEnemies;
        private TickTimer entranceDelay;
        public bool Finished => Stage == MissionStage.Success || Stage == MissionStage.Failure;
        public float Remaining => HoldTimer.RemainingTime(Runner) ?? 0;
        public Vector3 ObjectivePosition => Stage == MissionStage.Exit ? destination.position : mechanism.position;

        private struct CheckpointSnapshot
        {
            public LoadoutState Loadout;
            public float Health;
            public float Stamina;
            public int Medkits;
            public Vector3 Position;
            public Quaternion Rotation;
        }

        private struct PickupSnapshot
        {
            public Vector3 Position;
            public WeaponState Weapon;
            public bool Medkit;
        }

        public override void Spawned()
        {
            closedGatePosition = gate.position;
            if (!HasStateAuthority) return;
            var session = FindFirstObjectByType<Networking.GameSession>();
            HardDifficulty = session != null && session.HardDifficulty;
            Stage = MissionStage.Advance;
            SpawnSupplies();
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || Finished) return;
            int alive = 0;
            int present = 0;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                present++;
                var vitals = obj.GetComponent<PlayerVitals>();
                if (!vitals.Alive) continue;
                alive++;
                if (entranceEnemies == 0 && obj.transform.position.z >= 2.3f)
                {
                    SpawnEnemy(0);
                    entranceEnemies = 1;
                    entranceDelay = TickTimer.CreateFromSeconds(Runner, 1.4f);
                }
                if (!snapshots.ContainsKey(player) && obj.transform.position.z >= checkpoint.position.z)
                {
                    if (!CheckpointActive)
                    {
                        checkpointPickups.Clear();
                        foreach (var pickup in FindObjectsByType<WorldPickup>(FindObjectsSortMode.None))
                            if (pickup.Ready)
                                checkpointPickups.Add(new PickupSnapshot { Position = pickup.transform.position,
                                    Weapon = new WeaponState(pickup.Weapon, pickup.Magazine, pickup.Reserve), Medkit = pickup.IsMedkit });
                    }
                    snapshots[player] = new CheckpointSnapshot
                    {
                        Loadout = obj.GetComponent<PlayerCombat>().Loadout,
                        Health = vitals.Health, Medkits = vitals.Medkits,
                        Stamina = obj.GetComponent<Player.PlayerMotor>().Stamina,
                        Position = obj.transform.position, Rotation = obj.transform.rotation
                    };
                    CheckpointActive = true;
                }
                if (Stage == MissionStage.Exit && Vector3.Distance(obj.transform.position, destination.position) < 2.5f)
                {
                    Stage = MissionStage.Success;
                    StopEnemies();
                    return;
                }
            }
            if (present > 0 && alive == 0) { Stage = MissionStage.Failure; StopEnemies(); return; }
            if (entranceEnemies == 1 && entranceDelay.Expired(Runner))
            {
                SpawnEnemy(1);
                entranceEnemies = 2;
            }
            if (Stage != MissionStage.Hold) return;
            if (HoldTimer.Expired(Runner)) { Stage = MissionStage.Exit; return; }
            if (WaveTimer.ExpiredOrNotRunning(Runner))
            {
                enemies.RemoveAll(e => e == null || !e.IsValid);
                if (enemies.Count < 5 && waveCount < 12) { SpawnEnemy(2 + spawnIndex++ % (enemySpawns.Length - 2)); waveCount++; }
                WaveTimer = TickTimer.CreateFromSeconds(Runner, 4.5f);
            }
        }

        public void TryInteract(PlayerCombat player)
        {
            if (!HasStateAuthority || Finished) return;
            WorldPickup nearest = null;
            float distance = 2.3f;
            foreach (var pickup in FindObjectsByType<WorldPickup>(FindObjectsSortMode.None))
            {
                if (!pickup.Ready) continue;
                float candidate = Vector3.Distance(player.transform.position, pickup.transform.position);
                if (candidate < distance) { nearest = pickup; distance = candidate; }
            }
            if (nearest != null)
            {
                if (nearest.TryTake(player, out var dropped) && dropped.Id != WeaponId.Empty)
                    SpawnWeapon(player.transform.position + player.transform.right * 0.75f + Vector3.up * 0.3f, dropped);
                return;
            }
            if (Stage == MissionStage.Advance && Vector3.Distance(player.transform.position, mechanism.position) < 2.5f)
            {
                Stage = MissionStage.Hold;
                HoldTimer = TickTimer.CreateFromSeconds(Runner, holdDuration);
                WaveTimer = TickTimer.CreateFromSeconds(Runner, 1);
            }
        }

        private void SpawnSupplies()
        {
            SpawnWeapon(weaponPoint.position, new WeaponState(WeaponId.Rifle, 30, 90));
            foreach (var point in medkitPoints)
                Runner.Spawn(pickupPrefab, point.position, Quaternion.identity, null,
                    (r, obj) => obj.GetComponent<WorldPickup>().IsMedkit = true);
        }

        private void SpawnWeapon(Vector3 position, WeaponState weapon)
        {
            Runner.Spawn(pickupPrefab, position, Quaternion.identity, null, (r, obj) =>
            {
                var pickup = obj.GetComponent<WorldPickup>();
                pickup.Weapon = weapon.Id; pickup.Magazine = weapon.Magazine; pickup.Reserve = weapon.Reserve;
            });
        }

        private void SpawnEnemy(int index)
        {
            enemies.Add(Runner.Spawn(enemyPrefab, enemySpawns[index % enemySpawns.Length].position, Quaternion.identity));
        }

        private void StopEnemies()
        {
            foreach (var enemy in enemies)
            {
                if (enemy == null || !enemy.IsValid) continue;
                var agent = enemy.GetComponent<UnityEngine.AI.NavMeshAgent>();
                if (agent.enabled && agent.isOnNavMesh) agent.isStopped = true;
                agent.enabled = false;
            }
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority)]
        public void RPC_Retry(RpcInfo info = default)
        {
            if (!Finished) return;
            // The host owns the shared retry; clients keep a working return-to-menu action.
            if (info.Source != PlayerRef.None && info.Source != Runner.LocalPlayer) return;
            bool useCheckpoint = Stage == MissionStage.Failure && CheckpointActive && !HardDifficulty;
            foreach (var enemy in enemies) if (enemy != null && enemy.IsValid) Runner.Despawn(enemy);
            enemies.Clear();
            foreach (var pickup in FindObjectsByType<WorldPickup>(FindObjectsSortMode.None))
                if (pickup.Object != null && pickup.Object.IsValid) Runner.Despawn(pickup.Object);
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                bool resume = useCheckpoint && snapshots.ContainsKey(player);
                var state = resume ? snapshots[player] : new CheckpointSnapshot
                    { Loadout = LoadoutRules.CreateInitial(), Health = 100, Stamina = 100 };
                obj.GetComponent<Fusion.NetworkCharacterController>().Teleport(
                    resume ? state.Position + Vector3.up * 0.05f : new Vector3(0, 0.1f, -4),
                    resume ? state.Rotation : Quaternion.identity);
                obj.GetComponent<PlayerVitals>().Restore(state.Health, state.Medkits);
                obj.GetComponent<PlayerCombat>().RestoreLoadout(state.Loadout);
                obj.GetComponent<PlayerCombat>().ResetActions();
                obj.GetComponent<Player.PlayerMotor>().Stamina = state.Stamina;
            }
            Stage = MissionStage.Advance;
            HoldTimer = default; WaveTimer = default; waveCount = 0; spawnIndex = 0;
            entranceEnemies = useCheckpoint ? 2 : 0;
            entranceDelay = default;
            if (useCheckpoint)
            {
                foreach (var item in checkpointPickups)
                {
                    if (item.Medkit)
                        Runner.Spawn(pickupPrefab, item.Position, Quaternion.identity, null,
                            (r, obj) => obj.GetComponent<WorldPickup>().IsMedkit = true);
                    else SpawnWeapon(item.Position, item.Weapon);
                }
                SpawnEnemy(2); SpawnEnemy(3);
            }
            else
            {
                snapshots.Clear(); checkpointPickups.Clear(); CheckpointActive = false;
                SpawnSupplies();
            }
        }

        public override void Render()
        {
            float target = Stage == MissionStage.Exit || Stage == MissionStage.Success ? 4.2f : 0;
            gate.position = Vector3.MoveTowards(gate.position, closedGatePosition + Vector3.up * target, Time.deltaTime * 2);
        }
    }
}
