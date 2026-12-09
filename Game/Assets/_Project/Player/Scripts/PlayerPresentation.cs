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
        private int previousMelee;
        private string animationState;
        private string upperState;
        private float upperLayerWeight = 1f;
        private WeaponId previousWeapon;
        private float actionUntil;
        private float meleeStart;
        private float meleeDuration;
        private bool slashTriggered;
        private float traceUntil;
        private Vector3 traceStart;
        private Vector3 traceEnd;
        private float traceDuration;
        private ImpactMarks marks;
        private CombatImpactFx impactFx;
        private MuzzleFlashRig muzzleRig;
        private SlashArcFx slashArc;
        private int observedContact;
        private float fireUntil;
        private float landUntil;
        private float airborneSince;
        private bool visibleAirborne;
        private bool wasGrounded = true;
        private uint observedPlayerId;
        private float observedHealth;
        private float hitUntil;
        private Missions.MissionDirector mission;
        private bool hiddenForCinematic;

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
            marks = ImpactMarks.Create(transform);
            impactFx = CombatImpactFx.Create(transform);
            var muzzlePrefab = Resources.Load<GameObject>("MuzzleFlashRig");
            if (muzzlePrefab != null)
                muzzleRig = Instantiate(muzzlePrefab, transform).GetComponent<MuzzleFlashRig>();
            var slashPrefab = Resources.Load<GameObject>("SlashArcFx");
            if (slashPrefab != null)
                slashArc = Instantiate(slashPrefab, transform).GetComponent<SlashArcFx>();

            motor = GetComponent<PlayerMotor>();
            combat = GetComponent<PlayerCombat>();
            vitals = GetComponent<PlayerVitals>();
            grenade = GetComponent<GrenadeAbility>();
            mission = FindAnyObjectByType<Missions.MissionDirector>();
            standard = new Appearance
            {
                animator = animator, pistol = pistol, rifle = rifle, machete = machete, bat = bat,
                pistolFlash = pistolFlash, rifleFlash = rifleFlash
            };
            activeAppearance = standard;
            grip = animator.GetComponent<WeaponGrip>();
            controller = GetComponent<Fusion.NetworkCharacterController>();
            DisableLegacyFlashes();
        }

        private void DisableLegacyFlashes()
        {
            DisableRenderer(pistolFlash);
            DisableRenderer(rifleFlash);
            DisableAppearanceFlashes(medic);
            DisableAppearanceFlashes(grenadier);
            DisableAppearanceFlashes(rifleman);
            DisableAppearanceFlashes(firefighter);
        }

        private static void DisableAppearanceFlashes(Appearance app)
        {
            if (app == null) return;
            DisableRenderer(app.pistolFlash);
            DisableRenderer(app.rifleFlash);
        }

        private static void DisableRenderer(Renderer r)
        {
            if (r != null) r.enabled = false;
        }

        private void LateUpdate()
        {
            if (motor.Object == null || !motor.Object.IsValid)
            {
                observingShots = false;
                muzzleRig?.HideMeshes();
                playerAudio?.ResetObservation();
                return;
            }
            SelectAppearance();
            if (mission == null) mission = FindAnyObjectByType<Missions.MissionDirector>();
            bool missionSuccess = mission != null && mission.Object != null && mission.Object.IsValid &&
                mission.Stage == Missions.MissionStage.Success;
            bool hideVisuals = missionSuccess || UI.CinematicPresenter.ActiveIntro;
            if (hideVisuals)
            {
                if (!hiddenForCinematic)
                {
                    hiddenForCinematic = true;
                    if (activeAppearance?.animator != null) activeAppearance.animator.gameObject.SetActive(false);
                    if (axe != null) axe.SetActive(false);
                    muzzleRig?.HideMeshes();
                    if (tracer != null) tracer.enabled = false;
                }
                return;
            }
            if (hiddenForCinematic)
            {
                hiddenForCinematic = false;
                if (activeAppearance?.animator != null) activeAppearance.animator.gameObject.SetActive(true);
            }
            var animator = activeAppearance.animator;
            bool customPose = activeAppearance != standard;
            uint playerId = motor.Object.Id.Raw;
            if (observedPlayerId != playerId)
            {
                observingShots = false;
                previousMelee = combat.MeleeSerial;
                observedContact = combat.MeleeContactSerial;
                actionUntil = fireUntil = traceUntil = 0;
                slashTriggered = false;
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
                slashTriggered = false;
                muzzleRig?.HideMeshes();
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
                    slashTriggered = false;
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
            if (holdingMedkit)
                grip.ApplyHealPose(activeAppearance.medkit.transform,
                    vitals.Healing ? vitals.HealProgress : vitals.AssistProgress,
                    vitals.HealingAlly, vitals.Assisting);
            else if (handlingGrenade) grip.ApplyGrenadePose(grenade, activeAppearance.grenade.transform);
            else if (holdingAxe) grip.ApplyAxePose(axe.transform, axePrimaryGrip, axeSupportGrip, axeSwingPhase);
            else grip.ApplyPose(weapon, fired);

            // Trigger 3D curved melee slash arc right as the blade accelerates through the strike arc.
            if (!slashTriggered && meleeDuration > 0f && Time.time < actionUntil && holdingWeapon && !motor.Dodging &&
                weapon == combat.LastMeleeWeapon && LoadoutRules.IsMelee(weapon))
            {
                float phase = (Time.time - meleeStart) / meleeDuration;
                float onset = heavySwing ? 0.22f : 0.17f;
                if (phase >= onset)
                {
                    slashTriggered = true;
                    slashArc?.Trigger(transform, weapon);
                }
            }

            if (observedContact != combat.MeleeContactSerial)
            {
                observedContact = combat.MeleeContactSerial;
                if (combat.MeleeImpact is (CombatImpact.Body or CombatImpact.Head))
                    slashArc?.MarkBloodHit();
                impactFx?.EmitImpact(combat.MeleeImpact, combat.MeleeContactPoint, transform.forward, marks,
                    melee: true, killed: combat.MeleeKilled);
            }

            if (newShot)
            {
                previousShot = combat.ShotSerial;
                bool blocked = (combat.ImpactPoint - combat.ShotOrigin).sqrMagnitude < 0.0001f;
                var muzzle = grip.GetMuzzle(combat.LastShotWeapon);
                traceStart = blocked || !fired || muzzle == null ? combat.ShotOrigin : muzzle.position;
                traceEnd = combat.ImpactPoint;
                bool isRifle = combat.LastShotWeapon == WeaponId.Rifle;
                traceDuration = isRifle ? 0.048f : 0.060f;
                traceUntil = blocked ? 0f : Time.time + traceDuration;
                var direction = (traceEnd - traceStart).normalized;

                impactFx?.EmitImpact(combat.ShotImpact, traceEnd, direction, marks,
                    melee: false, killed: combat.ShotKilled);

                if (!blocked && fired)
                {
                    muzzleRig?.Fire(traceStart, direction, transform.right, isRifle, ShoulderCamera.ReducedEffects);
                    if (tracer != null)
                    {
                        float w = isRifle ? 0.042f : 0.030f;
                        tracer.startWidth = w * 0.45f;
                        tracer.endWidth = w;
                        tracer.startColor = new Color(1.0f, 0.58f, 0.14f, 0.35f);
                        tracer.endColor = isRifle
                            ? new Color(1.0f, 0.96f, 0.72f, 1.0f)
                            : new Color(1.0f, 0.86f, 0.52f, 0.95f);
                    }
                }
                if (fired) fireUntil = Time.time + 0.11f;
            }

            if (tracer != null)
            {
                tracer.enabled = Time.time < traceUntil;
                if (tracer.enabled)
                {
                    float progress = 1f - (traceUntil - Time.time) / Mathf.Max(0.001f, traceDuration);
                    tracer.SetPosition(0, Vector3.Lerp(traceStart, traceEnd, Mathf.Clamp01(progress)));
                    tracer.SetPosition(1, Vector3.Lerp(traceStart, traceEnd, Mathf.Clamp01(progress + 0.28f)));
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
            var flatVel = new Vector3(motor.Velocity.x, 0f, motor.Velocity.z);
            float planarSpeed = flatVel.magnitude;
            float localForward = Vector3.Dot(flatVel, transform.forward);
            bool backpedaling = planarSpeed > 0.40f && localForward < (motor.WeaponFacing ? -0.20f : -0.45f);
            bool meleeActive = Time.time < actionUntil && LoadoutRules.IsMelee(weapon) && vitals.Alive && !motor.Dodging;
            string next = !vitals.Alive ? "Down" : motor.Dodging ? "Dodge" :
                vitals.Assisting ? "Crouch" :
                !customPose && meleeActive ? melee : visibleAirborne ?
                (Time.time - airborneSince < 0.16f ? "JumpStart" : "Jump") : Time.time < landUntil ? "Land" :
                motor.Crouching ? (planarSpeed > 0.40f ? "CrouchWalk" : "Crouch") :
                planarSpeed > 0.40f ? "Walk" : "Idle";
            if (next == "Walk" && planarSpeed > 4.1f && localForward > 0.5f)
                next = "Run";
            playerAudio?.Observe(next, next != animationState, animator);
            if (next != animationState)
            {
                float blend = next == "Dodge" ? 0.05f :
                    animationState == "Dodge" && vitals.Alive ? 0.15f :
                    animationState == "BatSwing" && vitals.Alive ? 0.19f : 0.12f;
                animator.CrossFadeInFixedTime(next, blend);
                animationState = next;
            }
            float strideSign = backpedaling ? -1f : 1f;
            float targetRate = next == "Run" ? Mathf.Clamp(planarSpeed / 5.4f, 0.80f, 1.25f) :
                next == "CrouchWalk" ? strideSign * Mathf.Clamp(planarSpeed / 1.55f, 0.65f, 1.35f) :
                strideSign * Mathf.Clamp(planarSpeed / 2.45f, 0.65f, 1.32f);
            animator.SetFloat("MoveRate", targetRate);
            animator.SetFloat("ActionRate", combat.MeleeExhausted ? 1.15f : 1.65f);
            animator.SetFloat("ReloadRate", (weapon == WeaponId.Rifle ? 0.79f : 1.19f) / combat.ReloadMultiplier);
            bool fullBody = next == "Dodge" || (!vitals.Assisting && !vitals.Healing &&
                (next == "Down" || next == melee || holdingAxe || (LoadoutRules.IsMelee(weapon) && !meleeActive) ||
                (next == "Run" && weapon != WeaponId.Rifle && !meleeActive)));
            bool canReact = vitals.Alive && !motor.Dodging && !vitals.Healing && !vitals.Assisting && !combat.Reloading &&
                !meleeActive && !handlingGrenade;
            if (hurt && canReact && Time.time >= hitUntil)
            {
                hitUntil = Time.time + 0.29f;
                upperState = null;
                animator.CrossFadeInFixedTime("HitReaction", 0.04f, 1, 0);
            }
            bool reacting = canReact && Time.time < hitUntil;
            float targetUpperWeight = fullBody && !reacting ? 0f : 1f;
            float upperBlendDuration = targetUpperWeight < upperLayerWeight ? 0.05f : 0.14f;
            upperLayerWeight = Mathf.MoveTowards(upperLayerWeight, targetUpperWeight, Time.deltaTime / upperBlendDuration);
            animator.SetLayerWeight(1, upperLayerWeight);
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

        private void OnDisable()
        {
            muzzleRig?.HideMeshes();
        }

        private void SelectAppearance()
        {
            var next = motor.Operator == OperatorClass.Medic && medic?.animator != null ? medic :
                motor.Operator == OperatorClass.Combatant && grenadier?.animator != null ? grenadier :
                motor.Operator == OperatorClass.Technician && rifleman?.animator != null ? rifleman :
                motor.Operator == OperatorClass.Scout && firefighter?.animator != null ? firefighter : standard;
            if (next == activeAppearance) return;
            muzzleRig?.HideMeshes();
            activeAppearance.animator.gameObject.SetActive(false);
            activeAppearance = next;
            next.animator.gameObject.SetActive(true);
            DisableAppearanceFlashes(next);
            grip = next.animator.GetComponent<WeaponGrip>();
            animationState = null;
            upperState = null;
        }
    }
}
