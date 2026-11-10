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
        [SerializeField] private AudioSource audioSource;
        [SerializeField] private AudioClip shotSound;
        [SerializeField] private AudioClip meleeSound;
        private PlayerMotor motor;
        private PlayerCombat combat;
        private PlayerVitals vitals;
        private WeaponGrip grip;
        private Fusion.NetworkCharacterController controller;
        private int previousShot;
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
            if (motor.Object == null || !motor.Object.IsValid) return;
            var weapon = combat.Equipped.Id;
            pistol.SetActive(weapon == WeaponId.Pistol);
            rifle.SetActive(weapon == WeaponId.Rifle);
            machete.SetActive(weapon == WeaponId.Machete);
            bat.SetActive(weapon == WeaponId.Bat);
            string melee = weapon == WeaponId.Bat ? "BatSwing" : "Melee";
            bool fired = combat.ShotSerial != previousShot;
            grip.ApplyPose(weapon, fired);
            if (fired)
            {
                previousShot = combat.ShotSerial;
                bool blocked = (combat.ImpactPoint - combat.ShotOrigin).sqrMagnitude < 0.0001f;
                var muzzle = grip.GetMuzzle(weapon);
                tracer.SetPosition(0, blocked ? combat.ShotOrigin : muzzle.position);
                tracer.SetPosition(1, combat.ImpactPoint);
                traceUntil = blocked ? 0 : Time.time + 0.06f;
                fireUntil = Time.time + 0.11f;
                audioSource.PlayOneShot(shotSound, 0.5f);
            }
            if (combat.MeleeSerial != previousMelee)
            {
                previousMelee = combat.MeleeSerial;
                actionUntil = Time.time + PlayerCombat.MeleeRecovery(weapon, combat.MeleeExhausted);
                animator.CrossFadeInFixedTime(melee, 0.06f, 0, 0);
                animationState = melee;
                audioSource.PlayOneShot(meleeSound, 0.35f);
            }
            tracer.enabled = Time.time < traceUntil;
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
            if (next != animationState)
            {
                animator.CrossFadeInFixedTime(next, next == "Dodge" ? 0.04f : 0.12f);
                animationState = next;
            }
            animator.SetFloat("MoveRate", next == "Run" ? Mathf.Clamp(motor.Velocity.magnitude / 5.4f, 0.8f, 1.25f) :
                next == "CrouchWalk" ? Mathf.Clamp(motor.Velocity.magnitude / 1.6f, 0.6f, 1.4f) :
                Mathf.Clamp(motor.Velocity.magnitude / 2.4f, 0.6f, 1.5f));
            animator.SetFloat("ActionRate", combat.MeleeExhausted ? 1.15f : 1.65f);
            animator.SetFloat("ReloadRate", weapon == WeaponId.Rifle ? 0.79f : 1.19f);
            bool fullBody = next == "Down" || next == melee || next == "Dodge" ||
                (next == "Run" && weapon != WeaponId.Rifle);
            animator.SetLayerWeight(1, fullBody ? 0 : 1);
            string upper = vitals.Healing ? "Heal" : combat.Reloading ? "Reload" :
                LoadoutRules.IsMelee(weapon) ? "SwordHold" : Time.time < fireUntil ? "Fire" :
                motor.WeaponFacing || weapon == WeaponId.Rifle ? "Aim" : "PistolHold";
            int upperHash = Animator.StringToHash(upper);
            if (fired && upper == "Fire")
                animator.CrossFadeInFixedTime(upperHash, 0.02f, 1, 0);
            else if (!animator.GetCurrentAnimatorStateInfo(1).IsName(upper) && !animator.IsInTransition(1))
                animator.CrossFadeInFixedTime(upperHash, 0.12f, 1);
        }
    }
}
