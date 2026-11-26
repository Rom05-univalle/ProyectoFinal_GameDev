using Fusion;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class PlayerVitals : NetworkBehaviour
    {
        [SerializeField] private float healAmount = 45;
        [SerializeField] private float healDuration = 2;
        [SerializeField] private float dodgeDamageMultiplier = 0.6f;
        [Networked] public float Health { get; set; }
        [Networked] public int Medkits { get; set; }
        [Networked] public int HealCompleteSerial { get; private set; }
        [Networked] private TickTimer HealTimer { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private PlayerMotor motor;
        private Missions.MissionDirector mission;
        [Networked] public int PreviousCheckpointAward { get; set; }
        [Networked] public int DownPoints { get; private set; }
        [Networked] public PlayerRef AssistedPlayer { get; private set; }
        [Networked] public TickTimer AssistTimer { get; private set; }
        public float AssistDuration => motor.HasLevel(Networking.OperatorClass.Medic, 4) ? 2.5f : 5f;
        public bool Assisting => !AssistTimer.ExpiredOrNotRunning(Runner);
        public float AssistRemaining => AssistTimer.RemainingTime(Runner) ?? 0f;

        public bool BeingAssisted(out float remaining)
        {
            remaining = 0f;
            if (Runner == null || Object == null || !Object.IsValid || Alive) return false;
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

        public PlayerVitals NearbyCasualty()
        {
            PlayerVitals nearest = null;
            float best = 2.5f * 2.5f;
            foreach (var player in Runner.ActivePlayers)
            {
                if (!Runner.TryGetPlayerObject(player, out var obj) || obj == Object) continue;
                var target = obj.GetComponent<PlayerVitals>();
                if (target == null || target.Alive) continue;
                float distance = (target.transform.position - transform.position).sqrMagnitude;
                if (distance > best || Physics.Linecast(transform.position + Vector3.up,
                        target.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore)) continue;
                best = distance;
                nearest = target;
            }
            return nearest;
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
                AssistTimer = default;
            }
        }
        public bool Alive => Health > 0;
        public bool Healing => !HealTimer.ExpiredOrNotRunning(Runner);

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            mission = FindAnyObjectByType<Missions.MissionDirector>();
            if (HasStateAuthority) Health = 100;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || !Alive || !GetInput<PlayerCommand>(out var input)) return;
            if (mission != null && mission.Object != null && mission.Object.IsValid && mission.Finished) return;
            Assist(input);
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (Healing && (input.Buttons.IsSet(PlayerButton.Fire) || pressed.IsSet(PlayerButton.Dodge)))
                HealTimer = default;
            if (pressed.IsSet(PlayerButton.Heal) && Medkits > 0 && Health < 100 && !Healing && !Assisting)
                HealTimer = TickTimer.CreateFromSeconds(Runner, motor.HasLevel(Networking.OperatorClass.Medic, 2) ? 1.5f : healDuration);
            if (HealTimer.IsRunning && HealTimer.Expired(Runner))
            {
                Health = Mathf.Min(100, Health + (motor.HasLevel(Networking.OperatorClass.Medic, 4) ? 70 : motor.HasLevel(Networking.OperatorClass.Medic, 3) ? 60 : healAmount));
                Medkits--;
                HealCompleteSerial++;
                HealTimer = default;
            }
        }

        public void TakeDamage(float amount)
        {
            if (!HasStateAuthority || !Alive || amount <= 0) return;
            HealTimer = default;
            AssistTimer = default;
            Health = Mathf.Max(0, Health - amount * (motor.Dodging ? dodgeDamageMultiplier : 1));
            if (!Alive && mission != null && mission.Object != null && mission.Object.IsValid) DownPoints = mission.StagePoints;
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
            AssistTimer = default;
            DownPoints = 0;
            Health = Mathf.Clamp(health, 1, 100);
            Medkits = Mathf.Clamp(kits, 0, 2);
            HealTimer = default;
        }
    }
}
