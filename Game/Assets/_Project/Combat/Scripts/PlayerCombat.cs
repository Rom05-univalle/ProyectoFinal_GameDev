using Fusion;
using LineaDeRuptura.Equipment;
using LineaDeRuptura.Missions;
using LineaDeRuptura.Player;
using UnityEngine;

namespace LineaDeRuptura.Combat
{
    public enum CombatImpact { None, Surface, Body, Head }
    public enum InteractionResult { None, Panel, Supply, Pickup }
    public enum PingKind { None, Enemy, Pickup, Location }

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
        [Networked] public float LastShotDamage { get; private set; }
        [Networked] public float LastMeleeDamage { get; private set; }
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
        [Networked] public int PingSerial { get; private set; }
        [Networked] public PingKind PingKind { get; private set; }
        [Networked] public Vector3 PingPosition { get; private set; }
        [Networked] public NetworkId PingTargetId { get; private set; }
        [Networked] public NetworkString<_32> PingLabel { get; private set; }
        [Networked] private TickTimer PingTimer { get; set; }
        [Networked] private TickTimer PingCooldown { get; set; }
        [Networked] private TickTimer ReloadTimer { get; set; }
        [Networked] private int LastFirePress { get; set; }
        [Networked] private TickTimer PendingShot { get; set; }
        [Networked] private TickTimer AttackTimer { get; set; }
        [Networked] private TickTimer MeleeImpactTimer { get; set; }
        [Networked] private float MeleeDamage { get; set; }
        [Networked] private float MeleeYaw { get; set; }
        [Networked] private float MeleePitch { get; set; }
        [Networked] private NetworkButtons PreviousButtons { get; set; }
        private PlayerMotor motor;
        private PlayerVitals vitals;
        private GrenadeAbility grenades;
        private MissionDirector mission;
        private bool hasMissionCarryover;
        private LoadoutState missionCarryoverLoadout;
        private int missionCarryoverCrates;
        public bool PingActive => PingKind != PingKind.None && !PingTimer.ExpiredOrNotRunning(Runner);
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
                PingKind = PingKind.None;
                PingTimer = default;
            }
        }

        public override void FixedUpdateNetwork()
        {
            if (!HasStateAuthority || !vitals.Alive || !GetInput<PlayerCommand>(out var input)) return;
            var pressed = input.Buttons.GetPressed(PreviousButtons);
            PreviousButtons = input.Buttons;
            if (mission != null && (mission.Object == null || !mission.Object.IsValid || mission.Finished))
            {
                ReloadTimer = default;
                PendingShot = default;
                MeleeImpactTimer = default;
                AttackTimer = default;
                return;
            }

            if (pressed.IsSet(PlayerButton.Ping) && PingCooldown.ExpiredOrNotRunning(Runner))
                TryPing(input);

            var loadout = Loadout;
            if (MeleeImpactTimer.IsRunning && MeleeImpactTimer.Expired(Runner))
            {
                MeleeImpactTimer = default;
                Melee(MeleeDamage, MeleeYaw, MeleePitch, loadout.Equipped.Id);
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
                MeleePitch = input.Pitch;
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
                Shoot(loadout.Equipped.Id == WeaponId.Rifle ? 30 : 20);
            }
            else if (HasGun && loadout.Equipped.Magazine == 0 && pressed.IsSet(PlayerButton.Fire))
                DryFireSerial++;
        }

        private void TryPing(PlayerCommand input)
        {
            var direction = Quaternion.Euler(input.Pitch, input.Yaw, 0) * Vector3.forward;
            var fallbackOrigin = transform.position + Vector3.up * (motor.Crouching ? 0.95f : 1.55f);
            var rayOrigin = Vector3.Distance(input.AimOrigin, fallbackOrigin) < 5f ? input.AimOrigin : fallbackOrigin;

            // Generous spherecast first for snapping onto infected near crosshair
            if (Physics.SphereCast(rayOrigin, 0.28f, direction, out var enemyHit, 65f, 1 << 9, QueryTriggerInteraction.Ignore))
            {
                var enemy = enemyHit.collider.GetComponentInParent<EnemyAgent>();
                if (enemy != null && enemy.Alive && enemy.Object != null && enemy.Object.IsValid &&
                    !Physics.Linecast(rayOrigin, enemyHit.point, 1, QueryTriggerInteraction.Ignore))
                {
                    PingKind = PingKind.Enemy;
                    PingTargetId = enemy.Object.Id;
                    PingPosition = enemy.transform.position + Vector3.up * 1.9f;
                    PingLabel = "INFECTADO";
                    PingTimer = TickTimer.CreateFromSeconds(Runner, 8.5f);
                    PingCooldown = TickTimer.CreateFromSeconds(Runner, 0.55f);
                    PingSerial++;
                    return;
                }
            }

            if (Physics.Raycast(rayOrigin, direction, out var worldHit, 75f, hitMask, QueryTriggerInteraction.Ignore))
            {
                var pickup = MissionDirector.FindNearbyPickup(worldHit.point);
                if (pickup != null && (pickup.transform.position - worldHit.point).sqrMagnitude < 2.2f * 2.2f)
                {
                    PingKind = PingKind.Pickup;
                    PingTargetId = default;
                    PingPosition = pickup.transform.position;
                    PingLabel = pickup.IsMedkit ? "BOTIQUÍN"
                        : pickup.Ammo != AmmoSupply.None ? "MUNICIÓN"
                        : pickup.Label.ToUpperInvariant();
                }
                else
                {
                    PingKind = PingKind.Location;
                    PingTargetId = default;
                    PingPosition = worldHit.point;
                    PingLabel = "AQUÍ";
                }
                PingTimer = TickTimer.CreateFromSeconds(Runner, 8.5f);
                PingCooldown = TickTimer.CreateFromSeconds(Runner, 0.55f);
                PingSerial++;
            }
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
            LastShotDamage = 0f;
            var muzzle = MuzzleOrigin;
            var origin = transform.position + Vector3.up * (motor.Crouching ? 0.98f : 1.43f);
            ShotOrigin = muzzle;
            EnemyAgent.AlertInRadius(muzzle, LastShotWeapon == WeaponId.Rifle ? 28f : 21f);
            if (Physics.Linecast(origin, muzzle, out var obstruction, hitMask, QueryTriggerInteraction.Ignore))
            {
                ShotOrigin = ImpactPoint = obstruction.point;
                ShotImpact = CombatImpact.Surface;
                return;
            }
            var ray = AimPoint - muzzle;
            var dir = ray.normalized;
            float rayLen = Mathf.Max(ray.magnitude + 0.5f, 70f);
            ImpactPoint = AimPoint;
            ShotImpact = CombatImpact.None;
            bool gotHit = Physics.Raycast(muzzle, dir, out var hit, rayLen, hitMask, QueryTriggerInteraction.Ignore);
            float maxEnemyDist = gotHit ? hit.distance + 0.35f : rayLen;

            // Check direct hit first, plus thin head-ray grace to absorb 1-frame Animator/FixedUpdate bone sync lag.
            EnemyAgent enemy = gotHit ? hit.collider.GetComponentInParent<EnemyAgent>() : null;
            bool head = enemy != null && enemy.Alive && enemy.IsHeadHit(hit.collider);

            if (enemy == null || !enemy.Alive)
            {
                if (Physics.SphereCast(muzzle, 0.08f, dir, out var headSnap, Mathf.Min(maxEnemyDist, 45f), 1 << 9, QueryTriggerInteraction.Ignore))
                {
                    var snapEnemy = headSnap.collider.GetComponentInParent<EnemyAgent>();
                    if (snapEnemy != null && snapEnemy.Alive && snapEnemy.IsHeadHit(headSnap.collider))
                    {
                        enemy = snapEnemy;
                        head = true;
                        hit = headSnap;
                        gotHit = true;
                    }
                }
            }

            if (gotHit)
            {
                ImpactPoint = hit.point;
                ShotImpact = CombatImpact.Surface;
                if (enemy != null && enemy.Alive)
                {
                    // Hunched rushing infected lean their head inside the body capsule; check live head center along the shot ray.
                    if (!head && enemy.HeadCollider != null)
                    {
                        Vector3 headCenter = enemy.HeadCollider.transform.position;
                        if (enemy.HeadCollider.Raycast(new Ray(muzzle, dir), out var headHit, maxEnemyDist))
                        {
                            head = true;
                            ImpactPoint = headHit.point;
                        }
                        else
                        {
                            float proj = Vector3.Dot(headCenter - muzzle, dir);
                            if (proj > 0f && proj <= maxEnemyDist)
                            {
                                Vector3 closestOnRay = muzzle + dir * proj;
                                if ((closestOnRay - headCenter).sqrMagnitude <= 0.26f * 0.26f)
                                {
                                    head = true;
                                    ImpactPoint = headCenter;
                                }
                            }
                        }
                    }
                    float headMult = LastShotWeapon == WeaponId.Rifle ? 2.20f : 2.25f;
                    float dealt = head ? damage * headMult : damage;
                    enemy.TakeDamage(dealt, dir, 0f, 0f, 0.22f, head, DamageSourceKind.Bullet);
                    LastShotDamage = dealt;
                    ShotKilled = !enemy.Alive;
                    ShotImpact = head ? CombatImpact.Head : CombatImpact.Body;
                }
            }
        }

        private void Melee(float damage, float yaw, float pitch, WeaponId weapon)
        {
            var center = transform.position + Vector3.up;
            var eye = transform.position + Vector3.up * (motor.Crouching ? 1.0f : 1.52f);
            var forward = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            var aimDir = Quaternion.Euler(pitch, yaw, 0) * Vector3.forward;
            MeleeKilled = false;
            LastMeleeDamage = 0f;
            MeleeImpact = CombatImpact.None;
            if (Physics.Raycast(center, forward, out var surface, 1.65f, 1, QueryTriggerInteraction.Ignore))
            {
                MeleeImpact = CombatImpact.Surface;
                MeleeContactPoint = surface.point;
            }

            // Detect direct head-aimed slash/cleave for rewarding melee headshots
            EnemyAgent directHeadTarget = null;
            if (Physics.SphereCast(eye - aimDir * 0.2f, 0.34f, aimDir, out var headCast, 2.15f, 1 << 9, QueryTriggerInteraction.Ignore))
            {
                var candidate = headCast.collider.GetComponentInParent<EnemyAgent>();
                if (candidate != null && candidate.Alive && candidate.IsHeadHit(headCast.collider))
                    directHeadTarget = candidate;
            }

            var hit = new System.Collections.Generic.HashSet<EnemyAgent>();
            foreach (var collider in Physics.OverlapSphere(center + forward * 0.85f, 1.22f, 1 << 9, QueryTriggerInteraction.Ignore))
            {
                var enemy = collider.GetComponentInParent<EnemyAgent>();
                if (enemy == null || !enemy.Alive || !hit.Add(enemy)) continue;
                var away = Vector3.ProjectOnPlane(enemy.transform.position - transform.position, Vector3.up);
                if (Vector3.Dot(forward, away.normalized) < 0.32f ||
                    Physics.Linecast(center, enemy.transform.position + Vector3.up, 1, QueryTriggerInteraction.Ignore)) continue;

                // Headshot if aimed directly at head OR swinging high (pitch <= +10 deg looking level/up) with blade/axe/bat
                bool headHit = enemy == directHeadTarget ||
                    (enemy.HeadCollider != null && pitch <= 10f && pitch >= -22f && Vector3.Dot(forward, away.normalized) >= 0.58f);

                float dealt = headHit ? damage * 1.65f : damage;
                Vector3 contact = headHit && enemy.HeadCollider != null
                    ? enemy.HeadCollider.bounds.center
                    : collider.ClosestPoint(center + Vector3.up * 0.25f);

                if (headHit || MeleeImpact != CombatImpact.Head)
                {
                    if (headHit || MeleeImpact != CombatImpact.Body)
                    {
                        MeleeImpact = headHit ? CombatImpact.Head : CombatImpact.Body;
                        MeleeContactPoint = contact;
                    }
                }
                LastMeleeDamage = Mathf.Max(LastMeleeDamage, dealt);

                bool bat = weapon == WeaponId.Bat;
                float stun = bat ? 0.85f : weapon == WeaponId.Axe ? 0.65f : 0.44f;
                float push = bat ? 0.95f : weapon == WeaponId.Axe ? 0.45f : 0.28f;
                enemy.TakeDamage(dealt, away.normalized, stun, push, bat ? 0.32f : 0.22f, headHit, DamageSourceKind.Melee);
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
