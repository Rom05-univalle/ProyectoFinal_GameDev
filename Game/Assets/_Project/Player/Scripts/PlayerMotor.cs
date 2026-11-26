using Fusion;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    [RequireComponent(typeof(NetworkCharacterController))]
    public sealed class PlayerMotor : NetworkBehaviour
    {
        [SerializeField] private float walkSpeed = 3.2f;
        [SerializeField] private float runSpeed = 5.4f;
        [SerializeField] private float crouchSpeed = 1.6f;
        [SerializeField] private float crawlSpeed = 1.25f;
        [SerializeField] private float dodgeSpeed = 5.4f;
        [SerializeField] private float dodgeCost = 28f;
        [SerializeField] private float runDrain = 14f;
        [SerializeField] private float regeneration = 22f;
        [SerializeField] private float recoveryDelay = 0.8f;
        [SerializeField] private LayerMask environmentMask = 1;
        [Networked] public LineaDeRuptura.Networking.OperatorClass Operator { get; set; }
        [Networked] public int ClassLevel { get; set; }
        [Networked] public NetworkString<_16> DisplayName { get; set; }
        public bool HasLevel(Networking.OperatorClass role, int level) => Operator == role && ClassLevel >= level;
        [Networked] public float Stamina { get; set; }
        [Networked] public NetworkBool Crouching { get; set; }
        [Networked] public NetworkBool Aiming { get; set; }
        [Networked] public float ViewYaw { get; set; }
        [Networked] public float ViewPitch { get; set; }
        [Networked] public TickTimer DodgeTimer { get; set; }
        [Networked] private TickTimer RecoveryTimer { get; set; }
        [Networked] private TickTimer DodgeCooldown { get; set; }
        [Networked] private TickTimer FireBuffer { get; set; }
        [Networked] private Vector3 DodgeDirection { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private NetworkCharacterController motor;
        private CharacterController capsule;
        private Combat.PlayerVitals vitals;
        private Combat.PlayerCombat combat;
        private Combat.GrenadeAbility grenades;
        private Missions.MissionDirector mission;
        public PlayerCommand Command { get; private set; }
        public NetworkButtons PressedButtons { get; private set; }
        public bool FireAligned { get; private set; }
        public bool Dodging => !DodgeTimer.ExpiredOrNotRunning(Runner);
        public Vector3 Velocity => motor != null ? motor.Velocity : Vector3.zero;
        public bool FireQueued => !FireBuffer.ExpiredOrNotRunning(Runner);
        public bool WeaponFacing => Aiming || FireQueued || (combat != null && combat.GunRecovering) ||
            (grenades != null && (grenades.Holding || grenades.Recovering));

        public override void Spawned()
        {
            motor = GetComponent<NetworkCharacterController>();
            capsule = GetComponent<CharacterController>();
            vitals = GetComponent<Combat.PlayerVitals>();
            combat = GetComponent<Combat.PlayerCombat>();
            grenades = GetComponent<Combat.GrenadeAbility>();
            mission = FindAnyObjectByType<Missions.MissionDirector>();
            if (HasStateAuthority) Stamina = 100f;
        }

        public override void FixedUpdateNetwork()
        {
            if (!GetInput<PlayerCommand>(out var input)) return;
            Command = input;
            PressedButtons = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished)
            {
                motor.Move(Vector3.zero);
                return;
            }
            if (vitals != null && !vitals.Alive)
            {
                ViewYaw = input.Yaw;
                ViewPitch = input.Pitch;
                Aiming = false;
                Crouching = false;
                FireBuffer = default;
                FireAligned = false;
                ApplyCapsule();
                // Allow slow all-fours crawling unless a teammate is actively reviving this player.
                if (vitals.BeingAssisted(out _))
                {
                    motor.Move(Vector3.zero);
                    return;
                }
                var crawlDir = Quaternion.Euler(0, input.Yaw, 0) * new Vector3(input.Move.x, 0, input.Move.y);
                motor.maxSpeed = crawlSpeed;
                motor.acceleration = 28f;
                motor.braking = 22f;
                motor.Move(crawlDir);
                if (crawlDir.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.RotateTowards(transform.rotation,
                        Quaternion.LookRotation(crawlDir), 360f * Runner.DeltaTime);
                return;
            }
            ViewYaw = input.Yaw;
            ViewPitch = input.Pitch;
            Aiming = input.Buttons.IsSet(PlayerButton.Aim);
            if (PressedButtons.IsSet(PlayerButton.Crouch))
                Crouching = !Crouching || !CanStand();
            ApplyCapsule();

            var direction = Quaternion.Euler(0, input.Yaw, 0) * new Vector3(input.Move.x, 0, input.Move.y);
            float rollCost = HasLevel(Networking.OperatorClass.Scout, 2) ? 22f : dodgeCost;
            if (PressedButtons.IsSet(PlayerButton.Dodge) && Stamina >= rollCost &&
                DodgeCooldown.ExpiredOrNotRunning(Runner) && motor.Grounded)
            {
                SpendStamina(rollCost);
                DodgeTimer = TickTimer.CreateFromSeconds(Runner, 0.55f);
                DodgeCooldown = TickTimer.CreateFromSeconds(Runner, 0.8f);
                DodgeDirection = direction.sqrMagnitude > 0.01f ? direction.normalized : transform.forward;
            }
            if (vitals != null && vitals.Assisting && !Dodging)
            {
                Aiming = false;
                FireBuffer = default;
                FireAligned = false;
                motor.Move(Vector3.zero);
                var casualty = vitals.NearbyCasualty();
                if (casualty != null)
                {
                    var toCasualty = casualty.transform.position - transform.position;
                    toCasualty.y = 0f;
                    if (toCasualty.sqrMagnitude > 0.01f)
                        transform.rotation = Quaternion.RotateTowards(transform.rotation,
                            Quaternion.LookRotation(toCasualty), 540f * Runner.DeltaTime);
                }
                if (RecoveryTimer.ExpiredOrNotRunning(Runner))
                    Stamina = Mathf.Min(100f, Stamina + regeneration * (HasLevel(Networking.OperatorClass.Scout, 3) ? 1.25f : 1f) * Runner.DeltaTime);
                return;
            }
            if (Dodging || vitals.Healing || grenades.Holding || grenades.Recovering ||
                combat.Reloading || !combat.HasGun || combat.Equipped.Magazine <= 0 ||
                PressedButtons.IsSet(PlayerButton.Reload) || PressedButtons.IsSet(PlayerButton.Slot0) ||
                PressedButtons.IsSet(PlayerButton.Slot1))
                FireBuffer = default;
            else if (PressedButtons.IsSet(PlayerButton.Fire))
                FireBuffer = TickTimer.CreateFromSeconds(Runner, 0.45f);

            bool attackingWithAxe = combat.Equipped.Id == Equipment.WeaponId.Axe &&
                (input.Buttons.IsSet(PlayerButton.Fire) || combat.MeleeRecovering);
            bool facing = !Dodging && (WeaponFacing || attackingWithAxe ||
                (combat.HasGun && input.Buttons.IsSet(PlayerButton.Fire)));
            bool running = !Crouching && !facing && !Dodging && input.Move.sqrMagnitude > 0.01f &&
                input.Buttons.IsSet(PlayerButton.Run) && Stamina >= runDrain * Runner.DeltaTime;
            if (running) SpendStamina(runDrain * Runner.DeltaTime);
            if (combat != null && combat.MeleeRecovering)
                RecoveryTimer = TickTimer.CreateFromSeconds(Runner, recoveryDelay);
            if (RecoveryTimer.ExpiredOrNotRunning(Runner) && !running && !Dodging)
                Stamina = Mathf.Min(100f, Stamina + regeneration * (HasLevel(Networking.OperatorClass.Scout, 3) ? 1.25f : 1f) * Runner.DeltaTime);
            motor.maxSpeed = Dodging ? dodgeSpeed : Crouching ? crouchSpeed : running ? runSpeed : walkSpeed;
            motor.acceleration = Dodging ? 150f : 45f;
            motor.braking = 25f;
            if (PressedButtons.IsSet(PlayerButton.Jump) && !Crouching && !Dodging) motor.Jump();
            var previousRotation = transform.rotation;
            motor.Move(Dodging ? DodgeDirection : direction);
            if (facing)
                transform.rotation = Quaternion.RotateTowards(previousRotation, Quaternion.Euler(0, input.Yaw, 0),
                    720f * Runner.DeltaTime);
            // Give the rendered root a tick to catch up before showing a shot at the end of a turn.
            FireAligned = facing && Mathf.Abs(Mathf.DeltaAngle(previousRotation.eulerAngles.y, input.Yaw)) <= 0.75f;
        }

        public void ClearFireRequest() => FireBuffer = default;

        public bool SpendStamina(float amount)
        {
            if (amount < 0) return false;
            RecoveryTimer = TickTimer.CreateFromSeconds(Runner, recoveryDelay);
            if (Stamina < amount) return false;
            Stamina = Mathf.Max(0, Stamina - amount);
            return true;
        }

        private bool CanStand()
        {
            var feet = transform.position;
            return !Physics.CheckCapsule(feet + Vector3.up * 1.1f, feet + Vector3.up * 1.55f,
                0.27f, environmentMask, QueryTriggerInteraction.Ignore);
        }

        private void ApplyCapsule()
        {
            capsule.height = (vitals != null && !vitals.Alive) ? 0.72f : Crouching ? 1.05f : 1.8f;
            capsule.center = Vector3.up * (capsule.height * 0.5f);
        }

        public override void Render()
        {
            if (capsule != null) ApplyCapsule();
        }
    }
}
