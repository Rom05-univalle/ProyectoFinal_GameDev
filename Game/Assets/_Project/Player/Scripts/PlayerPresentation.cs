using LineaDeRuptura.Audio;
using LineaDeRuptura.Combat;
using LineaDeRuptura.Equipment;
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
        [SerializeField] private LineRenderer tracer;
        [SerializeField] private Renderer pistolFlash;
        [SerializeField] private Renderer rifleFlash;
        [SerializeField] private PlayerAudio playerAudio;
        private PlayerMotor motor;
        private PlayerCombat combat;
        private PlayerVitals vitals;
        private WeaponGrip grip;
        private Fusion.NetworkCharacterController controller;
        private int previousShot;
        private bool observingShots;
        private Renderer activeFlash;
        private float flashUntil;
        private int previousMelee;
        private string animationState;
        private float actionUntil;
        private float traceUntil;
        private float fireUntil;
        private float landUntil;
        private float airborneSince;
        private float groundHeight;
        private bool visibleAirborne;
        private bool wasGrounded = true;
        private uint observedPlayerId;
        private float observedHealth;
        private float hitUntil;

        private void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            combat = GetComponent<PlayerCombat>();
            vitals = GetComponent<PlayerVitals>();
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
            uint playerId = motor.Object.Id.Raw;
            if (observedPlayerId != playerId) observingShots = false;
            float currentHealth = vitals.Health;
            bool hurt = observedPlayerId == playerId && currentHealth > 0 && currentHealth < observedHealth;
            if (observedPlayerId != playerId || currentHealth <= 0 || currentHealth > observedHealth)
                hitUntil = 0;
            observedPlayerId = playerId;
            observedHealth = currentHealth;
            var weapon = combat.Equipped.Id;
            pistol.SetActive(weapon == WeaponId.Pistol);
            rifle.SetActive(weapon == WeaponId.Rifle);
            machete.SetActive(weapon == WeaponId.Machete);
            bat.SetActive(weapon == WeaponId.Bat);
            bool usingBat = weapon == WeaponId.Bat;
            string melee = usingBat ? "BatSwing" : "Melee";
            if (!observingShots)
            {
                previousShot = combat.ShotSerial;
                observingShots = true;
            }
            bool fired = combat.ShotSerial != previousShot;
            grip.ApplyPose(weapon, fired);
            if (fired)
            {
                previousShot = combat.ShotSerial;
                bool blocked = (combat.ImpactPoint - combat.ShotOrigin).sqrMagnitude < 0.0001f;
                var muzzle = grip.GetMuzzle(combat.LastShotWeapon);
                if (!blocked && weapon == combat.LastShotWeapon)
                {
                    ClearFlash();
                    activeFlash = weapon == WeaponId.Rifle ? rifleFlash : pistolFlash;
                    flashUntil = Time.time + (weapon == WeaponId.Rifle ? 0.054f : 0.044f);
                }
                tracer.SetPosition(0, blocked ? combat.ShotOrigin : muzzle.position);
                tracer.SetPosition(1, combat.ImpactPoint);
                traceUntil = blocked ? 0 : Time.time + 0.06f;
                fireUntil = Time.time + 0.11f;
            }
            if (combat.MeleeSerial != previousMelee)
            {
                previousMelee = combat.MeleeSerial;
                actionUntil = Time.time + PlayerCombat.MeleeRecovery(weapon, combat.MeleeExhausted);
                animator.CrossFadeInFixedTime(melee, usingBat ? 0.10f : 0.06f, 0, 0);
                animationState = melee;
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
            bool grounded = controller.Grounded;
            if (!grounded && wasGrounded) airborneSince = Time.time;
            if (grounded)
            {
                if (visibleAirborne) landUntil = Time.time + 0.18f;
                visibleAirborne = false;
                groundHeight = transform.position.y;
            }
            else if (Time.time - airborneSince >= 0.10f || transform.position.y - groundHeight > 0.12f)
            {
                // Small ground seams can briefly clear Grounded without a jump or fall.
                visibleAirborne = true;
            }
            wasGrounded = grounded;
            string next = !vitals.Alive ? "Down" : motor.Dodging ? "Dodge" :
                Time.time < actionUntil && LoadoutRules.IsMelee(weapon) ? melee : visibleAirborne ?
                (Time.time - airborneSince < 0.16f ? "JumpStart" : "Jump") : Time.time < landUntil ? "Land" :
                motor.Crouching ? (motor.Velocity.sqrMagnitude > 0.3f ? "CrouchWalk" : "Crouch") : motor.Velocity.sqrMagnitude > 0.3f ? "Walk" :
                "Idle";
            if (next == "Walk" && motor.Velocity.magnitude > 4) next = "Run";
            playerAudio?.Observe(next, next != animationState, animator);
            if (next != animationState)
            {
                float blend = next == "Dodge" ? 0.04f : animationState == "BatSwing" && vitals.Alive ? 0.19f : 0.12f;
                animator.CrossFadeInFixedTime(next, blend);
                animationState = next;
            }
            animator.SetFloat("MoveRate", next == "Run" ? Mathf.Clamp(motor.Velocity.magnitude / 5.4f, 0.8f, 1.25f) :
                next == "CrouchWalk" ? Mathf.Clamp(motor.Velocity.magnitude / 1.6f, 0.6f, 1.4f) :
                Mathf.Clamp(motor.Velocity.magnitude / 2.4f, 0.6f, 1.5f));
            animator.SetFloat("ActionRate", combat.MeleeExhausted ? 1.15f : 1.65f);
            animator.SetFloat("ReloadRate", weapon == WeaponId.Rifle ? 0.79f : 1.19f);
            bool fullBody = next == "Down" || next == melee || next == "Dodge" ||
                (next == "Run" && weapon != WeaponId.Rifle);
            bool canReact = vitals.Alive && !motor.Dodging && next != melee;
            if (hurt && canReact && Time.time >= hitUntil)
            {
                hitUntil = Time.time + 0.29f;
                animator.CrossFadeInFixedTime("HitReaction", 0.04f, 1, 0);
            }
            bool reacting = canReact && Time.time < hitUntil;
            animator.SetLayerWeight(1, fullBody && !reacting ? 0 : 1);
            if (reacting) return;
            string upper = vitals.Healing ? "Heal" : combat.Reloading ? "Reload" :
                LoadoutRules.IsMelee(weapon) ? "SwordHold" : Time.time < fireUntil ? "Fire" :
                motor.WeaponFacing || weapon == WeaponId.Rifle ? "Aim" : "PistolHold";
            int upperHash = Animator.StringToHash(upper);
            if (fired && upper == "Fire")
                animator.CrossFadeInFixedTime(upperHash, 0.02f, 1, 0);
            else if (!animator.GetCurrentAnimatorStateInfo(1).IsName(upper) && !animator.IsInTransition(1))
                animator.CrossFadeInFixedTime(upperHash, 0.12f, 1);
        }

        private void OnDisable() => ClearFlash();

        private void ClearFlash()
        {
            if (activeFlash != null) activeFlash.enabled = false;
            activeFlash = null;
        }
    }
}
