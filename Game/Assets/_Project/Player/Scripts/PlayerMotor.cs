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
        [SerializeField] private float dodgeSpeed = 8.6f;
        [SerializeField] private float dodgeDuration = 0.58f;
        [SerializeField] private float dodgeIFrameDuration = 0.26f;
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
        [Networked] public int FailedDodgeSerial { get; private set; }
        [Networked] public NetworkBool Crouching { get; set; }
        [Networked] public NetworkBool Aiming { get; set; }
        [Networked] public float ViewYaw { get; set; }
        [Networked] public float ViewPitch { get; set; }
        [Networked] public TickTimer DodgeTimer { get; set; }
        [Networked] private TickTimer RecoveryTimer { get; set; }
        [Networked] private TickTimer DodgeCooldown { get; set; }
        [Networked] private TickTimer FireBuffer { get; set; }
        [Networked] private TickTimer JumpLockTimer { get; set; }
        [Networked] public NetworkBool OnSlopeGround { get; private set; }
        [Networked] private Vector3 DodgeDirection { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private NetworkCharacterController motor;
        private CharacterController capsule;
        private Combat.PlayerVitals vitals;
        private Combat.PlayerCombat combat;
        private Combat.GrenadeAbility grenades;
        private Missions.MissionDirector mission;
        private Vector3 introAnchorPos;
        private Quaternion introAnchorRot;
        private bool introAnchored;
        public PlayerCommand Command { get; private set; }
        public NetworkButtons PressedButtons { get; private set; }
        public bool FireAligned { get; private set; }
        public bool Dodging => !DodgeTimer.ExpiredOrNotRunning(Runner);
        public float DodgeElapsed => Dodging ? Mathf.Max(0f, dodgeDuration - (DodgeTimer.RemainingTime(Runner) ?? 0f)) : 0f;
        public float DodgeProgress => Dodging ? Mathf.Clamp01(DodgeElapsed / Mathf.Max(0.01f, dodgeDuration)) : 0f;
        public bool DodgeInvulnerable => Dodging && DodgeElapsed <= dodgeIFrameDuration;
        public bool Jumping => !JumpLockTimer.ExpiredOrNotRunning(Runner);
        public LayerMask EnvironmentMask => environmentMask;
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
            introAnchorPos = transform.position;
            introAnchorRot = transform.rotation;
            introAnchored = false;
            if (HasStateAuthority) Stamina = 100f;
        }

        public override void FixedUpdateNetwork()
        {
            if (!GetInput<PlayerCommand>(out var input)) return;
            Command = input;
            PressedButtons = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (UI.CinematicPresenter.ActiveIntro)
            {
                introAnchored = true;
                Aiming = false;
                Crouching = false;
                FireBuffer = default;
                FireAligned = false;
                motor.Velocity = Vector3.zero;
                motor.Teleport(introAnchorPos, introAnchorRot);
                return;
            }
            if (introAnchored)
            {
                introAnchored = false;
                motor.Velocity = Vector3.zero;
                motor.Teleport(introAnchorPos, introAnchorRot);
                return;
            }
            if (mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished)
            {
                Aiming = false;
                Crouching = false;
                FireBuffer = default;
                FireAligned = false;
                DodgeTimer = default;
                JumpLockTimer = default;
                motor.Velocity = Vector3.zero;
                motor.Move(Vector3.zero);
                return;
            }
            if (vitals != null && !vitals.Alive)
            {
                Aiming = false;
                Crouching = false;
                FireBuffer = default;
                FireAligned = false;
                motor.Move(Vector3.zero);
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
            bool wasOnGround = motor.Grounded || OnSlopeGround;
            if (PressedButtons.IsSet(PlayerButton.Dodge) &&
                DodgeCooldown.ExpiredOrNotRunning(Runner) && wasOnGround)
            {
                if (Stamina >= rollCost)
                {
                    SpendStamina(rollCost);
                    DodgeTimer = TickTimer.CreateFromSeconds(Runner, dodgeDuration);
                    DodgeCooldown = TickTimer.CreateFromSeconds(Runner, 0.85f);
                    DodgeDirection = direction.sqrMagnitude > 0.01f ? direction.normalized : transform.forward;
                }
                else if (HasStateAuthority)
                    FailedDodgeSerial++;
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
            else if (PressedButtons.IsSet(PlayerButton.Fire) || combat.HasPendingShot)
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
            motor.maxSpeed = Dodging
                ? dodgeSpeed * Mathf.SmoothStep(1f, 0.55f, Mathf.InverseLerp(0.52f, 1f, DodgeProgress))
                : Crouching ? crouchSpeed : running ? runSpeed : walkSpeed;
            motor.acceleration = Dodging ? 180f : 45f;
            motor.braking = 25f;

            bool jumpTriggered = false;
            if (PressedButtons.IsSet(PlayerButton.Jump) && !Crouching && !Dodging && wasOnGround)
            {
                // Clear any residual downward or slope-climb velocity so every jump gets a clean arc.
                var preJumpVel = motor.Velocity;
                if (preJumpVel.y != 0f)
                {
                    preJumpVel.y = 0f;
                    motor.Velocity = preJumpVel;
                }
                motor.Jump(ignoreGrounded: true);
                JumpLockTimer = TickTimer.CreateFromSeconds(Runner, 0.22f);
                jumpTriggered = true;
            }
            else if (!Jumping && wasOnGround && motor.Velocity.y > 0f)
            {
                // NetworkCharacterController computes Velocity from frame displacement, which turns
                // uphill ramp climbing (+1.8 m/s at sprint) into upward launch velocity on the next tick.
                // Zero non-jump upward velocity while grounded so sprinting up stairs never launches off the ramp.
                var groundedVel = motor.Velocity;
                groundedVel.y = 0f;
                motor.Velocity = groundedVel;
            }

            var previousRotation = transform.rotation;
            motor.Move(Dodging ? DodgeDirection : direction);

            // Stick smoothly to downward slopes/stairs when running down without jumping so
            // CharacterController does not hover above the incline and trigger false fall animations.
            if (!jumpTriggered && !Jumping && wasOnGround && !motor.Grounded && capsule != null && capsule.enabled)
            {
                if (Physics.SphereCast(transform.position + Vector3.up * 0.34f, 0.24f, Vector3.down,
                        out var slopeHit, 0.66f, environmentMask, QueryTriggerInteraction.Ignore) &&
                    slopeHit.normal.y >= 0.68f)
                {
                    float gap = slopeHit.distance - 0.10f;
                    if (gap >= -0.02f && gap <= 0.26f)
                    {
                        capsule.Move(Vector3.down * (Mathf.Max(0f, gap) + 0.04f));
                        if (capsule.isGrounded)
                            motor.Grounded = true;
                    }
                }
            }
            // Clear spurious positive vertical velocity generated by uphill ramp/stepOffset displacement
            // so neither the next tick nor Render() treats stair climbing as an upward jump.
            if (!jumpTriggered && !Jumping && motor.Grounded && motor.Velocity.y > 0f)
            {
                var settledVel = motor.Velocity;
                settledVel.y = 0f;
                motor.Velocity = settledVel;
            }
            OnSlopeGround = motor.Grounded;

            if (Dodging && DodgeDirection.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(previousRotation, Quaternion.LookRotation(DodgeDirection),
                    1440f * Runner.DeltaTime);
            else if (facing)
                transform.rotation = Quaternion.RotateTowards(previousRotation, Quaternion.Euler(0, input.Yaw, 0),
                    720f * Runner.DeltaTime);
            // Check the pose after rotating this tick so tracking a moving target preserves cadence.
            FireAligned = facing && Mathf.Abs(Mathf.DeltaAngle(transform.eulerAngles.y, input.Yaw)) <= 4f;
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
            capsule.height = Crouching ? 1.05f : 1.8f;
            capsule.center = Vector3.up * (capsule.height * 0.5f);
        }

        public override void Render()
        {
            if (capsule != null) ApplyCapsule();
        }
    }
}
