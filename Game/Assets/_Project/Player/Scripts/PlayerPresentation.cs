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
        private Vector3 traceStart;
        private Vector3 traceEnd;
        private float traceDuration;
        private ParticleSystem particles;
        private ParticleSystem marks, muzzleFlame;
        private float nextSwingParticle;
        private Light muzzleLight;
        private int observedContact;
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
            marks = ImpactMarks.Create(transform);
            muzzleFlame = Instantiate(Resources.Load<GameObject>("MuzzleFlame"), transform).GetComponent<ParticleSystem>();
            var feedback = Instantiate(Resources.Load<GameObject>("CombatParticles"), transform);
            particles = feedback.GetComponent<ParticleSystem>();
            muzzleLight = feedback.GetComponent<Light>();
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
                observedContact = combat.MeleeContactSerial;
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
            if (meleeDuration > 0 && Time.time < meleeStart + meleeDuration &&
                Time.time >= nextSwingParticle && holdingWeapon && !motor.Dodging &&
                weapon == combat.LastMeleeWeapon && weapon is (WeaponId.Bat or WeaponId.Axe or WeaponId.Machete))
            {
                float phase = (Time.time - meleeStart) / meleeDuration;
                if (phase > .19f && phase < .64f)
                {
                    var prop = holdingAxe ? axe : weapon == WeaponId.Bat ? bat : activeAppearance.machete;
                    Emit(prop.transform.position, transform.forward * .55f, new Color(.68f,.65f,.59f,.26f), 2, .046f, .10f);
                    nextSwingParticle = Time.time + .024f;
                }
            }
            if (observedContact != combat.MeleeContactSerial)
            {
                observedContact = combat.MeleeContactSerial;
                EmitImpact(combat.MeleeImpact, combat.MeleeContactPoint, transform.forward);
            }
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
                traceStart = blocked || !fired ? combat.ShotOrigin : muzzle.position;
                traceEnd = combat.ImpactPoint;
                traceDuration = combat.LastShotWeapon == WeaponId.Rifle ? 0.044f : 0.058f;
                traceUntil = blocked ? 0 : Time.time + traceDuration;
                EmitImpact(combat.ShotImpact, traceEnd, (traceEnd - traceStart).normalized);
                if (!blocked && fired)
                {
                    var direction = (traceEnd - traceStart).normalized;
                    float length = weapon == WeaponId.Rifle ? .64f : .41f;
                    if (ShoulderCamera.ReducedEffects) length *= .52f;
                    for (int plume = 0; plume < 6; plume++)
                    {
                        float t = plume / 5f;
                        var flame = new ParticleSystem.EmitParams
                        {
                            position = traceStart + direction * (.035f + t * length),
                            velocity = direction * (1.8f + t) + Random.insideUnitSphere * .65f,
                            startSize = length * Mathf.Lerp(.48f,.14f,t), startLifetime = .058f + .014f * t,
                            startColor = Color.Lerp(new Color(1,.96f,.65f), new Color(1,.27f,.035f,.7f), t)
                        };
                        muzzleFlame.Emit(flame, 1);
                    }
                    particles.transform.position = traceStart;
                    muzzleLight.intensity = ShoulderCamera.ReducedEffects ? 0f : weapon == WeaponId.Rifle ? 2.6f : 1.8f;
                    Emit(traceStart, Vector3.up * 0.4f, new Color(.34f,.32f,.30f,.45f), 3, .07f, .3f);
                    Emit(traceStart, transform.right * 2f + Vector3.up, new Color(.76f,.53f,.20f), 1, .028f, .38f);
                }
                if (fired) fireUntil = Time.time + 0.11f;
            }
            muzzleLight.intensity = Mathf.MoveTowards(muzzleLight.intensity, 0, Time.deltaTime * 36f);
            tracer.enabled = Time.time < traceUntil;
            if (tracer.enabled)
            {
                float progress = 1f - (traceUntil - Time.time) / traceDuration;
                tracer.SetPosition(0, Vector3.Lerp(traceStart, traceEnd, progress));
                tracer.SetPosition(1, Vector3.Lerp(traceStart, traceEnd, progress + 0.24f));
            }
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

        private void EmitImpact(CombatImpact impact, Vector3 point, Vector3 forward)
        {
            if (impact == CombatImpact.None) return;
            bool flesh = impact == CombatImpact.Body || impact == CombatImpact.Head;
            if (!flesh && Physics.Raycast(point - forward * .09f, forward, out var wall, .22f, 1, QueryTriggerInteraction.Ignore))
                ImpactMarks.Emit(marks, wall, .15f, 4.5f, new Color(.12f,.10f,.085f));
            else if (flesh && Physics.Raycast(point + forward * .14f, Vector3.down, out var ground, 2f, 1, QueryTriggerInteraction.Ignore))
                ImpactMarks.Emit(marks, ground, impact == CombatImpact.Head ? .38f : .22f, 4f, new Color(.29f,.026f,.039f));
            var drift = flesh ? forward * 1.4f : -forward * 1.2f;
            Emit(point, drift, flesh ? new Color(.37f,.025f,.045f) : new Color(.82f,.69f,.47f),
                impact == CombatImpact.Head ? 16 : 8, flesh ? .075f : .04f, .28f);
            if (flesh)
            {
                // Back-spatter stays visible on the near side of the infected.
                Emit(point - forward * .10f, -forward * 2f + Vector3.up * .65f, new Color(.87f,.024f,.048f),
                    impact == CombatImpact.Head ? 21 : 13, .13f, .47f);
                Emit(point, forward * 2.6f + Vector3.up, new Color(.45f,.009f,.025f), 9, .10f, .57f);
            }
            if (flesh) Emit(point, Vector3.up * .7f, new Color(.52f,.47f,.25f,.7f), 4, .035f, .48f);
        }

        private void Emit(Vector3 point, Vector3 drift, Color tint, int count, float size, float life)
        {
            for (int i = 0; i < count; i++)
            {
                var particle = new ParticleSystem.EmitParams
                {
                    position = point, velocity = drift + Random.insideUnitSphere * 1.3f,
                    startColor = tint, startSize = size * Random.Range(.7f, 1.3f),
                    startLifetime = life * Random.Range(.75f, 1.25f)
                };
                particles.Emit(particle, 1);
            }
        }

        private void OnDisable()
        {
            if (muzzleLight != null) muzzleLight.intensity = 0;
            ClearFlash();
        }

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
