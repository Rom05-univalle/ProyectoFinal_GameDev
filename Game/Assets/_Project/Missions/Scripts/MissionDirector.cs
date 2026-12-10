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
        [SerializeField] private float holdDuration = 60;
        [SerializeField] private float pumpHoldDuration = 90;
        [SerializeField] private float extractionHoldDuration = 95;
        [SerializeField] private float defensePrepSeconds = 2;
        [SerializeField] private bool useEarlyCheckpoint;
        [Networked] public MissionStage Stage { get; set; }
        [Networked] public TickTimer HoldTimer { get; set; }
        [Networked] private TickTimer WaveTimer { get; set; }
        [Networked] private TickTimer CheckpointBreatherTimer { get; set; }
        [Networked] private TickTimer SealSettledTimer { get; set; }
        [Networked] public NetworkBool CheckpointActive { get; set; }
        [Networked] public int CheckpointSerial { get; private set; }
        [Networked] public NetworkBool HardDifficulty { get; set; }
        [Networked] public NetworkString<_32> RewardReceipt { get; private set; }
        [Networked] public int Kills { get; private set; }
        [Networked] public int Headshots { get; private set; }
        [Networked] public int Heals { get; private set; }
        [Networked] public int Revives { get; private set; }
        [Networked] private int AttemptStartedTick { get; set; }
        [Networked] private int AttemptEndedTick { get; set; }
        [Networked] public TickTimer PassageNotice { get; private set; }
        [Networked] public NetworkBool PassageIsBridge { get; private set; }
        private MissionStage pendingPassage;
        private ViaductSequence viaduct;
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
        public int AttemptSeconds => AttemptStartedTick == 0 ? 0 :
            Mathf.Max(0, Mathf.FloorToInt(((Finished ? AttemptEndedTick : Runner.Tick.Raw) - AttemptStartedTick) * Runner.DeltaTime));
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
            if (missionId == MissionId.Mission04_ViaductoRoto)
                viaduct = FindAnyObjectByType<ViaductSequence>();
            var session = FindAnyObjectByType<Networking.GameSession>();
            HardDifficulty = session != null && session.HardDifficulty;
            Stage = MissionStage.Advance;
            RewardReceipt = System.Guid.NewGuid().ToString("N");
            SpawnSupplies();
            SpawnAmbientGroups();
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
            if (!HasStateAuthority || Finished || UI.CinematicPresenter.ActiveIntro) return;
            if (AttemptStartedTick == 0) AttemptStartedTick = Runner.Tick.Raw;
            UpdatePassageNotice();
            int alive = 0;
            int present = 0;
            int acrossExit = 0;
            bool atEvacuationPoint = false;
            float lowestHealth = 100f;
            float totalHealth = 0f;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                present++;
                var vitals = obj.GetComponent<PlayerVitals>();
                if (!vitals.Alive) continue;
                alive++;
                lowestHealth = Mathf.Min(lowestHealth, vitals.Health);
                totalHealth += vitals.Health;
                if (Stage == MissionStage.Advance && (accessTrigger != null
                        ? CrossedPlane(obj.transform.position, accessTrigger)
                        : obj.transform.position.z >= 2.3f))
                    reachedAccess = true;
                if (useEarlyCheckpoint && !snapshots.ContainsKey(player) && checkpoint != null && CrossedPlane(obj.transform.position, checkpoint))
                {
                    if (!CheckpointActive) SaveWorldCheckpoint(MissionStage.Advance);
                    SavePlayerCheckpoint(player, obj, checkpoint, 0);
                }
                if (Stage == MissionStage.Exit && Vector3.Distance(obj.transform.position, destination.position) < 2.5f)
                {
                    BeginStage(MissionStage.PowerA);
                    SaveTeamCheckpoint(MissionStage.PowerA, destination);
                }
                if (Stage == MissionStage.Yard && checkpointStage != MissionStage.Yard &&
                    (yardCheckpoint != null ? CrossedPlane(obj.transform.position, yardCheckpoint) : obj.transform.position.z >= 89))
                    SaveTeamCheckpoint(MissionStage.Yard, yardCheckpoint != null ? yardCheckpoint : obj.transform);
                if (Stage is MissionStage.Evacuate or MissionStage.SealExit)
                {
                    if (Vector3.Dot(obj.transform.position - closedExtractionGatePosition, extractionForward) > 2.5f) acrossExit++;
                    atEvacuationPoint |= (obj.transform.position - evacuationPoint.position).sqrMagnitude < 6.25f;
                }
            }
            if (present > 0 && alive == 0)
            {
                FailurePoints = StagePoints;
                AttemptEndedTick = Runner.Tick.Raw;
                Stage = MissionStage.Failure;
                StopEnemies();
                return;
            }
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
                pendingPassage = Stage;
                // Post-defense recovery breather: ease enemy spawning so the squad can heal, reload, and revive.
                CheckpointBreatherTimer = TickTimer.CreateFromSeconds(Runner, 14f);
                BeginStage(Stage == MissionStage.Hold ? MissionStage.Exit :
                    Stage == MissionStage.PumpHold ? MissionStage.Yard : MissionStage.Evacuate, 0f, true);
            }
            if (alive > 0 && (Stage != MissionStage.Advance || reachedAccess) &&
                WaveTimer.ExpiredOrNotRunning(Runner))
                SpawnWave(present, lowestHealth, totalHealth / alive, alive < present);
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

        private void SpawnWave(int totalPlayers, float lowestHealth, float averageHealth, bool teammateDown)
        {
            enemies.RemoveAll(e => e == null || !e.IsValid);
            int players = Mathf.Clamp(totalPlayers, 1, 4);
            int extraPlayers = players - 1;
            bool defending = HoldTimer.IsRunning;
            bool breather = !defending && !CheckpointBreatherTimer.ExpiredOrNotRunning(Runner);
            bool struggling = teammateDown || lowestHealth <= 35f || averageHealth <= 48f;
            bool comfortable = !struggling && lowestHealth >= 72f && averageHealth >= 78f;

            // Continuous adaptive director: eases briefly after a checkpoint or when the squad is hurt,
            // and scales intensity cleanly from 1 to 4 players without stalling when the field is visible.
            int capacity;
            int groupSize;
            float interval;
            if (defending)
            {
                int baseCap = struggling ? 8 : comfortable ? 12 : 10;
                capacity = baseCap + extraPlayers * 2;
                groupSize = Mathf.Clamp((struggling ? 2 : 3) + extraPlayers, 2, 6);
                interval = Mathf.Max(2.2f, (struggling ? 4.8f : comfortable ? 3.0f : 3.8f) - extraPlayers * 0.25f);
            }
            else if (breather)
            {
                capacity = 2 + extraPlayers;
                groupSize = 1;
                interval = 9.5f;
            }
            else
            {
                int baseCap = struggling ? 4 : comfortable ? 7 : 5;
                capacity = baseCap + extraPlayers * 2;
                groupSize = Mathf.Clamp((struggling ? 1 : 2) + (players >= 3 ? 1 : 0), 1, 4);
                interval = Mathf.Max(3.6f, (struggling ? 7.6f : comfortable ? 4.8f : 6.0f) - extraPlayers * 0.35f);
            }

            int spawned = 0;
            int alertedCount = CountAlertedAliveEnemies();
            while (spawned < groupSize && alertedCount < capacity && enemies.Count < 22 && TrySpawnForStage())
            {
                spawned++;
                alertedCount++;
            }
            WaveTimer = TickTimer.CreateFromSeconds(Runner,
                spawned == 0 && alertedCount < capacity ? 1.5f : interval);
        }

        private int CountAlertedAliveEnemies()
        {
            int count = 0;
            for (int i = 0; i < enemies.Count; i++)
            {
                var obj = enemies[i];
                if (obj == null || !obj.IsValid) continue;
                var ea = obj.GetComponent<EnemyAgent>();
                if (ea != null && ea.Alive && ea.Alerted) count++;
            }
            return count;
        }

        private void SpawnAmbientGroups()
        {
            if (!HasStateAuthority || enemyPrefab == null) return;
            var safeOrigin = retrySpawnPoint != null ? retrySpawnPoint.position : Vector3.zero;
            int maxAmbient = HardDifficulty ? 13 : 10;
            int totalSpawned = 0;
            totalSpawned += SeedAmbientPool(enemySpawns, safeOrigin, 24.0f, 3, maxAmbient - totalSpawned);
            totalSpawned += SeedAmbientPool(gallerySpawns, safeOrigin, 24.0f, 3, maxAmbient - totalSpawned);
            totalSpawned += SeedAmbientPool(yardSpawns, safeOrigin, 24.0f, 2, maxAmbient - totalSpawned);
        }

        private int SeedAmbientPool(Transform[] pool, Vector3 safeOrigin, float minSafeDist, int maxClusters, int budget)
        {
            if (pool == null || pool.Length == 0 || maxClusters <= 0 || budget <= 0) return 0;
            int spawned = 0;
            int clusters = 0;
            float minSafeSq = minSafeDist * minSafeDist;
            var usedAnchors = new List<Vector3>(maxClusters);
            int step = Mathf.Max(1, pool.Length / Mathf.Max(1, maxClusters));
            for (int i = 0; i < pool.Length && clusters < maxClusters && spawned < budget; i += step)
            {
                var anchor = pool[i];
                if (anchor == null) continue;
                if ((anchor.position - safeOrigin).sqrMagnitude < minSafeSq) continue;
                if (!NavMesh.SamplePosition(anchor.position, out var anchorHit, 2.0f, NavMesh.AllAreas)) continue;
                bool tooClose = false;
                for (int u = 0; u < usedAnchors.Count; u++)
                {
                    if ((usedAnchors[u] - anchorHit.position).sqrMagnitude < 12f * 12f) { tooClose = true; break; }
                }
                if (tooClose) continue;
                usedAnchors.Add(anchorHit.position);
                clusters++;
                int packSize = Mathf.Min(budget - spawned, clusters == 1 ? 3 : 2);
                for (int m = 0; m < packSize; m++)
                {
                    Vector3 offset = m == 0 ? Vector3.zero : Quaternion.Euler(0f, m * 125f + i * 37f, 0f) * Vector3.forward * 1.45f;
                    if (!NavMesh.SamplePosition(anchorHit.position + offset, out var memberHit, 2.0f, NavMesh.AllAreas))
                        continue;
                    if (IsCrowded(memberHit.position)) continue;
                    var rot = Quaternion.Euler(0f, Random.Range(0f, 360f), 0f);
                    var home = memberHit.position;
                    var obj = Runner.Spawn(enemyPrefab, home, rot, null, (_, spawnedObj) =>
                    {
                        var agent = spawnedObj.GetComponent<EnemyAgent>();
                        if (agent != null) agent.SetAmbient(home);
                    });
                    if (obj != null)
                    {
                        enemies.Add(obj);
                        spawned++;
                    }
                }
            }
            return spawned;
        }

        private bool TrySpawnForStage()
        {
            return Stage switch
            {
                MissionStage.Advance or MissionStage.Hold => TrySpawnWithFallback(enemySpawns, gallerySpawns),
                MissionStage.Exit or MissionStage.PowerA => TrySpawnWithFallback(gallerySpawns, enemySpawns),
                MissionStage.PowerB or MissionStage.PumpHold => TrySpawnWithFallback(gallerySpawns, yardSpawns),
                MissionStage.Yard => TrySpawnWithFallback(yardSpawns, gallerySpawns),
                MissionStage.ExtractionHold => TrySpawnWithFallback(yardSpawns, evacuationSpawns),
                MissionStage.Evacuate => TrySpawnWithFallback(evacuationSpawns, yardSpawns),
                _ => false
            };
        }

        private void BeginStage(MissionStage stage, float defenseSeconds = 0, bool postHoldBreather = false)
        {
            Stage = stage;
            SealSettledTimer = default;
            if (stage == MissionStage.Success)
            {
                AttemptEndedTick = Runner.Tick.Raw;
                HoldTimer = default;
                WaveTimer = default;
                ClearAllEnemiesAndProjectiles();
                return;
            }
            HoldTimer = defenseSeconds > 0 ? TickTimer.CreateFromSeconds(Runner, defenseSeconds) : default;
            float nextWaveDelay = defenseSeconds > 0 ? Mathf.Max(0.5f, defensePrepSeconds)
                : postHoldBreather ? 7.5f : 2f;
            WaveTimer = TickTimer.CreateFromSeconds(Runner, nextWaveDelay);
            if (defenseSeconds > 0)
                EnemyAgent.AlertInRadius(ObjectivePosition, 36f);
        }

        private void ClearAllEnemiesAndProjectiles()
        {
            foreach (var grenade in FindObjectsByType<GrenadeProjectile>())
                if (grenade != null && grenade.Object != null && grenade.Object.IsValid) Runner.Despawn(grenade.Object);
            for (int i = EnemyAgent.ActiveEnemies.Count - 1; i >= 0; i--)
            {
                var ea = EnemyAgent.ActiveEnemies[i];
                if (ea != null && ea.Object != null && ea.Object.IsValid) Runner.Despawn(ea.Object);
            }
            foreach (var enemy in enemies)
                if (enemy != null && enemy.IsValid) Runner.Despawn(enemy);
            enemies.Clear();
        }

        internal void ApplyGrenadeBlast(Vector3 position, float radius, bool interrupts)
        {
            EnemyAgent.AlertInRadius(position, 40f);
            for (int i = EnemyAgent.ActiveEnemies.Count - 1; i >= 0; i--)
            {
                var enemy = EnemyAgent.ActiveEnemies[i];
                if (enemy == null || enemy.Object == null || !enemy.Object.IsValid || !enemy.Alive) continue;
                var center = enemy.transform.position + Vector3.up * 0.9f;
                var offset = center - position;
                float distance = offset.magnitude;
                if (distance > radius || Physics.Linecast(position, center, GrenadeProjectile.WorldMask,
                        QueryTriggerInteraction.Ignore)) continue;
                var direction = new Vector3(offset.x, 0, offset.z).normalized;
                float innerRadius = radius * 0.55f;
                float blastDamage = distance <= innerRadius
                    ? Mathf.Lerp(165f, 110f, distance / Mathf.Max(0.01f, innerRadius))
                    : Mathf.Lerp(110f, 42f, (distance - innerRadius) / Mathf.Max(0.01f, radius - innerRadius));
                enemy.TakeDamage(blastDamage, direction,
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

        private void SaveTeamCheckpoint(MissionStage stage, Transform anchor)
        {
            snapshots.Clear();
            SaveWorldCheckpoint(stage);
            CheckpointBreatherTimer = TickTimer.CreateFromSeconds(Runner, 6.5f);
            int slot = 0;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                SavePlayerCheckpoint(player, obj, anchor, slot++);
            }
        }

        private void SavePlayerCheckpoint(PlayerRef player, NetworkObject obj, Transform anchor, int slot)
        {
            var vitals = obj.GetComponent<PlayerVitals>();
            var grenade = obj.GetComponent<GrenadeAbility>();
            var safePos = ResolveCheckpointSpawn(anchor, slot, obj.transform.position);
            var safeRot = anchor != null ? anchor.rotation : obj.transform.rotation;
            snapshots[player] = new CheckpointSnapshot
            {
                Loadout = obj.GetComponent<PlayerCombat>().Loadout,
                Health = Mathf.Max(65f, vitals.Health), Medkits = vitals.Medkits,
                FieldCrates = obj.GetComponent<PlayerCombat>().FieldCrates,
                Grenades = grenade.Charges, GrenadeReplenish = grenade.ReplenishRemaining,
                Stamina = 100f,
                Position = safePos, Rotation = safeRot
            };
        }

        private static Vector3 ResolveCheckpointSpawn(Transform anchor, int slot, Vector3 fallback) =>
            Networking.GameSession.ResolvePlayerSpawn(anchor, slot, fallback);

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
            int squadCount = 0;
            foreach (var playerRef in Runner.ActivePlayers)
                if (Runner.TryGetPlayerObject(playerRef, out _)) squadCount++;
            SpawnAmmo(ground + Vector3.up * 0.015f, AmmoSupply.Field, Mathf.Max(2, squadCount));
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

        private bool TrySpawnWithFallback(Transform[] primary, Transform[] secondary)
        {
            // Tier 1: preferred out-of-sight spawns at comfortable distance (>= 9 m).
            if (TrySpawnHidden(primary, 81f) || TrySpawnHidden(secondary, 81f)) return true;
            // Tier 2: closer out-of-sight flanks (>= 5.5 m) for tight sectors or spread-out squads.
            if (TrySpawnHidden(primary, 30.25f) || TrySpawnHidden(secondary, 30.25f)) return true;
            // Tier 3: open-field / multi-player visibility fallback (>= 8 m, preferring peripheral/far ingresses).
            if (TrySpawnVisible(primary, secondary, 64f, 3136f)) return true;
            // Tier 4: anti-stall last resort (>= 4.5 m) so waves never dry up even when 4 players watch every angle.
            return TrySpawnVisible(primary, secondary, 20.25f, 3136f);
        }

        private bool TrySpawnHidden(Transform[] points, float minDistSq)
        {
            int count = points?.Length ?? 0;
            if (count == 0) return false;
            for (int offset = 0; offset < count; offset++)
            {
                int index = (spawnIndex + offset) % count;
                var point = points[index];
                if (point == null || !NavMesh.SamplePosition(point.position, out var hit, 1.1f, NavMesh.AllAreas) ||
                    !HiddenFromPlayers(hit.position, minDistSq)) continue;
                if (IsCrowded(hit.position)) continue;
                if (!CanReachTeam(hit.position)) continue;
                enemies.Add(Runner.Spawn(enemyPrefab, hit.position, point.rotation));
                spawnIndex = index + 1;
                return true;
            }
            return false;
        }

        private bool TrySpawnVisible(Transform[] primary, Transform[] secondary, float minDistSq, float maxDistSq)
        {
            bool found = false;
            float bestScore = float.MinValue;
            Vector3 bestPos = default;
            Quaternion bestRot = Quaternion.identity;
            int bestNextIndex = spawnIndex;

            EvaluateVisiblePool(primary, true, minDistSq, maxDistSq, ref found, ref bestScore, ref bestPos, ref bestRot, ref bestNextIndex);
            EvaluateVisiblePool(secondary, false, minDistSq, maxDistSq, ref found, ref bestScore, ref bestPos, ref bestRot, ref bestNextIndex);

            if (!found) return false;
            enemies.Add(Runner.Spawn(enemyPrefab, bestPos, bestRot));
            spawnIndex = bestNextIndex;
            return true;
        }

        private void EvaluateVisiblePool(Transform[] points, bool isPrimary, float minDistSq, float maxDistSq,
            ref bool found, ref float bestScore, ref Vector3 bestPos, ref Quaternion bestRot, ref int bestNextIndex)
        {
            int count = points?.Length ?? 0;
            for (int offset = 0; offset < count; offset++)
            {
                int index = (spawnIndex + offset) % count;
                var point = points[index];
                if (point == null || !NavMesh.SamplePosition(point.position, out var hit, 1.1f, NavMesh.AllAreas)) continue;
                if (IsCrowded(hit.position)) continue;
                float nearestSq = NearestPlayerDistanceSq(hit.position);
                if (nearestSq < minDistSq || nearestSq > maxDistSq) continue;
                if (!CanReachTeam(hit.position)) continue;

                // Prefer points farther from players and away from center crosshair, with light rotation so bursts spread across ingresses.
                float distScore = Mathf.Min(Mathf.Sqrt(nearestSq), 38f);
                float maxDot = MaxPlayerViewDot(hit.position);
                float peripheryBonus = (1f - Mathf.Clamp01((maxDot + 1f) * 0.5f)) * 18f;
                float primaryBonus = isPrimary ? 6f : 0f;
                float rotationBonus = (count - offset) * 0.25f;
                float score = distScore + peripheryBonus + primaryBonus + rotationBonus;
                if (score <= bestScore) continue;

                found = true;
                bestScore = score;
                bestPos = hit.position;
                bestRot = point.rotation;
                bestNextIndex = index + 1;
            }
        }

        private bool IsCrowded(Vector3 position) =>
            enemies.Exists(e => e != null && e.IsValid && (e.transform.position - position).sqrMagnitude < 4f);

        private float NearestPlayerDistanceSq(Vector3 position)
        {
            float best = float.MaxValue;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                float d = (obj.transform.position - position).sqrMagnitude;
                if (d < best) best = d;
            }
            return best;
        }

        private float MaxPlayerViewDot(Vector3 position)
        {
            float maxDot = -1f;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                var motor = obj.GetComponent<Player.PlayerMotor>();
                var eye = obj.transform.position + Vector3.up * (motor.Crouching ? 0.9f : 1.55f);
                var toward = position + Vector3.up - eye;
                if (toward.sqrMagnitude < 0.01f) return 1f;
                var look = Quaternion.Euler(motor.ViewPitch, motor.ViewYaw, 0) * Vector3.forward;
                float dot = Vector3.Dot(look, toward.normalized);
                if (dot > maxDot) maxDot = dot;
            }
            return maxDot;
        }

        private bool CanReachTeam(Vector3 position)
        {
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                if ((obj.transform.position - position).sqrMagnitude > 56f * 56f ||
                    !NavMesh.SamplePosition(obj.transform.position, out var target, 2.5f, NavMesh.AllAreas)) continue;
                if (NavMesh.CalculatePath(position, target.position, NavMesh.AllAreas, spawnPath) &&
                    spawnPath.status == NavMeshPathStatus.PathComplete) return true;
            }
            return false;
        }

        private bool HiddenFromPlayers(Vector3 position, float minDistSq)
        {
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || !obj.GetComponent<PlayerVitals>().Alive) continue;
                var motor = obj.GetComponent<Player.PlayerMotor>();
                var eye = obj.transform.position + Vector3.up * (motor.Crouching ? 0.9f : 1.55f);
                var toward = position + Vector3.up - eye;
                if (toward.sqrMagnitude < minDistSq) return false;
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
        public void RPC_ReturnToLobby(RpcInfo info = default)
        {
            if (info.Source != PlayerRef.None && info.Source != Runner.LocalPlayer) return;
            if (Runner == null || !Runner.IsRunning || Runner.GameMode == GameMode.Single) return;
            Networking.LobbyTravel.Clear();
            Networking.LobbyTravel.Runner = Runner;
            Networking.LobbyTravel.ReturningToLobby = true;
            Networking.LobbyTravel.Hard = HardDifficulty;
            Networking.LobbyTravel.InitialSlot = 0;
            Networking.LobbyTravel.Mission = missionId;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                var motor = obj.GetComponent<Player.PlayerMotor>();
                if (motor != null)
                {
                    Networking.LobbyTravel.Members[player] = new Networking.LobbyMember
                    {
                        Class = motor.Operator,
                        ClassLevel = motor.ClassLevel,
                        Ready = false,
                        Name = motor.DisplayName
                    };
                }
                Runner.SetPlayerObject(player, null);
                Runner.Despawn(obj);
            }
            if (Runner.SessionInfo.IsValid) Runner.SessionInfo.IsOpen = true;
            Runner.LoadScene(SceneRef.FromIndex(0), UnityEngine.SceneManagement.LoadSceneMode.Single);
        }

        [Rpc(RpcSources.All, RpcTargets.StateAuthority)]
        public void RPC_NextMission(RpcInfo info = default)
        {
            if (Stage != MissionStage.Success) return;
            if (info.Source != PlayerRef.None && info.Source != Runner.LocalPlayer) return;
            if (!MissionCatalog.TryGetNextPlayable(missionId, out var nextId)) return;
            var nextDef = MissionCatalog.Get(nextId);
            Networking.LobbyTravel.Clear();
            Networking.LobbyTravel.Runner = Runner;
            Networking.LobbyTravel.Hard = HardDifficulty;
            Networking.LobbyTravel.InitialSlot = 0;
            Networking.LobbyTravel.Mission = nextId;
            bool spectatorsWaiting = false;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj))
                {
                    spectatorsWaiting = true;
                    continue;
                }
                var motor = obj.GetComponent<Player.PlayerMotor>();
                if (motor != null)
                {
                    Networking.LobbyTravel.Members[player] = new Networking.LobbyMember
                    {
                        Class = motor.Operator,
                        ClassLevel = motor.ClassLevel,
                        Ready = true,
                        Name = motor.DisplayName
                    };
                }
                var combat = obj.GetComponent<PlayerCombat>();
                var vitals = obj.GetComponent<PlayerVitals>();
                var grenade = obj.GetComponent<GrenadeAbility>();
                if (combat != null)
                {
                    Networking.LobbyTravel.Carryover[player] = new Networking.PlayerCarryover
                    {
                        Loadout = combat.Loadout,
                        Health = vitals != null && vitals.Alive ? Mathf.Clamp(vitals.Health, 1f, 100f) : 35f,
                        Medkits = vitals != null ? vitals.Medkits : 0,
                        FieldCrates = 0,
                        Grenades = 0,
                        GrenadeReplenish = 0f
                    };
                }
                Runner.SetPlayerObject(player, null);
                Runner.Despawn(obj);
            }
            // Waiting players choose from the remaining classes before the new mission starts.
            Networking.LobbyTravel.ReturningToLobby = spectatorsWaiting;
            if (spectatorsWaiting)
                Runner.LoadScene(SceneRef.FromIndex(0), UnityEngine.SceneManagement.LoadSceneMode.Single);
            else
                Runner.LoadScene(nextDef.ScenePath, UnityEngine.SceneManagement.LoadSceneMode.Single);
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
            int retrySlot = 0;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj)) continue;
                var vitals = obj.GetComponent<PlayerVitals>();
                vitals.PreviousCheckpointAward = useCheckpoint ? Mathf.Max(vitals.PreviousCheckpointAward,
                    vitals.Alive ? FailurePoints : vitals.DownPoints) : 0;
                bool resume = useCheckpoint && snapshots.ContainsKey(player);
                var combat = obj.GetComponent<PlayerCombat>();
                var grenade = obj.GetComponent<GrenadeAbility>();
                var state = resume ? snapshots[player] : new CheckpointSnapshot
                    { Loadout = combat.MissionStartLoadout, Health = vitals.MissionStartHealth, Stamina = 100, FieldCrates = combat.MissionStartCrates,
                      Medkits = vitals.MissionStartMedkits };
                var defaultPos = ResolveCheckpointSpawn(retrySpawnPoint, retrySlot++, new Vector3(0, 0.1f, -4)) + Vector3.up * 0.05f;
                var defaultRot = retrySpawnPoint != null ? retrySpawnPoint.rotation : Quaternion.identity;
                obj.GetComponent<Fusion.NetworkCharacterController>().Teleport(
                    resume ? state.Position + Vector3.up * 0.05f : defaultPos,
                    resume ? state.Rotation : defaultRot);
                obj.GetComponent<PlayerVitals>().Restore(state.Health, state.Medkits);
                combat.RestoreLoadout(state.Loadout);
                combat.FieldCrates = state.FieldCrates;
                combat.ResetActions();
                grenade.Restore(resume ? state.Grenades : (grenade.HasMissionCarryover ? grenade.MissionStartCharges : Progression.GrenadierLevels.InitialCharges(grenade.Level)),
                    resume ? state.GrenadeReplenish : (grenade.HasMissionCarryover ? grenade.MissionStartReplenish : Progression.GrenadierLevels.ReplenishSeconds));
                obj.GetComponent<Player.PlayerMotor>().Stamina = state.Stamina;
            }
            FailurePoints = 0;
            Kills = Headshots = Heals = Revives = AttemptStartedTick = AttemptEndedTick = 0;
            PassageNotice = default;
            pendingPassage = MissionStage.Advance;
            Stage = useCheckpoint ? checkpointStage : MissionStage.Advance;
            HoldTimer = default; WaveTimer = default; CheckpointBreatherTimer = default; SealSettledTimer = default; spawnIndex = 0;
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
                SpawnAmbientGroups();
            }
        }

        internal void RecordEnemyHit(bool headshot, bool killed)
        {
            if (Object == null || !Object.IsValid || !HasStateAuthority || Finished) return;
            if (headshot) Headshots++;
            if (killed) Kills++;
        }

        internal void RecordTreatment(bool revived)
        {
            if (Object == null || !Object.IsValid || !HasStateAuthority || Finished) return;
            if (revived) Revives++;
            else Heals++;
        }

        private void UpdatePassageNotice()
        {
            if (pendingPassage == MissionStage.Advance) return;
            bool bridge = pendingPassage == MissionStage.ExtractionHold && viaduct != null;
            bool clear = pendingPassage switch
            {
                MissionStage.Hold => GatePassable(gate, closedGatePosition, accessHardware),
                MissionStage.PumpHold => GatePassable(yardGate, closedYardGatePosition, yardHardware),
                MissionStage.ExtractionHold => bridge ? viaduct.CrossingReady :
                    GatePassable(extractionGate, closedExtractionGatePosition, extractionHardware),
                _ => false
            };
            if (!clear) return;
            PassageIsBridge = bridge;
            PassageNotice = TickTimer.CreateFromSeconds(Runner, 3.5f);
            pendingPassage = MissionStage.Advance;
        }

        private static bool GatePassable(Transform leaf, Vector3 closed, GateHardware hardware) =>
            leaf != null && Vector3.Distance(leaf.position, closed) >=
            Mathf.Min(2f, hardware == null ? 4.6f : hardware.OpenOffset.magnitude * 0.8f);

        public override void Render()
        {
            bool openAccess = Stage is MissionStage.Exit or MissionStage.PowerA or MissionStage.PowerB
                or MissionStage.PumpHold or MissionStage.Yard or MissionStage.ExtractionHold or MissionStage.Evacuate
                or MissionStage.SealExit or MissionStage.Success;
            bool openYard = Stage is MissionStage.Yard or MissionStage.ExtractionHold
                or MissionStage.Evacuate or MissionStage.SealExit or MissionStage.Success;
            bool openExtraction = Stage == MissionStage.Evacuate;

            float accessTravel = MoveGate(gate, closedGatePosition, openAccess, accessHardware);
            float yardTravel = MoveGate(yardGate, closedYardGatePosition, openYard, yardHardware);
            float extractionTravel = MoveGate(extractionGate, closedExtractionGatePosition, openExtraction, extractionHardware);
            float remaining = Remaining;
            accessHardware?.Present(accessTravel, Stage == MissionStage.Hold, remaining);
            yardHardware?.Present(yardTravel, Stage == MissionStage.PumpHold, remaining);
            extractionHardware?.Present(extractionTravel, Stage == MissionStage.ExtractionHold, remaining);
        }

        private static float MoveGate(Transform leaf, Vector3 closed, bool open, GateHardware hardware)
        {
            if (leaf == null) return 0f;
            if (hardware != null) return hardware.MoveLeaf(leaf, closed, open, Time.deltaTime);
            leaf.position = Vector3.MoveTowards(leaf.position, closed + Vector3.up * (open ? 4.6f : 0), Time.deltaTime * 2);
            return Vector3.Distance(leaf.position, closed);
        }
    }
}
