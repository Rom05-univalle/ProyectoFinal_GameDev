using LineaDeRuptura.Audio;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
using LineaDeRuptura.Networking;
using UnityEngine;

namespace LineaDeRuptura.Player
{
    public sealed class PlayerPresentation : MonoBehaviour
    {
        [SerializeField] private Animator animator;
        [SerializeField] private GameObject pistol;
        [SerializeField] private GameObject rifle;
        [SerializeField] private GameObject machete;
        [SerializeField] private GameObject bat;
        [SerializeField] private GameObject axe;
        [SerializeField] private Transform axePrimaryGrip;
        [SerializeField] private Transform axeSupportGrip;
        [SerializeField] private LineRenderer tracer;
        [SerializeField] private Renderer pistolFlash;
        [SerializeField] private Renderer rifleFlash;
        [SerializeField] private PlayerAudio playerAudio;
        [SerializeField] private Appearance medic;
        [SerializeField] private Appearance grenadier;
        [SerializeField] private Appearance rifleman;
        [SerializeField] private Appearance firefighter;
        private Appearance standard;
        private Appearance activeAppearance;
        private PlayerMotor motor;
        private PlayerCombat combat;
        private PlayerVitals vitals;
        private GrenadeAbility grenade;
        private WeaponGrip grip;
        private Fusion.NetworkCharacterController controller;
        private int previousShot;
        private bool observingShots;
        private Renderer activeFlash;
        private float flashUntil;
        private int previousMelee;
        private string animationState;
        private string upperState;
        private WeaponId previousWeapon;
        private float actionUntil;
        private float meleeStart;
        private float meleeDuration;
        private float traceUntil;
        private float fireUntil;
        private float landUntil;
        private float airborneSince;
        private bool visibleAirborne;
        private bool wasGrounded = true;
        private uint observedPlayerId;
        private float observedHealth;
        private float hitUntil;

        [System.Serializable]
        private sealed class Appearance
        {
            public Animator animator;
            public GameObject pistol;
            public GameObject rifle;
            public GameObject machete;
            public GameObject bat;
            public GameObject medkit;
            public GameObject grenade;
            public Renderer pistolFlash;
            public Renderer rifleFlash;
        }

        private void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            combat = GetComponent<PlayerCombat>();
            vitals = GetComponent<PlayerVitals>();
            grenade = GetComponent<GrenadeAbility>();
            standard = new Appearance
            {
                animator = animator, pistol = pistol, rifle = rifle, machete = machete, bat = bat,
                pistolFlash = pistolFlash, rifleFlash = rifleFlash
            };
            activeAppearance = standard;
            grip = animator.GetComponent<WeaponGrip>();
            controller = GetComponent<Fusion.NetworkCharacterController>();
        }

        private void LateUpdate()
        {
            if (motor.Object == null || !motor.Object.IsValid)
            {
                observingShots = false;
                ClearFlash();
                playerAudio?.ResetObservation();
                return;
            }
            SelectAppearance();
            var animator = activeAppearance.animator;
            bool customPose = activeAppearance != standard;
            uint playerId = motor.Object.Id.Raw;
            if (observedPlayerId != playerId)
            {
                observingShots = false;
                previousMelee = combat.MeleeSerial;
                actionUntil = fireUntil = traceUntil = 0;
            }
            float currentHealth = vitals.Health;
            bool hurt = observedPlayerId == playerId && currentHealth > 0 && currentHealth < observedHealth;
            if (observedPlayerId != playerId || currentHealth <= 0 || currentHealth > observedHealth)
                hitUntil = 0;
            observedPlayerId = playerId;
            observedHealth = currentHealth;
            var weapon = combat.Equipped.Id;
            if (previousWeapon != weapon)
            {
                previousWeapon = weapon;
                actionUntil = fireUntil = 0;
                ClearFlash();
            }
            bool holdingMedkit = activeAppearance.medkit != null && vitals.Alive && (vitals.Healing || vitals.Assisting);
            bool handlingGrenade = activeAppearance.grenade != null && vitals.Alive && !motor.Dodging &&
                (grenade.Holding || grenade.Recovering);
            if (activeAppearance.grenade != null)
                activeAppearance.grenade.SetActive(handlingGrenade && grenade.Holding);
            bool holdingWeapon = vitals.Alive && !holdingMedkit && !handlingGrenade;
            if (activeAppearance.medkit != null) activeAppearance.medkit.SetActive(holdingMedkit);
            activeAppearance.pistol.SetActive(holdingWeapon && weapon == WeaponId.Pistol);
            activeAppearance.rifle.SetActive(holdingWeapon && weapon == WeaponId.Rifle);
            activeAppearance.machete.SetActive(holdingWeapon && weapon == WeaponId.Machete);
            activeAppearance.bat.SetActive(holdingWeapon && weapon == WeaponId.Bat);
            bool holdingAxe = holdingWeapon && weapon == WeaponId.Axe;
            axe.SetActive(holdingAxe);
            bool heavySwing = LoadoutRules.UsesHeavySwing(weapon);
            string melee = heavySwing ? "BatSwing" : "Melee";
            string upperMelee = heavySwing ? "BatSwingUpper" : "MeleeUpper";
            if (!observingShots)
            {
                previousShot = combat.ShotSerial;
                observingShots = true;
            }
            bool newShot = combat.ShotSerial != previousShot;
            bool fired = newShot && weapon == combat.LastShotWeapon && holdingWeapon && vitals.Alive;
            if (combat.MeleeSerial != previousMelee)
            {
                previousMelee = combat.MeleeSerial;
                if (weapon == combat.LastMeleeWeapon && vitals.Alive && !motor.Dodging)
                {
                    meleeStart = Time.time;
                    meleeDuration = PlayerCombat.MeleeRecovery(weapon, combat.MeleeExhausted);
                    actionUntil = meleeStart + meleeDuration;
                    if (!holdingAxe)
                    {
                        animator.CrossFadeInFixedTime(customPose ? upperMelee : melee, heavySwing ? 0.10f : 0.06f, customPose ? 1 : 0, 0);
                        if (customPose) upperState = upperMelee;
                        else animationState = melee;
                    }
                }
            }
            bool axeSwinging = holdingAxe && Time.time < actionUntil && vitals.Alive && !motor.Dodging && meleeDuration > 0.01f;
            float axeSwingPhase = axeSwinging ? Mathf.Clamp01((Time.time - meleeStart) / meleeDuration) : -1f;
            if (handlingGrenade) grip.ApplyGrenadePose(grenade, activeAppearance.grenade.transform);
            else if (holdingAxe) grip.ApplyAxePose(axe.transform, axePrimaryGrip, axeSupportGrip, axeSwingPhase);
            else grip.ApplyPose(weapon, fired);
            if (newShot)
            {
                previousShot = combat.ShotSerial;
                bool blocked = (combat.ImpactPoint - combat.ShotOrigin).sqrMagnitude < 0.0001f;
                var muzzle = grip.GetMuzzle(combat.LastShotWeapon);
                if (!blocked && fired)
                {
                    ClearFlash();
                    activeFlash = weapon == WeaponId.Rifle ? activeAppearance.rifleFlash : activeAppearance.pistolFlash;
                    flashUntil = Time.time + (weapon == WeaponId.Rifle ? 0.054f : 0.044f);
                }
                tracer.SetPosition(0, blocked || !fired ? combat.ShotOrigin : muzzle.position);
                tracer.SetPosition(1, combat.ImpactPoint);
                traceUntil = blocked ? 0 : Time.time + 0.06f;
                if (fired) fireUntil = Time.time + 0.11f;
            }
            tracer.enabled = Time.time < traceUntil;
            if (activeFlash != null)
            {
                if (Time.time >= flashUntil || !activeFlash.gameObject.activeInHierarchy)
                    ClearFlash();
                else if (Camera.main is Camera camera)
                {
                    activeFlash.transform.rotation = camera.transform.rotation;
                    activeFlash.enabled = true;
                }
            }
            bool intentionalJump = (motor.Jumping && (!controller.Grounded || motor.Velocity.y > 0.5f)) ||
                (!controller.Grounded && !motor.OnSlopeGround && motor.Velocity.y > 3.2f);
            bool grounded = !intentionalJump && (controller.Grounded || motor.OnSlopeGround);
            // Confirm real air clearance with a capsule-width SphereCast before playing fall/jump on slopes or floor seams.
            if (!grounded && !intentionalJump &&
                Physics.SphereCast(transform.position + Vector3.up * 0.34f, 0.24f, Vector3.down,
                    out var groundHit, 0.70f, motor.EnvironmentMask, QueryTriggerInteraction.Ignore) &&
                groundHit.normal.y >= 0.65f &&
                groundHit.distance - 0.10f <= 0.30f)
            {
                grounded = true;
            }
            if (!grounded && wasGrounded) airborneSince = Time.time;
            if (grounded)
            {
                if (visibleAirborne) landUntil = Time.time + 0.18f;
                visibleAirborne = false;
            }
            else if (intentionalJump || Time.time - airborneSince >= 0.12f)
            {
                // Play JumpStart/Jump immediately on real jumps, and after 0.12 s when genuinely falling off a drop (> 0.30 m).
                visibleAirborne = true;
            }
            wasGrounded = grounded;
            float planarSpeed = new Vector2(motor.Velocity.x, motor.Velocity.z).magnitude;
            bool meleeActive = Time.time < actionUntil && LoadoutRules.IsMelee(weapon) && vitals.Alive && !motor.Dodging;
            string next = !vitals.Alive ? "Down" : motor.Dodging ? "Dodge" :
                vitals.Assisting ? "Crouch" :
                !customPose && meleeActive ? melee : visibleAirborne ?
                (Time.time - airborneSince < 0.16f ? "JumpStart" : "Jump") : Time.time < landUntil ? "Land" :
                motor.Crouching ? (planarSpeed > 0.55f ? "CrouchWalk" : "Crouch") : planarSpeed > 0.55f ? "Walk" :
                "Idle";
            if (next == "Walk" && planarSpeed > 4f) next = "Run";
            playerAudio?.Observe(next, next != animationState, animator);
            if (next != animationState)
            {
                float blend = next == "Dodge" ? 0.04f : animationState == "BatSwing" && vitals.Alive ? 0.19f : 0.12f;
                animator.CrossFadeInFixedTime(next, blend);
                animationState = next;
            }
            animator.SetFloat("MoveRate", next == "Run" ? Mathf.Clamp(planarSpeed / 5.4f, 0.8f, 1.25f) :
                next == "CrouchWalk" ? Mathf.Clamp(planarSpeed / 1.6f, 0.6f, 1.4f) :
                Mathf.Clamp(planarSpeed / 2.4f, 0.6f, 1.5f));
            animator.SetFloat("ActionRate", combat.MeleeExhausted ? 1.15f : 1.65f);
            animator.SetFloat("ReloadRate", (weapon == WeaponId.Rifle ? 0.79f : 1.19f) / combat.ReloadMultiplier);
            bool fullBody = !vitals.Assisting && (next == "Down" || next == melee || next == "Dodge" || holdingAxe ||
                (LoadoutRules.IsMelee(weapon) && !meleeActive) ||
                (next == "Run" && weapon != WeaponId.Rifle && !meleeActive));
            bool canReact = vitals.Alive && !motor.Dodging && !vitals.Healing && !vitals.Assisting && !combat.Reloading &&
                !meleeActive && !handlingGrenade;
            if (hurt && canReact && Time.time >= hitUntil)
            {
                hitUntil = Time.time + 0.29f;
                upperState = null;
                animator.CrossFadeInFixedTime("HitReaction", 0.04f, 1, 0);
            }
            bool reacting = canReact && Time.time < hitUntil;
            animator.SetLayerWeight(1, fullBody && !reacting ? 0 : 1);
            if (reacting) return;
            string upper = handlingGrenade ? "PistolHold" : (vitals.Healing || vitals.Assisting) ? "Heal" : combat.Reloading ? "Reload" :
                customPose && meleeActive ? upperMelee : LoadoutRules.IsMelee(weapon) ? "SwordHold" : Time.time < fireUntil ? "Fire" :
                motor.WeaponFacing || weapon == WeaponId.Rifle ? "Aim" : "PistolHold";
            int upperHash = Animator.StringToHash(upper);
            if (fired && upper == "Fire")
                animator.CrossFadeInFixedTime(upperHash, 0.02f, 1, 0);
            else if (upperState != upper)
                animator.CrossFadeInFixedTime(upperHash, 0.12f, 1);
            upperState = upper;
        }

        private void OnDisable() => ClearFlash();

        private void SelectAppearance()
        {
            var next = motor.Operator == OperatorClass.Medic && medic?.animator != null ? medic :
                motor.Operator == OperatorClass.Combatant && grenadier?.animator != null ? grenadier :
                motor.Operator == OperatorClass.Technician && rifleman?.animator != null ? rifleman :
                motor.Operator == OperatorClass.Scout && firefighter?.animator != null ? firefighter : standard;
            if (next == activeAppearance) return;
            ClearFlash();
            activeAppearance.animator.gameObject.SetActive(false);
            activeAppearance = next;
            next.animator.gameObject.SetActive(true);
            grip = next.animator.GetComponent<WeaponGrip>();
            animationState = null;
            upperState = null;
        }

        private void ClearFlash()
        {
            if (activeFlash != null) activeFlash.enabled = false;
            activeFlash = null;
        }
    }
}
