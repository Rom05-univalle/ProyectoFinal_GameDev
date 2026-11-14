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
        public bool Alive => Health > 0;
        public bool Healing => !HealTimer.ExpiredOrNotRunning(Runner);

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            if (HasStateAuthority) Health = 100;
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || !Alive || !GetInput<PlayerCommand>(out var input)) return;
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (Healing && (input.Buttons.IsSet(PlayerButton.Fire) || pressed.IsSet(PlayerButton.Dodge)))
                HealTimer = default;
            if (pressed.IsSet(PlayerButton.Heal) && Medkits > 0 && Health < 100 && !Healing)
                HealTimer = TickTimer.CreateFromSeconds(Runner, healDuration);
            if (HealTimer.IsRunning && HealTimer.Expired(Runner))
            {
                Health = Mathf.Min(100, Health + healAmount);
                Medkits--;
                HealCompleteSerial++;
                HealTimer = default;
            }
        }

        public void TakeDamage(float amount)
        {
            if (!HasStateAuthority || !Alive || amount <= 0) return;
            HealTimer = default;
            Health = Mathf.Max(0, Health - amount * (motor.Dodging ? dodgeDamageMultiplier : 1));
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
            Health = Mathf.Clamp(health, 1, 100);
            Medkits = Mathf.Clamp(kits, 0, 2);
            HealTimer = default;
        }
    }
}
