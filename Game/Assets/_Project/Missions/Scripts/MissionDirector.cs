using System.Collections.Generic;
using Fusion;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using UnityEngine;
using UnityEngine.AI;

namespace LineaDeRuptura.Missions
{
    public enum MissionStage
    {
        Advance, Hold, Exit, Success, Failure, PowerA, PowerB, PumpHold, Yard, ExtractionHold, Evacuate, SealExit
    }

    public sealed class MissionDirector : NetworkBehaviour
    {
        [SerializeField] private MissionId missionId = MissionId.Mission01_AbrirPaso;
        [SerializeField] private NetworkObject enemyPrefab;
        [SerializeField] private NetworkObject pickupPrefab;
        [SerializeField] private Transform[] enemySpawns;
        [SerializeField] private Transform weaponPoint;
        [SerializeField] private Transform batPoint;
        [SerializeField] private Transform[] ammoStations;
        [SerializeField] private Transform[] reserveWeaponPoints;
        [SerializeField] private Transform[] medkitPoints;
        [SerializeField] private Transform mechanism;
        [SerializeField] private Transform destination;
        [SerializeField] private Transform checkpoint;
        [SerializeField] private Transform gate;
        [SerializeField] private Transform pumpA;
        [SerializeField] private Transform pumpB;
        [SerializeField] private Transform yardGate;
        [SerializeField] private Transform extractionPanel;
        [SerializeField] private Transform extractionGate;
        [SerializeField] private Transform evacuationPoint;
        [SerializeField] private Transform accessTrigger;
        [SerializeField] private Transform yardCheckpoint;
        [SerializeField] private Transform retrySpawnPoint;
        [SerializeField] private GateHardware accessHardware;
        [SerializeField] private GateHardware yardHardware;
        [SerializeField] private GateHardware extractionHardware;
        [SerializeField] private Transform[] gallerySpawns;
        [SerializeField] private Transform[] yardSpawns;
        [SerializeField] private Transform[] evacuationSpawns;
        [SerializeField] private float holdDuration = 45;
        [SerializeField] private float pumpHoldDuration = 105;
        [SerializeField] private float extractionHoldDuration = 85;
        [SerializeField] private float defensePrepSeconds = 2;
        [Networked] public MissionStage Stage { get; set; }
        [Networked] public TickTimer HoldTimer { get; set; }
        [Networked] private TickTimer WaveTimer { get; set; }
        [Networked] private TickTimer SealSettledTimer { get; set; }
        [Networked] public NetworkBool CheckpointActive { get; set; }
        [Networked] public int CheckpointSerial { get; private set; }
        [Networked] public NetworkBool HardDifficulty { get; set; }
        [Networked] public NetworkString<_32> RewardReceipt { get; private set; }
        private Vector3 closedGatePosition;
        private Vector3 closedYardGatePosition;
        private Vector3 closedExtractionGatePosition;
        private Vector3 extractionForward = Vector3.forward;
        private MissionStage checkpointStage;
        private readonly List<NetworkObject> enemies = new List<NetworkObject>();
        private readonly Dictionary<PlayerRef, CheckpointSnapshot> snapshots = new Dictionary<PlayerRef, CheckpointSnapshot>();
        private readonly List<PickupSnapshot> checkpointPickups = new List<PickupSnapshot>();
        private NavMeshPath spawnPath;
        private int spawnIndex;
        private bool reachedAccess;
        public MissionId MissionId => missionId;
        [Networked] public int FailurePoints { get; private set; }
        public int StagePoints => Stage switch
        {
            MissionStage.Advance => 10, MissionStage.Hold => 25, MissionStage.Exit => 45,
            MissionStage.PowerA => 60, MissionStage.PowerB => 75, MissionStage.PumpHold => 90,
            MissionStage.Yard => 110, MissionStage.ExtractionHold => 130,
            MissionStage.Evacuate or MissionStage.SealExit => 150, _ => FailurePoints
        };
        public bool Finished => Stage == MissionStage.Success || Stage == MissionStage.Failure;
        public float Remaining => HoldTimer.RemainingTime(Runner) ?? 0;
        public Vector3 ObjectivePosition => Stage switch
        {
            MissionStage.Exit => destination.position,
            MissionStage.PowerA => pumpA.position,
            MissionStage.PowerB or MissionStage.PumpHold => pumpB.position,
            MissionStage.Yard or MissionStage.ExtractionHold => extractionPanel.position,
            MissionStage.Evacuate or MissionStage.SealExit => evacuationPoint.position,
            _ => mechanism.position
        };
        public string InteractionLabel => MissionCatalog.InteractionLabel(missionId, Stage);

        public Vector3 WaypointPosition => Stage switch
        {
            MissionStage.Hold => closedGatePosition + Vector3.up * 0.35f,
            MissionStage.PumpHold => closedYardGatePosition + Vector3.up * 1.8f,
            MissionStage.ExtractionHold => closedExtractionGatePosition + Vector3.up * 1.8f,
            _ => ObjectivePosition
        };

        private struct CheckpointSnapshot
        {
            public LoadoutState Loadout;
            public float Health;
            public float Stamina;
            public int Medkits;
            public int FieldCrates;
            public int Grenades;
            public float GrenadeReplenish;
            public Vector3 Position;
            public Quaternion Rotation;
        }

        private struct PickupSnapshot
        {
            public Vector3 Position;
            public WeaponState Weapon;
            public bool Medkit;
            public AmmoSupply Ammo;
            public int Uses;
        }

        public override void Spawned()
        {
            closedGatePosition = gate.position;
            closedYardGatePosition = yardGate.position;
            closedExtractionGatePosition = extractionGate.position;
            var exitDir = evacuationPoint.position - closedExtractionGatePosition;
            exitDir.y = 0f;
            extractionForward = exitDir.sqrMagnitude > 0.01f ? exitDir.normalized : Vector3.forward;
            if (!HasStateAuthority) return;
            spawnPath = new NavMeshPath();
            var session = FindAnyObjectByType<Networking.GameSession>();
            HardDifficulty = session != null && session.HardDifficulty;
            Stage = MissionStage.Advance;
            RewardReceipt = System.Guid.NewGuid().ToString("N");
            SpawnSupplies();
        }

        private static bool CrossedPlane(Vector3 position, Transform plane)
        {
            var forward = plane.forward;
            forward.y = 0f;
            if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
            else forward.Normalize();
            return Vector3.Dot(position - plane.position, forward) >= 0f;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || Finished) return;
            int alive = 0;
            int present = 0;
            int acrossExit = 0;
            bool atEvacuationPoint = false;
            float lowestHealth = 100;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                present++;
                var vitals = obj.GetComponent<PlayerVitals>();
                if (!vitals.Alive) continue;
                alive++;
                lowestHealth = Mathf.Min(lowestHealth, vitals.Health);
                if (Stage == MissionStage.Advance && (accessTrigger != null
                        ? CrossedPlane(obj.transform.position, accessTrigger)
                        : obj.transform.position.z >= 2.3f))
                    reachedAccess = true;
                if (!snapshots.ContainsKey(player) && checkpoint != null && CrossedPlane(obj.transform.position, checkpoint))
                {
                    if (!CheckpointActive) SaveWorldCheckpoint(MissionStage.Advance);
                    SavePlayerCheckpoint(player, obj);
                }
                if (Stage == MissionStage.Exit && Vector3.Distance(obj.transform.position, destination.position) < 2.5f)
                {
                    BeginStage(MissionStage.PowerA);
                    SaveTeamCheckpoint(MissionStage.PowerA);
                }
                if (Stage == MissionStage.Yard && checkpointStage != MissionStage.Yard &&
                    (yardCheckpoint != null ? CrossedPlane(obj.transform.position, yardCheckpoint) : obj.transform.position.z >= 89))
                    SaveTeamCheckpoint(MissionStage.Yard);
                if (Stage is MissionStage.Evacuate or MissionStage.SealExit)
                {
                    if (Vector3.Dot(obj.transform.position - closedExtractionGatePosition, extractionForward) > 2.5f) acrossExit++;
                    atEvacuationPoint |= (obj.transform.position - evacuationPoint.position).sqrMagnitude < 6.25f;
                }
            }
            if (present > 0 && alive == 0) { FailurePoints = StagePoints; Stage = MissionStage.Failure; StopEnemies(); return; }
            if (Stage == MissionStage.SealExit)
            {
                if (acrossExit < alive) BeginStage(MissionStage.Evacuate);
                else if (extractionGate.position.y > closedExtractionGatePosition.y + 0.05f || HostileInsideExit())
                    SealSettledTimer = default;
                else if (!SealSettledTimer.IsRunning)
                    SealSettledTimer = TickTimer.CreateFromSeconds(Runner, 0.5f);
                else if (alive > 0 && atEvacuationPoint && SealSettledTimer.Expired(Runner))
                    BeginStage(MissionStage.Success);
                return;
            }
            if (Stage == MissionStage.Evacuate && alive > 0 && acrossExit == alive && atEvacuationPoint)
            {
                BeginStage(MissionStage.SealExit);
                return;
            }
            if (HoldTimer.IsRunning && HoldTimer.Expired(Runner))
            {
                BeginStage(Stage == MissionStage.Hold ? MissionStage.Exit :
                    Stage == MissionStage.PumpHold ? MissionStage.Yard : MissionStage.Evacuate);
            }
            if (alive > 0 && (Stage != MissionStage.Advance || reachedAccess) &&
                WaveTimer.ExpiredOrNotRunning(Runner))
                SpawnWave(lowestHealth, alive < present);
        }

        private bool HostileInsideExit()
        {
            foreach (var enemy in enemies)
            {
                if (enemy == null || !enemy.IsValid ||
                    Vector3.Dot(enemy.transform.position - closedExtractionGatePosition, extractionForward) < 0f)
                    continue;
                if (enemy.GetComponent<EnemyAgent>().Alive) return true;
            }
            return false;
        }

        private void SpawnWave(float lowestHealth, bool teammateDown)
        {
            enemies.RemoveAll(e => e == null || !e.IsValid);
            bool defending = HoldTimer.IsRunning;
            bool struggling = teammateDown || lowestHealth <= 35;
            bool comfortable = !struggling && lowestHealth >= 75;
            int capacity = defending ? (struggling ? 5 : comfortable ? 10 : 8) : (struggling ? 2 : comfortable ? 4 : 3);
            int groupSize = defending ? (struggling ? 2 : 3) : (comfortable ? 2 : 1);
            float interval = defending ? (struggling ? 7 : comfortable ? 4 : 5) : (struggling ? 12 : comfortable ? 7 : 9);
            int spawned = 0;
            while (spawned < groupSize && enemies.Count < capacity && TrySpawnForStage()) spawned++;
            WaveTimer = TickTimer.CreateFromSeconds(Runner,
                spawned == 0 && enemies.Count < capacity ? 1.5f : interval);
        }

        private bool TrySpawnForStage()
        {
            return Stage switch
            {
                MissionStage.Advance or MissionStage.Hold => TrySpawnEnemy(enemySpawns),
                MissionStage.Exit or MissionStage.PowerA => TrySpawnEnemy(gallerySpawns) || TrySpawnEnemy(enemySpawns),
                MissionStage.PowerB or MissionStage.PumpHold => TrySpawnEnemy(gallerySpawns),
                MissionStage.Yard => TrySpawnEnemy(yardSpawns) || TrySpawnEnemy(gallerySpawns),
                MissionStage.ExtractionHold => TrySpawnEnemy(yardSpawns),
                MissionStage.Evacuate => TrySpawnEnemy(evacuationSpawns) || TrySpawnEnemy(yardSpawns),
                _ => false
            };
        }

        private void BeginStage(MissionStage stage, float defenseSeconds = 0)
        {
            Stage = stage;
            SealSettledTimer = default;
            HoldTimer = defenseSeconds > 0 ? TickTimer.CreateFromSeconds(Runner, defenseSeconds) : default;
            WaveTimer = TickTimer.CreateFromSeconds(Runner, defenseSeconds > 0 ? Mathf.Max(0.5f, defensePrepSeconds) : 2f);
        }

        internal void ApplyGrenadeBlast(Vector3 position, float radius, bool interrupts)
        {
            foreach (var obj in enemies)
            {
                if (obj == null || !obj.IsValid) continue;
                var enemy = obj.GetComponent<EnemyAgent>();
                if (!enemy.Alive) continue;
                var center = enemy.transform.position + Vector3.up * 0.9f;
                var offset = center - position;
                float distance = offset.magnitude;
                if (distance > radius || Physics.Linecast(position, center, GrenadeProjectile.WorldMask,
                        QueryTriggerInteraction.Ignore)) continue;
                var direction = new Vector3(offset.x, 0, offset.z).normalized;
                enemy.TakeDamage(Mathf.Lerp(120f, 24f, distance / radius), direction,
                    interrupts ? 1.15f : 0f, interrupts ? 0.45f : 0f);
            }
        }

        private void SaveWorldCheckpoint(MissionStage stage)
        {
            checkpointStage = stage;
            CheckpointActive = true;
            CheckpointSerial++;
            checkpointPickups.Clear();
            foreach (var pickup in FindObjectsByType<WorldPickup>())
                if (pickup.Ready)
                    checkpointPickups.Add(new PickupSnapshot { Position = pickup.transform.position,
                        Weapon = new WeaponState(pickup.Weapon, pickup.Magazine, pickup.Reserve),
                        Medkit = pickup.IsMedkit, Ammo = pickup.Ammo, Uses = pickup.Uses });
        }

        private void SaveTeamCheckpoint(MissionStage stage)
        {
            snapshots.Clear();
            SaveWorldCheckpoint(stage);
            foreach (var player in Runner.ActivePlayers)
                if (Runner.TryGetPlayerObject(player, out var obj) && obj.GetComponent<PlayerVitals>().Alive)
                    SavePlayerCheckpoint(player, obj);
        }

        private void SavePlayerCheckpoint(PlayerRef player, NetworkObject obj)
        {
            var vitals = obj.GetComponent<PlayerVitals>();
            var grenade = obj.GetComponent<GrenadeAbility>();
            snapshots[player] = new CheckpointSnapshot
            {
                Loadout = obj.GetComponent<PlayerCombat>().Loadout,
                Health = vitals.Health, Medkits = vitals.Medkits,
                FieldCrates = obj.GetComponent<PlayerCombat>().FieldCrates,
                Grenades = grenade.Charges, GrenadeReplenish = grenade.ReplenishRemaining,
                Stamina = obj.GetComponent<Player.PlayerMotor>().Stamina,
                Position = obj.transform.position, Rotation = obj.transform.rotation
            };
        }

        public InteractionResult TryInteract(PlayerCombat player)
        {
            if (!HasStateAuthority || Finished) return InteractionResult.None;
            // Supplies near a panel must never block its interaction when inventory is full.
            if (InteractionLabel != null && Vector3.Distance(player.transform.position, ObjectivePosition) < 2.5f)
            {
                switch (Stage)
                {
                    case MissionStage.Advance: BeginStage(MissionStage.Hold, holdDuration); break;
                    case MissionStage.PowerA: BeginStage(MissionStage.PowerB); break;
                    case MissionStage.PowerB: BeginStage(MissionStage.PumpHold, pumpHoldDuration); break;
                    case MissionStage.Yard: BeginStage(MissionStage.ExtractionHold, extractionHoldDuration); break;
                }
                return InteractionResult.Panel;
            }
            var nearest = FindNearbyPickup(player.transform.position);
            if (nearest == null) return InteractionResult.None;
            var result = nearest.Ammo == AmmoSupply.None ? InteractionResult.Pickup : InteractionResult.Supply;
            if (!nearest.TryTake(player, out var dropped)) return InteractionResult.None;
            if (dropped.Id != WeaponId.Empty)
            {
                var position = player.transform.position + player.transform.right * 0.7f;
                if (Physics.Linecast(player.transform.position + Vector3.up * 0.6f,
                    position + Vector3.up * 0.6f, 1, QueryTriggerInteraction.Ignore))
                    position = player.transform.position;
                if (TrySupplyGround(position, out var ground)) position = ground + Vector3.up * 0.04f;
                SpawnWeapon(position, dropped);
            }
            return result;
        }

        public static WorldPickup FindNearbyPickup(Vector3 position)
        {
            WorldPickup nearest = null;
            WorldPickup exhausted = null;
            float distance = 2.3f * 2.3f;
            foreach (var pickup in FindObjectsByType<WorldPickup>())
            {
                if (!pickup.Ready) continue;
                float candidate = (position - pickup.transform.position).sqrMagnitude;
                if (candidate >= distance) continue;
                if (pickup.Ammo != AmmoSupply.None && pickup.Uses <= 0) { exhausted = pickup; continue; }
                nearest = pickup;
                distance = candidate;
            }
            return nearest != null ? nearest : exhausted;
        }

        public bool TryDeployAmmo(PlayerCombat player, float yaw)
        {
            if (!HasStateAuthority || Finished) return false;
            var origin = player.transform.position;
            var position = origin + Quaternion.Euler(0, yaw, 0) * Vector3.forward * 1.3f;
            if (!TrySupplyGround(position, out var ground) || Mathf.Abs(ground.y - origin.y) > 0.45f ||
                Physics.CheckBox(ground + Vector3.up * 0.15f, new Vector3(0.28f, 0.11f, 0.26f),
                    Quaternion.identity, 1, QueryTriggerInteraction.Ignore) ||
                Physics.Linecast(origin + Vector3.up * 0.65f, ground + Vector3.up * 0.3f, 1, QueryTriggerInteraction.Ignore))
                return false;
            SpawnAmmo(ground + Vector3.up * 0.015f, AmmoSupply.Field, 2);
            return true;
        }

        private static bool TrySupplyGround(Vector3 position, out Vector3 ground)
        {
            ground = default;
            if (!Physics.Raycast(position + Vector3.up * 0.5f, Vector3.down, out var hit, 1.4f,
                1, QueryTriggerInteraction.Ignore) || hit.normal.y < 0.78f) return false;
            ground = hit.point;
            return true;
        }

        private void SpawnAmmo(Vector3 position, AmmoSupply kind, int uses)
        {
            Runner.Spawn(pickupPrefab, position, Quaternion.identity, null, (r, obj) =>
            {
                var pickup = obj.GetComponent<WorldPickup>();
                pickup.Ammo = kind;
                pickup.Uses = uses;
            });
        }

        private void SpawnSupplies()
        {
            if (weaponPoint != null) SpawnWeapon(weaponPoint.position, new WeaponState(WeaponId.Rifle, 30, 90));
            if (batPoint != null) SpawnWeapon(batPoint.position, new WeaponState(WeaponId.Bat, 0, 0));
            if (ammoStations != null)
                foreach (var point in ammoStations)
                    if (point != null) SpawnAmmo(point.position, AmmoSupply.Station, 4);
            if (reserveWeaponPoints != null)
                foreach (var point in reserveWeaponPoints)
                    if (point != null) SpawnWeapon(point.position, new WeaponState(WeaponId.Rifle, 30, 120));
            if (medkitPoints != null)
                foreach (var point in medkitPoints)
                    if (point != null)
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

        private bool TrySpawnEnemy(Transform[] points)
        {
            int count = points?.Length ?? 0;
            for (int offset = 0; offset < count; offset++)
            {
                int index = (spawnIndex + offset) % count;
                var point = points[index];
                if (!NavMesh.SamplePosition(point.position, out var hit, 1.1f, NavMesh.AllAreas) ||
                    !HiddenFromPlayers(hit.position)) continue;
                if (enemies.Exists(e => e != null && e.IsValid && (e.transform.position - hit.position).sqrMagnitude < 4)) continue;
                if (!CanReachTeam(hit.position)) continue;
                enemies.Add(Runner.Spawn(enemyPrefab, hit.position, point.rotation));
                spawnIndex = index + 1;
                return true;
            }
            return false;
        }

        private bool CanReachTeam(Vector3 position)
        {
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                if ((obj.transform.position - position).sqrMagnitude > 36 * 36 ||
                    !NavMesh.SamplePosition(obj.transform.position, out var target, 2, NavMesh.AllAreas)) continue;
                if (NavMesh.CalculatePath(position, target.position, NavMesh.AllAreas, spawnPath) &&
                    spawnPath.status == NavMeshPathStatus.PathComplete) return true;
            }
            return false;
        }

        private bool HiddenFromPlayers(Vector3 position)
        {
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                var motor = obj.GetComponent<Player.PlayerMotor>();
                var eye = obj.transform.position + Vector3.up * (motor.Crouching ? 0.9f : 1.55f);
                var toward = position + Vector3.up - eye;
                if (toward.sqrMagnitude < 81) return false;
                var look = Quaternion.Euler(motor.ViewPitch, motor.ViewYaw, 0) * Vector3.forward;
                if (Vector3.Dot(look, toward.normalized) > 0.38f &&
                    !Physics.Linecast(eye, position + Vector3.up * 1.55f, 1, QueryTriggerInteraction.Ignore))
                    return false;
            }
            return true;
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
            RewardReceipt = System.Guid.NewGuid().ToString("N");
            foreach (var grenade in FindObjectsByType<GrenadeProjectile>())
                if (grenade.Object != null && grenade.Object.IsValid) Runner.Despawn(grenade.Object);
            foreach (var enemy in enemies) if (enemy != null && enemy.IsValid) Runner.Despawn(enemy);
            enemies.Clear();
            foreach (var pickup in FindObjectsByType<WorldPickup>())
                if (pickup.Object != null && pickup.Object.IsValid) Runner.Despawn(pickup.Object);
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                var vitals = obj.GetComponent<PlayerVitals>();
                vitals.PreviousCheckpointAward = useCheckpoint ? Mathf.Max(vitals.PreviousCheckpointAward,
                    vitals.Alive ? FailurePoints : vitals.DownPoints) : 0;
                bool resume = useCheckpoint && snapshots.ContainsKey(player);
                var state = resume ? snapshots[player] : new CheckpointSnapshot
                    { Loadout = obj.GetComponent<PlayerCombat>().CreateInitialLoadout(), Health = 100, Stamina = 100, FieldCrates = obj.GetComponent<PlayerCombat>().InitialCrates,
                      Medkits = obj.GetComponent<Player.PlayerMotor>().HasLevel(Networking.OperatorClass.Medic, 1) ? 1 : 0 };
                var defaultPos = retrySpawnPoint != null ? retrySpawnPoint.position + Vector3.up * 0.1f : new Vector3(0, 0.1f, -4);
                var defaultRot = retrySpawnPoint != null ? retrySpawnPoint.rotation : Quaternion.identity;
                obj.GetComponent<Fusion.NetworkCharacterController>().Teleport(
                    resume ? state.Position + Vector3.up * 0.05f : defaultPos,
                    resume ? state.Rotation : defaultRot);
                obj.GetComponent<PlayerVitals>().Restore(state.Health, state.Medkits);
                obj.GetComponent<PlayerCombat>().RestoreLoadout(state.Loadout);
                obj.GetComponent<PlayerCombat>().FieldCrates = state.FieldCrates;
                obj.GetComponent<PlayerCombat>().ResetActions();
                var grenade = obj.GetComponent<GrenadeAbility>();
                grenade.Restore(resume ? state.Grenades : Progression.GrenadierLevels.InitialCharges(grenade.Level),
                    resume ? state.GrenadeReplenish : Progression.GrenadierLevels.ReplenishSeconds);
                obj.GetComponent<Player.PlayerMotor>().Stamina = state.Stamina;
            }
            FailurePoints = 0;
            Stage = useCheckpoint ? checkpointStage : MissionStage.Advance;
            HoldTimer = default; WaveTimer = default; SealSettledTimer = default; spawnIndex = 0;
            reachedAccess = false;
            if (useCheckpoint)
            {
                foreach (var item in checkpointPickups)
                {
                    if (item.Ammo != AmmoSupply.None)
                        SpawnAmmo(item.Position, item.Ammo, item.Uses);
                    else if (item.Medkit)
                        Runner.Spawn(pickupPrefab, item.Position, Quaternion.identity, null,
                            (r, obj) => obj.GetComponent<WorldPickup>().IsMedkit = true);
                    else SpawnWeapon(item.Position, item.Weapon);
                }
            }
            else
            {
                snapshots.Clear(); checkpointPickups.Clear(); CheckpointActive = false;
                SpawnSupplies();
            }
        }

        public override void Render()
        {
            MoveGate(gate, closedGatePosition, Stage is MissionStage.Exit or MissionStage.PowerA or MissionStage.PowerB
                or MissionStage.PumpHold or MissionStage.Yard or MissionStage.ExtractionHold or MissionStage.Evacuate
                or MissionStage.SealExit or MissionStage.Success);
            MoveGate(yardGate, closedYardGatePosition, Stage is MissionStage.Yard or MissionStage.ExtractionHold
                or MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success);
            MoveGate(extractionGate, closedExtractionGatePosition, Stage == MissionStage.Evacuate);
            float remaining = Remaining;
            accessHardware?.Present(gate.position.y - closedGatePosition.y, Stage == MissionStage.Hold, remaining);
            yardHardware?.Present(yardGate.position.y - closedYardGatePosition.y, Stage == MissionStage.PumpHold, remaining);
            extractionHardware?.Present(extractionGate.position.y - closedExtractionGatePosition.y, Stage == MissionStage.ExtractionHold, remaining);
        }

        private static void MoveGate(Transform leaf, Vector3 closed, bool open) =>
            leaf.position = Vector3.MoveTowards(leaf.position, closed + Vector3.up * (open ? 4.6f : 0), Time.deltaTime * 2);
    }
}
