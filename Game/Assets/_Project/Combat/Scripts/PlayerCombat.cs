using Fusion;
using LineaDeRuptura.Equipment;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public sealed class PlayerCombat : NetworkBehaviour
    {
        [SerializeField] private LayerMask hitMask = 513;
        [Networked] public WeaponId Weapon0 { get; set; }
        [Networked] public WeaponId Weapon1 { get; set; }
        [Networked] public int Magazine0 { get; set; }
        [Networked] public int Magazine1 { get; set; }
        [Networked] public int Reserve0 { get; set; }
        [Networked] public int Reserve1 { get; set; }
        [Networked] public int EquippedSlot { get; set; }
        [Networked] public int ShotSerial { get; set; }
        [Networked] public int MeleeSerial { get; set; }
        [Networked] public NetworkBool MeleeExhausted { get; set; }
        [Networked] public Vector3 ImpactPoint { get; set; }
        [Networked] public NetworkBool HitConfirmed { get; set; }
        [Networked] private TickTimer ReloadTimer { get; set; }
        [Networked] private TickTimer AttackTimer { get; set; }
        [Networked] private TickTimer MeleeImpactTimer { get; set; }
        [Networked] private float MeleeDamage { get; set; }
        [Networked] private float MeleeYaw { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private PlayerMotor motor;
        private PlayerVitals vitals;
        private MissionDirector mission;
        public bool Reloading => !ReloadTimer.ExpiredOrNotRunning(Runner);
        public bool MeleeRecovering => Equipped.Id == WeaponId.Machete && !AttackTimer.ExpiredOrNotRunning(Runner);
        public WeaponState Equipped => Loadout.Equipped;
        public LoadoutState Loadout => new LoadoutState
        {
            Slot0 = new WeaponState(Weapon0, Magazine0, Reserve0),
            Slot1 = new WeaponState(Weapon1, Magazine1, Reserve1), EquippedSlot = EquippedSlot
        };

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            vitals = GetComponent<PlayerVitals>();
            mission = FindFirstObjectByType<MissionDirector>();
            if (HasStateAuthority) RestoreLoadout(LoadoutRules.CreateInitial());
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || !vitals.Alive || !GetInput<PlayerCommand>(out var input)) return;
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (mission != null && mission.Finished) return;
            var loadout = Loadout;
            if (MeleeImpactTimer.IsRunning && MeleeImpactTimer.Expired(Runner))
            {
                MeleeImpactTimer = default;
                Melee(MeleeDamage, MeleeYaw);
            }
            bool switching = pressed.IsSet(PlayerButton.Slot0) || pressed.IsSet(PlayerButton.Slot1);
            if (switching)
            {
                LoadoutRules.TryEquip(ref loadout, pressed.IsSet(PlayerButton.Slot0) ? 0 : 1);
                ReloadTimer = default;
                MeleeImpactTimer = default;
                RestoreLoadout(loadout);
            }
            if (motor.Dodging) ReloadTimer = default;
            if (ReloadTimer.IsRunning && ReloadTimer.Expired(Runner))
            {
                LoadoutRules.Reload(ref loadout, Capacity(loadout.Equipped.Id));
                RestoreLoadout(loadout);
                ReloadTimer = default;
            }
            if (pressed.IsSet(PlayerButton.Reload) && !Reloading && loadout.Equipped.Reserve > 0 &&
                loadout.Equipped.Magazine < Capacity(loadout.Equipped.Id))
                ReloadTimer = TickTimer.CreateFromSeconds(Runner, loadout.Equipped.Id == WeaponId.Rifle ? 2.1f : 1.4f);
            if (pressed.IsSet(PlayerButton.Interact) && mission != null)
            {
                mission.TryInteract(this);
                loadout = Loadout;
            }
            if (!input.Buttons.IsSet(PlayerButton.Fire) || Reloading || vitals.Healing || motor.Dodging ||
                !AttackTimer.ExpiredOrNotRunning(Runner)) return;
            if (loadout.Equipped.Id == WeaponId.Machete)
            {
                bool rested = motor.SpendStamina(18);
                MeleeExhausted = !rested;
                AttackTimer = TickTimer.CreateFromSeconds(Runner, rested ? 0.9f : 1.3f);
                MeleeImpactTimer = TickTimer.CreateFromSeconds(Runner, rested ? 0.27f : 0.4f);
                MeleeDamage = rested ? 30 : 14;
                MeleeYaw = input.Yaw;
                MeleeSerial++;
            }
            else if (LoadoutRules.TryConsumeRound(ref loadout))
            {
                RestoreLoadout(loadout);
                AttackTimer = TickTimer.CreateFromSeconds(Runner, loadout.Equipped.Id == WeaponId.Rifle ? 0.14f : 0.32f);
                Shoot(input, loadout.Equipped.Id == WeaponId.Rifle ? 24 : 28);
            }
        }

        private void Shoot(PlayerCommand input, float damage)
        {
            ShotSerial++;
            var direction = Quaternion.Euler(input.Pitch, input.Yaw, 0) * Vector3.forward;
            var origin = transform.position + Vector3.up * (motor.Crouching ? 0.9f : 1.5f);
            var cameraOrigin = Vector3.Distance(input.AimOrigin, origin) < 5 ? input.AimOrigin : origin;
            Vector3 target = cameraOrigin + direction * 70;
            if (Physics.Raycast(cameraOrigin, direction, out var sight, 70, hitMask, QueryTriggerInteraction.Ignore))
                target = sight.point;
            var muzzle = origin + transform.forward * 0.4f;
            if (Physics.Linecast(origin, muzzle, out var obstruction, hitMask, QueryTriggerInteraction.Ignore))
            {
                ImpactPoint = obstruction.point;
                HitConfirmed = false;
                return;
            }
            var ray = target - muzzle;
            ImpactPoint = target;
            HitConfirmed = false;
            if (Physics.Raycast(muzzle, ray.normalized, out var hit, ray.magnitude + 0.1f, hitMask, QueryTriggerInteraction.Ignore))
            {
                ImpactPoint = hit.point;
                var enemy = hit.collider.GetComponentInParent<EnemyAgent>();
                if (enemy != null) { enemy.TakeDamage(damage); HitConfirmed = true; }
            }
        }

        private void Melee(float damage, float yaw)
        {
            var center = transform.position + Vector3.up;
            var forward = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            var hit = new System.Collections.Generic.HashSet<EnemyAgent>();
            foreach (var collider in Physics.OverlapSphere(center + forward * 0.8f, 1.15f, 1 << 9, QueryTriggerInteraction.Ignore))
            {
                var enemy = collider.GetComponentInParent<EnemyAgent>();
                if (enemy == null || !hit.Add(enemy)) continue;
                if (!Physics.Linecast(center, enemy.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore))
                    enemy.TakeDamage(damage, interruptAttack: true);
            }
        }

        public void RestoreLoadout(LoadoutState state)
        {
            if (!HasStateAuthority) return;
            Weapon0 = state.Slot0.Id; Magazine0 = state.Slot0.Magazine; Reserve0 = state.Slot0.Reserve;
            Weapon1 = state.Slot1.Id; Magazine1 = state.Slot1.Magazine; Reserve1 = state.Slot1.Reserve;
            EquippedSlot = state.EquippedSlot;
            ReloadTimer = default;
        }

        public static int Capacity(WeaponId id) => id == WeaponId.Rifle ? 30 : id == WeaponId.Pistol ? 12 : 0;

        public void ResetActions()
        {
            if (!HasStateAuthority) return;
            ReloadTimer = AttackTimer = MeleeImpactTimer = default;
        }
    }
}
