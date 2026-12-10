using Fusion;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class PlayerVitals : NetworkBehaviour
    {
        [SerializeField] private float healAmount = 60;
        [SerializeField] private float healDuration = 2;
        [SerializeField] private float bleedoutDuration = 60f;
        [SerializeField] private float dodgeDamageMultiplier = 0.6f;
        [Networked] public float Health { get; set; }
        [Networked] public Vector3 DamageDirection { get; private set; }
        [Networked] public int Medkits { get; set; }
        [Networked] public float BleedoutRemaining { get; set; }
        [Networked] public NetworkBool Eliminated { get; set; }
        [Networked] public int HealCompleteSerial { get; private set; }
        [Networked] private TickTimer HealTimer { get; set; }
        [Networked] private TickTimer ReviveGraceTimer { get; set; }
        [Networked] public PlayerRef HealingTarget { get; private set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private PlayerMotor motor;
        private Missions.MissionDirector mission;
        internal int MissionStartMedkits { get; set; }
        internal float MissionStartHealth { get; set; } = 100f;
        [Networked] public int PreviousCheckpointAward { get; set; }
        [Networked] public int DownPoints { get; private set; }
        [Networked] public PlayerRef AssistedPlayer { get; private set; }
        [Networked] public TickTimer AssistTimer { get; set; }
        public float AssistDuration => motor.HasLevel(Networking.OperatorClass.Medic, 4) ? 2.5f : 5f;
        public bool Assisting => !AssistTimer.ExpiredOrNotRunning(Runner);
        public float AssistRemaining => AssistTimer.RemainingTime(Runner) ?? 0f;
        public float AssistProgress => Assisting ? Mathf.Clamp01(1f - AssistRemaining / Mathf.Max(0.01f, AssistDuration)) : 0f;
        public bool Alive => Health > 0;
        public bool Downed => !Alive && !Eliminated;
        public bool Dead => !Alive && Eliminated;
        public bool Healing => !HealTimer.ExpiredOrNotRunning(Runner);
        public bool HealingAlly => Healing && HealingTarget != PlayerRef.None;
        public float HealDuration => motor != null && motor.HasLevel(Networking.OperatorClass.Medic, 2) ? 1.5f : healDuration;
        public float HealRemaining => HealTimer.RemainingTime(Runner) ?? 0f;
        public float HealProgress => Healing ? Mathf.Clamp01(1f - HealRemaining / Mathf.Max(0.01f, HealDuration)) : 0f;

        public bool BeingAssisted(out float remaining)
        {
            remaining = 0f;
            if (Runner == null || Object == null || !Object.IsValid || !Downed) return false;
            var self = Object.InputAuthority;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || obj == Object) continue;
                var helper = obj.GetComponent<PlayerVitals>();
                if (helper == null || !helper.Alive || !helper.Assisting || helper.AssistedPlayer != self) continue;
                remaining = helper.AssistRemaining;
                return true;
            }
            return false;
        }

        public bool BeingHealedByAlly(out string healerName, out float remaining)
        {
            healerName = null;
            remaining = 0f;
            if (Runner == null || Object == null || !Object.IsValid || !Alive) return false;
            var self = Object.InputAuthority;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || obj == Object) continue;
                var helper = obj.GetComponent<PlayerVitals>();
                if (helper == null || !helper.Alive || !helper.HealingAlly || helper.HealingTarget != self) continue;
                var helperMotor = obj.GetComponent<PlayerMotor>();
                string raw = helperMotor != null ? helperMotor.DisplayName.ToString() : "";
                healerName = string.IsNullOrWhiteSpace(raw) ? "Un compañero" : raw;
                remaining = helper.HealRemaining;
                return true;
            }
            return false;
        }

        public PlayerVitals NearbyCasualty()
        {
            PlayerVitals nearest = null;
            float best = 2.5f * 2.5f;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || obj == Object) continue;
                var target = obj.GetComponent<PlayerVitals>();
                if (target == null || !target.Downed) continue;
                float distance = (target.transform.position - transform.position).sqrMagnitude;
                if (distance > best || Physics.Linecast(transform.position + Vector3.up,
                        target.transform.position + Vector3.up * 0.6f, 1, QueryTriggerInteraction.Ignore)) continue;
                best = distance;
                nearest = target;
            }
            return nearest;
        }

        public PlayerVitals NearbyInjuredAlly()
        {
            PlayerVitals bestTarget = null;
            float bestScore = float.MinValue;
            var look = motor != null
                ? Quaternion.Euler(0f, motor.ViewYaw, 0f) * Vector3.forward
                : transform.forward;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || obj == Object) continue;
                var target = obj.GetComponent<PlayerVitals>();
                if (target == null || !target.Alive || target.Health >= 99.5f) continue;
                var delta = target.transform.position - transform.position;
                float distSq = delta.sqrMagnitude;
                if (distSq > 2.6f * 2.6f) continue;
                if (Physics.Linecast(transform.position + Vector3.up,
                        target.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore)) continue;
                var horiz = new Vector3(delta.x, 0f, delta.z);
                float facing = horiz.sqrMagnitude > 0.01f ? Vector3.Dot(look, horiz.normalized) : 1f;
                float score = facing * 2.5f - Mathf.Sqrt(distSq);
                if (score > bestScore)
                {
                    bestScore = score;
                    bestTarget = target;
                }
            }
            return bestTarget;
        }

        private void Assist(PlayerCommand input)
        {
            var target = input.Buttons.IsSet(PlayerButton.Assist) && !input.Buttons.IsSet(PlayerButton.Fire) &&
                !motor.Dodging && !Healing ? NearbyCasualty() : null;
            if (target == null) { AssistTimer = default; return; }
            var id = target.Object.InputAuthority;
            if (!AssistTimer.IsRunning || AssistedPlayer != id)
            {
                AssistedPlayer = id;
                AssistTimer = TickTimer.CreateFromSeconds(Runner, AssistDuration);
            }
            else if (AssistTimer.Expired(Runner))
            {
                target.Restore(35, target.Medkits);
                target.ReviveGraceTimer = TickTimer.CreateFromSeconds(Runner, 1.8f);
                if (mission != null) mission.RecordTreatment(revived: true);
                AssistTimer = default;
            }
        }

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            mission = FindAnyObjectByType<Missions.MissionDirector>();
            if (HasStateAuthority)
            {
                Health = 100;
                Eliminated = false;
                BleedoutRemaining = 0f;
                HealingTarget = PlayerRef.None;
            }
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority) return;
            if (mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished) return;
            if (!Alive)
            {
                // Pause bleedout while a teammate is actively reviving so a player never dies mid-revive.
                if (!Eliminated && !BeingAssisted(out _))
                {
                    BleedoutRemaining = Mathf.Max(0f, BleedoutRemaining - Runner.DeltaTime);
                    if (BleedoutRemaining <= 0f)
                        Eliminated = true;
                }
                return;
            }
            if (!GetInput<PlayerCommand>(out var input)) return;
            Assist(input);
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (Healing && (input.Buttons.IsSet(PlayerButton.Fire) || pressed.IsSet(PlayerButton.Dodge)))
            {
                HealTimer = default;
                HealingTarget = PlayerRef.None;
            }
            if (Healing && HealingTarget != PlayerRef.None)
            {
                if (!Runner.TryGetPlayerObject(HealingTarget, out var allyObj) ||
                    allyObj.GetComponent<PlayerVitals>() is not { Alive: true } allyV ||
                    allyV.Health >= 99.5f ||
                    (allyObj.transform.position - transform.position).sqrMagnitude > 3.2f * 3.2f)
                {
                    HealTimer = default;
                    HealingTarget = PlayerRef.None;
                }
            }
            if (Medkits > 0 && !Healing && !Assisting)
            {
                float duration = HealDuration;
                if (pressed.IsSet(PlayerButton.HealAlly))
                {
                    var ally = NearbyInjuredAlly();
                    if (ally != null)
                    {
                        HealingTarget = ally.Object.InputAuthority;
                        HealTimer = TickTimer.CreateFromSeconds(Runner, duration);
                    }
                }
                else if (pressed.IsSet(PlayerButton.Heal))
                {
                    if (Health < 100f)
                    {
                        HealingTarget = PlayerRef.None;
                        HealTimer = TickTimer.CreateFromSeconds(Runner, duration);
                    }
                    else
                    {
                        var ally = NearbyInjuredAlly();
                        if (ally != null)
                        {
                            HealingTarget = ally.Object.InputAuthority;
                            HealTimer = TickTimer.CreateFromSeconds(Runner, duration);
                        }
                    }
                }
            }
            if (HealTimer.IsRunning && HealTimer.Expired(Runner))
            {
                float restored = motor.HasLevel(Networking.OperatorClass.Medic, 4) ? 90f :
                    motor.HasLevel(Networking.OperatorClass.Medic, 3) ? 75f : healAmount;
                if (HealingTarget != PlayerRef.None &&
                    Runner.TryGetPlayerObject(HealingTarget, out var allyObj) &&
                    allyObj.GetComponent<PlayerVitals>() is { Alive: true } allyV)
                {
                    float allyRestore = motor.Operator == Networking.OperatorClass.Medic
                        ? Mathf.Min(100f, restored + 15f)
                        : restored;
                    allyV.ReceiveHeal(allyRestore);
                }
                else
                {
                    Health = Mathf.Min(100f, Health + restored);
                }
                Medkits--;
                HealCompleteSerial++;
                if (mission != null) mission.RecordTreatment(revived: false);
                HealTimer = default;
                HealingTarget = PlayerRef.None;
            }
        }

        public void ReceiveHeal(float amount)
        {
            if (!HasStateAuthority || !Alive || amount <= 0f) return;
            Health = Mathf.Min(100f, Health + amount);
        }

        public void TakeDamage(float amount, Vector3 direction = default)
        {
            if (!HasStateAuthority || !Alive || amount <= 0) return;
            if (!ReviveGraceTimer.ExpiredOrNotRunning(Runner)) return;
            if (mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished) return;
            if (motor != null && motor.DodgeInvulnerable) return;
            DamageDirection = direction.normalized;
            HealTimer = default;
            HealingTarget = PlayerRef.None;
            AssistTimer = default;
            Health = Mathf.Max(0, Health - amount * (motor.Dodging ? dodgeDamageMultiplier : 1));
            if (!Alive)
            {
                Eliminated = false;
                BleedoutRemaining = bleedoutDuration;
                if (mission != null && mission.Object != null && mission.Object.IsValid) DownPoints = mission.StagePoints;
            }
        }

        public bool TryAddMedkit()
        {
            if (!HasStateAuthority || Medkits >= 2) return false;
            Medkits++;
            return true;
        }

        public void Restore(float health, int kits)
        {
            if (!HasStateAuthority) return;
            ReviveGraceTimer = default;
            AssistTimer = default;
            DownPoints = 0;
            Eliminated = false;
            BleedoutRemaining = 0f;
            Health = Mathf.Clamp(health, 1, 100);
            Medkits = Mathf.Clamp(kits, 0, 2);
            HealTimer = default;
            HealingTarget = PlayerRef.None;
        }
    }
}
