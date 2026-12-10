using Fusion;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Networking;
using LineaDeRuptura.Player;
using LineaDeRuptura.Progression;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class GrenadeAbility : NetworkBehaviour
    {
        private const float WindupSeconds = 0.22f;
        private const float RecoverySeconds = 0.36f;
        [SerializeField] private NetworkObject projectilePrefab;
        [SerializeField] private LineRenderer trajectory;
        [Networked] public int Level { get; private set; }
        [Networked] public int Charges { get; private set; }
        [Networked] public int ReplenishSerial { get; private set; }
        [Networked] public NetworkBool Preparing { get; private set; }
        [Networked] private TickTimer Windup { get; set; }
        [Networked] private TickTimer Recovery { get; set; }
        [Networked] private TickTimer Replenish { get; set; }
        private PlayerMotor motor;
        private PlayerVitals vitals;
        private MissionDirector mission;
        private LocalInputReader input;
        internal bool HasMissionCarryover { get; private set; }
        internal int MissionStartCharges { get; private set; }
        internal float MissionStartReplenish { get; private set; }

        public bool WindingUp => !Windup.ExpiredOrNotRunning(Runner);
        public bool Recovering => !Recovery.ExpiredOrNotRunning(Runner);
        public bool Holding => Preparing || WindingUp;
        public float WindupProgress => 1f - Mathf.Clamp01((Windup.RemainingTime(Runner) ?? 0) / WindupSeconds);
        public float RecoveryProgress => 1f - Mathf.Clamp01((Recovery.RemainingTime(Runner) ?? 0) / RecoverySeconds);
        public float ReplenishRemaining => Replenish.RemainingTime(Runner) ?? 0;

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            vitals = GetComponent<PlayerVitals>();
            mission = FindAnyObjectByType<MissionDirector>();
            if (HasInputAuthority) input = FindAnyObjectByType<LocalInputReader>();
        }

        public void Initialize(int level)
        {
            if (HasStateAuthority)
            {
                Level = motor.Operator == OperatorClass.Combatant ? GrenadierLevels.Clamp(level) : 0;
                Restore(GrenadierLevels.InitialCharges(Level), GrenadierLevels.ReplenishSeconds);
            }
        }

        public void ApplyMissionCarryover(int charges, float replenishSeconds)
        {
            if (!HasStateAuthority) return;
            HasMissionCarryover = true;
            MissionStartCharges = Mathf.Clamp(charges, 0, GrenadierLevels.Capacity(Level));
            MissionStartReplenish = replenishSeconds > 0f ? replenishSeconds : GrenadierLevels.ReplenishSeconds;
            Restore(MissionStartCharges, MissionStartReplenish);
        }

        internal void Restore(int charges, float seconds)
        {
            Charges = Mathf.Clamp(charges, 0, GrenadierLevels.Capacity(Level));
            Preparing = false;
            Windup = Recovery = default;
            Replenish = GrenadierLevels.Replenishes(Level) && Charges < GrenadierLevels.Capacity(Level)
                ? TickTimer.CreateFromSeconds(Runner, Mathf.Max(Runner.DeltaTime, seconds)) : default;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || Level == 0 || mission == null || mission.Object == null ||
                !mission.Object.IsValid) return;
            if (mission.Finished || !vitals.Alive)
            {
                Preparing = false;
                Windup = Recovery = default;
                return;
            }
            if (Replenish.Expired(Runner))
            {
                Charges++;
                ReplenishSerial++;
                Replenish = default;
                StartReplenishing();
            }
        }

        internal bool ReadThrow(PlayerCommand command, bool blocked)
        {
            if (Level == 0) return false;
            if (blocked)
            {
                Preparing = false;
                Windup = default;
                return Recovering;
            }
            if (Recovering) return true;
            if (Windup.IsRunning)
            {
                if (Windup.Expired(Runner))
                {
                    Windup = default;
                    var velocity = GetLaunch(command.Yaw, command.Pitch, out var position);
                    var grenade = Runner.Spawn(projectilePrefab, position, Quaternion.identity, null,
                        (_, obj) => obj.GetComponent<GrenadeProjectile>().Launch(velocity, GrenadierLevels.Interrupts(Level)));
                    if (grenade != null)
                    {
                        Charges--;
                        StartReplenishing();
                        Recovery = TickTimer.CreateFromSeconds(Runner, RecoverySeconds);
                    }
                }
                return true;
            }
            Preparing = Charges > 0 && command.Buttons.IsSet(PlayerButton.PrepareGrenade);
            if (Charges > 0 && command.Buttons.IsSet(PlayerButton.ThrowGrenade))
            {
                Preparing = false;
                Windup = TickTimer.CreateFromSeconds(Runner, WindupSeconds);
                return true;
            }
            return Preparing;
        }

        private void StartReplenishing()
        {
            if (GrenadierLevels.Replenishes(Level) && Charges < GrenadierLevels.Capacity(Level) && !Replenish.IsRunning)
                Replenish = TickTimer.CreateFromSeconds(Runner, GrenadierLevels.ReplenishSeconds);
        }

        private Vector3 GetLaunch(float yaw, float pitch, out Vector3 origin)
        {
            var orientation = Quaternion.Euler(0, float.IsFinite(yaw) ? yaw : transform.eulerAngles.y, 0);
            var shoulder = transform.position + Vector3.up * (motor.Crouching ? 0.84f : 1.36f);
            var offset = orientation * new Vector3(0.32f, 0, 0.34f);
            origin = shoulder + offset;
            if (Physics.SphereCast(shoulder, GrenadeProjectile.Radius, offset.normalized, out var cover,
                    offset.magnitude, GrenadeProjectile.WorldMask, QueryTriggerInteraction.Ignore))
                origin = shoulder + offset.normalized * Mathf.Max(0, cover.distance - 0.02f);
            var angle = Mathf.Clamp(float.IsFinite(pitch) ? pitch : 0, -46f, 62f);
            return orientation * (Quaternion.Euler(angle - 22f, 0, 0) * Vector3.forward * 11f);
        }

        public override void Render()
        {
            if (!HasInputAuthority) return;
            trajectory.enabled = Preparing && input != null && input.Captured;
            if (!trajectory.enabled) return;
            var velocity = GetLaunch(input.Yaw, input.Pitch, out var position);
            const int segments = 28;
            trajectory.positionCount = segments + 1;
            trajectory.SetPosition(0, position);
            for (int index = 1; index <= segments; index++)
            {
                bool collision = GrenadeProjectile.Advance(ref position, ref velocity,
                    GrenadeProjectile.FuseSeconds / segments, out _);
                trajectory.SetPosition(index, position);
                if (!collision) continue;
                trajectory.positionCount = index + 1;
                break;
            }
        }
    }
}
