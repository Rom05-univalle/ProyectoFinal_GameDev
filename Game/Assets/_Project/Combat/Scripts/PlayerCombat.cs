using Fusion;
using LineaDeRuptura.Equipment;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public enum CombatImpact { None, Surface, Body, Head }
    public enum InteractionResult { None, Panel, Supply, Pickup }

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
        [Networked] public int FieldCrates { get; set; }
        [Networked] public NetworkBool MeleeExhausted { get; set; }
        [Networked] public Vector3 ImpactPoint { get; set; }
        [Networked] public Vector3 AimPoint { get; set; }
        [Networked] public Vector3 ShotOrigin { get; set; }
        [Networked] public WeaponId LastShotWeapon { get; private set; }
        [Networked] public WeaponId LastMeleeWeapon { get; private set; }
        [Networked] public NetworkBool ShotKilled { get; private set; }
        [Networked] public NetworkBool MeleeKilled { get; private set; }
        [Networked] public CombatImpact ShotImpact { get; private set; }
        [Networked] public CombatImpact MeleeImpact { get; private set; }
        [Networked] public Vector3 MeleeContactPoint { get; private set; }
        [Networked] public int MeleeContactSerial { get; private set; }
        [Networked] public int ReloadCompleteSerial { get; private set; }
        [Networked] public WeaponId LastReloadWeapon { get; private set; }
        [Networked] public int DryFireSerial { get; private set; }
        [Networked] public int InteractionSerial { get; private set; }
        [Networked] public InteractionResult LastInteraction { get; private set; }
        [Networked] public int DeploySerial { get; private set; }
        [Networked] private TickTimer ReloadTimer { get; set; }
        [Networked] private int LastFirePress { get; set; }
        [Networked] private TickTimer PendingShot { get; set; }
        [Networked] private TickTimer AttackTimer { get; set; }
        [Networked] private TickTimer MeleeImpactTimer { get; set; }
        [Networked] private float MeleeDamage { get; set; }
        [Networked] private float MeleeYaw { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private PlayerMotor motor;
        private PlayerVitals vitals;
        private GrenadeAbility grenades;
        private MissionDirector mission;
        private bool hasMissionCarryover;
        private LoadoutState missionCarryoverLoadout;
        private int missionCarryoverCrates;
        public bool Reloading => !ReloadTimer.ExpiredOrNotRunning(Runner);
        public float ReloadRemaining => ReloadTimer.RemainingTime(Runner) ?? 0;
        public bool MeleeRecovering => LoadoutRules.IsMelee(Equipped.Id) && !AttackTimer.ExpiredOrNotRunning(Runner);
        public bool HasPendingShot => !PendingShot.ExpiredOrNotRunning(Runner);
        public bool HasGun => LoadoutRules.IsFirearm(Equipped.Id);
        public bool GunRecovering => HasGun && !AttackTimer.ExpiredOrNotRunning(Runner);
        public WeaponState Equipped => Loadout.Equipped;
        public Vector3 MuzzleOrigin => transform.TransformPoint(new Vector3(0.20f,
            motor.Crouching ? 0.98f : 1.43f, Equipped.Id == WeaponId.Rifle ? 0.74f : 0.55f));
        public LoadoutState Loadout => new LoadoutState
        {
            Slot0 = new WeaponState(Weapon0, Magazine0, Reserve0),
            Slot1 = new WeaponState(Weapon1, Magazine1, Reserve1), EquippedSlot = EquippedSlot
        };

        public override void Spawned()
        {
            motor = GetComponent<PlayerMotor>();
            vitals = GetComponent<PlayerVitals>();
            grenades = GetComponent<GrenadeAbility>();
            mission = FindAnyObjectByType<MissionDirector>();
            if (HasStateAuthority)
            {
                RestoreLoadout(CreateInitialLoadout());
                FieldCrates = InitialCrates;
            }
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || !vitals.Alive || !GetInput<PlayerCommand>(out var input)) return;
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (mission != null && (mission.Object == null || !mission.Object.IsValid || mission.Finished)) return;
            var loadout = Loadout;
            if (MeleeImpactTimer.IsRunning && MeleeImpactTimer.Expired(Runner))
            {
                MeleeImpactTimer = default;
                Melee(MeleeDamage, MeleeYaw, loadout.Equipped.Id);
            }
            bool newPress = input.FirePressSerial != LastFirePress;
            LastFirePress = input.FirePressSerial;
            bool switching = pressed.IsSet(PlayerButton.Slot0) || pressed.IsSet(PlayerButton.Slot1);
            bool grenadeAction = grenades.ReadThrow(input, switching || vitals.Healing || vitals.Assisting || motor.Dodging ||
                Reloading || !AttackTimer.ExpiredOrNotRunning(Runner) || pressed.IsSet(PlayerButton.Reload) ||
                pressed.IsSet(PlayerButton.Heal) || pressed.IsSet(PlayerButton.Dodge));
            if (grenadeAction || switching || Reloading || vitals.Healing || vitals.Assisting || motor.Dodging ||
                pressed.IsSet(PlayerButton.Reload))
                PendingShot = default;
            else if (newPress && HasGun)
                PendingShot = TickTimer.CreateFromSeconds(Runner, .40f);
            if (grenadeAction)
            {
                motor.ClearFireRequest();
                return;
            }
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
                if (LoadoutRules.Reload(ref loadout, Capacity(loadout.Equipped.Id)) > 0)
                {
                    LastReloadWeapon = loadout.Equipped.Id;
                    ReloadCompleteSerial++;
                }
                RestoreLoadout(loadout);
                ReloadTimer = default;
            }
            if (pressed.IsSet(PlayerButton.Interact) && mission != null && vitals.NearbyCasualty() == null)
            {
                var result = mission.TryInteract(this);
                if (result != InteractionResult.None)
                {
                    LastInteraction = result;
                    InteractionSerial++;
                }
                loadout = Loadout;
            }
            bool canReload = !Reloading && !vitals.Healing && !vitals.Assisting && !motor.Dodging &&
                HasGun && loadout.Equipped.Reserve > 0;
            bool wantsReload = (pressed.IsSet(PlayerButton.Reload) && loadout.Equipped.Magazine < Capacity(loadout.Equipped.Id)) ||
                (loadout.Equipped.Magazine == 0 && AttackTimer.ExpiredOrNotRunning(Runner));
            if (canReload && wantsReload)
                ReloadTimer = TickTimer.CreateFromSeconds(Runner, ReloadDuration(loadout.Equipped.Id) * ReloadMultiplier);
            if (pressed.IsSet(PlayerButton.DeployAmmo) && FieldCrates > 0 && !vitals.Assisting &&
                !motor.Dodging && mission != null && mission.TryDeployAmmo(this, input.Yaw))
            {
                FieldCrates--;
                DeploySerial++;
            }
            bool trigger = input.Buttons.IsSet(PlayerButton.Fire);
            if (HasGun && (motor.WeaponFacing || trigger))
                AimPoint = ResolveAimPoint(input, MuzzleOrigin);

            bool wantsAttack = HasGun ? !PendingShot.ExpiredOrNotRunning(Runner) ||
                input.FireHeld : trigger;
            if (!wantsAttack || Reloading || vitals.Healing || vitals.Assisting || motor.Dodging ||
                !AttackTimer.ExpiredOrNotRunning(Runner)) return;
            if (LoadoutRules.IsMelee(loadout.Equipped.Id))
            {
                bool rested = motor.SpendStamina(motor.HasLevel(Networking.OperatorClass.Scout, 1) ? 14 : 18);
                var melee = loadout.Equipped.Id;
                MeleeExhausted = !rested;
                AttackTimer = TickTimer.CreateFromSeconds(Runner, MeleeRecovery(loadout.Equipped.Id, !rested));
                MeleeImpactTimer = TickTimer.CreateFromSeconds(Runner,
                    LoadoutRules.UsesHeavySwing(melee) ? (rested ? 0.34f : 0.49f) : (rested ? 0.27f : 0.4f));
                MeleeDamage = melee switch
                {
                    WeaponId.Axe => rested ? (motor.HasLevel(Networking.OperatorClass.Scout, 4) ? 64 : 46) : 21,
                    WeaponId.Bat => rested ? 30 : 15,
                    _ => rested ? 34 : 16
                };
                MeleeYaw = input.Yaw;
                LastMeleeWeapon = loadout.Equipped.Id;
                MeleeSerial++;
            }
            else if (motor.FireAligned &&
                LoadoutRules.TryConsumeRound(ref loadout))
            {
                motor.ClearFireRequest();
                RestoreLoadout(loadout);
                AttackTimer = TickTimer.CreateFromSeconds(Runner, loadout.Equipped.Id == WeaponId.Rifle ? 0.14f : 0.32f);
                PendingShot = default;
                LastShotWeapon = loadout.Equipped.Id;
                Shoot(loadout.Equipped.Id == WeaponId.Rifle ? 24 : 28);
            }
            else if (HasGun && loadout.Equipped.Magazine == 0 && pressed.IsSet(PlayerButton.Fire))
                DryFireSerial++;
        }

        private Vector3 ResolveAimPoint(PlayerCommand input, Vector3 muzzle)
        {
            var direction = Quaternion.Euler(input.Pitch, input.Yaw, 0) * Vector3.forward;
            var cameraOrigin = Vector3.Distance(input.AimOrigin, muzzle) < 5 ? input.AimOrigin : muzzle;
            Vector3 target = cameraOrigin + direction * 70;
            if (Physics.Raycast(cameraOrigin, direction, out var sight, 70, hitMask, QueryTriggerInteraction.Ignore))
                target = sight.point;
            // A camera-side obstruction can put the reticle behind the barrel.
            return Vector3.Dot(target - muzzle, direction) > 0.05f ? target : muzzle + direction * 70;
        }

        private void Shoot(float damage)
        {
            ShotSerial++;
            ShotKilled = false;
            var muzzle = MuzzleOrigin;
            var origin = transform.position + Vector3.up * (motor.Crouching ? 0.98f : 1.43f);
            ShotOrigin = muzzle;
            if (Physics.Linecast(origin, muzzle, out var obstruction, hitMask, QueryTriggerInteraction.Ignore))
            {
                ShotOrigin = ImpactPoint = obstruction.point;
                ShotImpact = CombatImpact.Surface;
                return;
            }
            var ray = AimPoint - muzzle;
            ImpactPoint = AimPoint;
            ShotImpact = CombatImpact.None;
            if (Physics.Raycast(muzzle, ray.normalized, out var hit, ray.magnitude + 0.1f, hitMask, QueryTriggerInteraction.Ignore))
            {
                ImpactPoint = hit.point;
                var enemy = hit.collider.GetComponentInParent<EnemyAgent>();
                ShotImpact = CombatImpact.Surface;
                if (enemy != null && enemy.Alive)
                {
                    bool head = enemy.IsHeadHit(hit.collider);
                    enemy.TakeDamage(head ? damage * 2f : damage, ray.normalized);
                    ShotKilled = !enemy.Alive;
                    ShotImpact = head ? CombatImpact.Head : CombatImpact.Body;
                }
            }
        }

        private void Melee(float damage, float yaw, WeaponId weapon)
        {
            var center = transform.position + Vector3.up;
            var forward = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            MeleeKilled = false;
            MeleeImpact = CombatImpact.None;
            if (Physics.Raycast(center, forward, out var surface, 1.65f, 1, QueryTriggerInteraction.Ignore))
            {
                MeleeImpact = CombatImpact.Surface;
                MeleeContactPoint = surface.point;
            }
            var hit = new System.Collections.Generic.HashSet<EnemyAgent>();
            foreach (var collider in Physics.OverlapSphere(center + forward * 0.8f, 1.15f, 1 << 9, QueryTriggerInteraction.Ignore))
            {
                var enemy = collider.GetComponentInParent<EnemyAgent>();
                if (enemy == null || !enemy.Alive || !hit.Add(enemy)) continue;
                var away = Vector3.ProjectOnPlane(enemy.transform.position - transform.position, Vector3.up);
                if (Vector3.Dot(forward, away.normalized) < 0.35f ||
                    Physics.Linecast(center, enemy.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore)) continue;
                if (MeleeImpact != CombatImpact.Body)
                {
                    MeleeImpact = CombatImpact.Body;
                    MeleeContactPoint = collider.ClosestPoint(center);
                }
                bool bat = weapon == WeaponId.Bat;
                float stun = bat ? 0.85f : weapon == WeaponId.Axe ? 0.63f : 0.42f;
                float push = bat ? 0.9f : weapon == WeaponId.Axe ? 0.4f : 0.24f;
                enemy.TakeDamage(damage, away.normalized, stun, push, bat ? 0.32f : 0.22f);
                if (!enemy.Alive) MeleeKilled = true;
            }
            if (MeleeImpact != CombatImpact.None) MeleeContactSerial++;
        }

        // Only Fusilero (Technician) carries portable deployable ammo crates; all classes use fixed map stations.
        internal int InitialCrates => motor.Operator != Networking.OperatorClass.Technician ? 0 :
            motor.HasLevel(Networking.OperatorClass.Technician, 3) ? 2 : 1;
        public float ReloadMultiplier => motor.HasLevel(Networking.OperatorClass.Technician, 1) ? 0.75f : 1f;

        internal LoadoutState CreateInitialLoadout()
        {
            var state = LoadoutRules.CreateInitial(startWithAxe: motor.Operator == Networking.OperatorClass.Scout);
            if (motor.HasLevel(Networking.OperatorClass.Technician, 4))
                state.Slot0 = new WeaponState(WeaponId.Rifle, 30, 90);
            return state;
        }

        internal LoadoutState MissionStartLoadout => hasMissionCarryover ? missionCarryoverLoadout : CreateInitialLoadout();
        internal int MissionStartCrates => hasMissionCarryover ? missionCarryoverCrates : InitialCrates;

        public void ApplyMissionCarryover(LoadoutState state, int crates)
        {
            if (!HasStateAuthority) return;
            hasMissionCarryover = true;
            missionCarryoverLoadout = state;
            missionCarryoverCrates = Mathf.Max(0, crates);
            RestoreLoadout(state);
            FieldCrates = missionCarryoverCrates;
        }

        public void RestoreLoadout(LoadoutState state)
        {
            if (!HasStateAuthority) return;
            if (Equipped.Id != state.Equipped.Id) MeleeImpactTimer = default;
            Weapon0 = state.Slot0.Id; Magazine0 = state.Slot0.Magazine; Reserve0 = state.Slot0.Reserve;
            Weapon1 = state.Slot1.Id; Magazine1 = state.Slot1.Magazine; Reserve1 = state.Slot1.Reserve;
            EquippedSlot = state.EquippedSlot;
            ReloadTimer = default;
        }

        public static int Capacity(WeaponId id) => id == WeaponId.Rifle ? 30 : id == WeaponId.Pistol ? 12 : 0;

        public static float ReloadDuration(WeaponId id) => id == WeaponId.Rifle ? 2.1f : 1.4f;

        public static float MeleeRecovery(WeaponId id, bool exhausted) =>
            id switch
            {
                WeaponId.Axe => exhausted ? 1.4f : 1.0f,
                WeaponId.Bat => exhausted ? 1.45f : 1.05f,
                _ => exhausted ? 1.3f : 0.9f
            };

        public void ResetActions()
        {
            if (!HasStateAuthority) return;
            ReloadTimer = AttackTimer = MeleeImpactTimer = default;
            motor.ClearFireRequest();
        }
    }
}
